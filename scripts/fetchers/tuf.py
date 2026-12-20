import asyncio
import json
import logging
import random
import re
import urllib.parse

import aiohttp

from .utils import BROWSER_HEADERS, REQUEST_TIMEOUT, _safe_int, clean_handle, retry_delay

log = logging.getLogger(__name__)

tuf_semaphore = asyncio.Semaphore(1)

_CHALLENGE_RE = re.compile(
    r"<title>\s*(just a moment\.\.\.|attention required!\s*\|\s*cloudflare|access denied)\s*</title>",
    re.IGNORECASE,
)


def _iter_rsc_chunks(html: str):
    """Yield decoded Next.js RSC string chunks from inline script tags without regex backtracking."""
    decoder = json.JSONDecoder()
    for script_match in re.finditer(r"<script[^>]*>(.*?)</script>", html, re.DOTALL | re.IGNORECASE):
        body = script_match.group(1)
        if "dsaProgress" not in body:
            continue
        pos = 0
        while True:
            push_idx = body.find("self.__next_f.push(", pos)
            if push_idx == -1:
                break
            arg_start = body.find("[", push_idx)
            if arg_start == -1:
                break
            try:
                arr, end_pos = decoder.raw_decode(body, arg_start)
                pos = end_pos
            except json.JSONDecodeError:
                pos = push_idx + 19
                continue
            if isinstance(arr, list) and len(arr) >= 2 and isinstance(arr[1], str):
                yield arr[1]


def _profile_metrics(html: str) -> dict | None:
    """
    Extract takeUforward (TUF) DSA progress from public profile HTML.
    Prefers the structured Next.js RSC `dsaProgress.byPlatform.TUF` payload and
    falls back to the server-rendered DOM legend markup if needed.
    """
    if not html:
        return None

    decoder = json.JSONDecoder()

    # 1. Primary: parse structured Next.js RSC payload (`byPlatform.TUF`)
    for chunk in _iter_rsc_chunks(html):
        idx = chunk.find('"dsaProgress":')
        if idx == -1:
            continue

        brace_idx = chunk.find("{", idx)
        if brace_idx == -1:
            continue

        try:
            dsa_progress, _ = decoder.raw_decode(chunk, brace_idx)
        except json.JSONDecodeError:
            continue

        if not isinstance(dsa_progress, dict):
            continue

        by_platform = dsa_progress.get("byPlatform")
        if not isinstance(by_platform, dict):
            continue

        tuf = by_platform.get("TUF") or by_platform.get("tuf")
        if isinstance(tuf, dict):
            cats: dict[str, int] = {}
            for cat in tuf.get("categories") or []:
                if isinstance(cat, dict) and cat.get("label"):
                    cats[str(cat["label"]).strip().lower()] = _safe_int(cat.get("solved"))

            easy = cats.get("basic", cats.get("easy", 0))
            medium = cats.get("core", cats.get("medium", 0))
            hard = cats.get("pro", cats.get("hard", 0))
            solved = _safe_int(tuf.get("solved")) or (easy + medium + hard)

            return {
                "tuf_solved": solved,
                "tuf_easy": easy,
                "tuf_medium": medium,
                "tuf_hard": hard,
            }

    # 2. Fallback: parse server-rendered DSA Progress HTML elements
    solved_match = re.search(r'class="[^"]*dsaChartSolved[^"]*">\s*([\d,]+)', html)
    cats_html: dict[str, int] = {}
    for label, val in re.findall(
        r'class="[^"]*dsaLegendLabel[^"]*">\s*(Basic|Core|Pro|Easy|Medium|Hard)\s*<'
        r'.*?class="[^"]*dsaLegendSolved[^"]*">\s*([\d,]+)',
        html,
        re.IGNORECASE | re.DOTALL,
    ):
        cats_html[label.strip().lower()] = _safe_int(val.replace(",", ""))

    if solved_match or cats_html:
        easy = cats_html.get("basic", cats_html.get("easy", 0))
        medium = cats_html.get("core", cats_html.get("medium", 0))
        hard = cats_html.get("pro", cats_html.get("hard", 0))
        solved_val = (
            _safe_int(solved_match.group(1).replace(",", ""))
            if solved_match
            else (easy + medium + hard)
        )
        return {
            "tuf_solved": solved_val,
            "tuf_easy": easy,
            "tuf_medium": medium,
            "tuf_hard": hard,
        }

    return None


def _normalize_tuf_handle(handle: str | None) -> str:
    """Normalize handles including `/plus/profile/<handle>` URLs."""
    if handle and "/plus/profile/" in str(handle).lower():
        part = re.split(r"/plus/profile/", str(handle), maxsplit=1, flags=re.IGNORECASE)[-1]
        handle = part.split("/")[0].split("?")[0]
    return clean_handle(handle)


async def fetch_tuf(session: aiohttp.ClientSession, handle: str) -> dict:
    """
    Scrape takeUforward (TUF) DSA progress from `https://takeuforward.org/profile/{handle}`.
    Uses strict serialization, jittered pacing, retry backoff on 429/5xx, and fail-fast
    handling on 404/403/challenges so transient issues preserve previous snapshots.
    """
    failed_result = {
        "tuf_solved": 0,
        "tuf_easy": 0,
        "tuf_medium": 0,
        "tuf_hard": 0,
        "_fetch_ok": False,
    }

    clean_h = _normalize_tuf_handle(handle)
    if not clean_h or " " in clean_h:
        log.warning("    Invalid TUF handle '%s'", handle)
        return failed_result

    url = f"https://takeuforward.org/profile/{urllib.parse.quote(clean_h, safe='')}"
    timeout = aiohttp.ClientTimeout(total=REQUEST_TIMEOUT)
    html_headers = {
        **BROWSER_HEADERS,
        "Accept": "text/html,application/xhtml+xml,application/xml;q=0.9,*/*;q=0.8",
        "Accept-Language": "en-US,en;q=0.9",
    }

    async with tuf_semaphore:
        try:
            for attempt in range(3):
                try:
                    async with session.get(url, headers=html_headers, timeout=timeout) as response:
                        if response.status in (400, 401, 403, 404):
                            log.warning("    TUF HTTP %s for %s; preserving prior snapshot", response.status, clean_h)
                            return failed_result

                        if response.status in (429, 500, 502, 503, 504):
                            log.warning("    HTTP %s fetching %s (Attempt %d/3) — Retrying...", response.status, url, attempt + 1)
                            if attempt < 2:
                                await asyncio.sleep(retry_delay(response.headers.get("Retry-After"), attempt))
                                continue
                            return failed_result

                        response.raise_for_status()
                        html = await response.text(errors="replace")

                        is_challenge = bool(
                            _CHALLENGE_RE.search(html)
                            or 'id="cf-challenge-running"' in html
                            or 'class="cf-browser-verification"' in html
                            or 'id="challenge-form"' in html
                            or "Checking if the site connection is secure" in html
                        )
                        is_not_found = "Page Not Found | takeUforward" in html
                        final_url = str(response.url).rstrip("/")
                        is_non_profile_redirect = (
                            final_url in ("https://takeuforward.org", "http://takeuforward.org")
                            or "/get-started" in final_url
                            or "/login" in final_url
                        )

                        if is_challenge or is_not_found or is_non_profile_redirect:
                            log.warning("    TUF profile invalid, redirected, or challenged for %s", clean_h)
                            return failed_result

                        parsed = _profile_metrics(html)
                        if parsed is None:
                            log.warning("    TUF metrics not found in HTML for %s", clean_h)
                            return failed_result

                        result = {**parsed, "_fetch_ok": True}
                        log.info(
                            "    ✓ TUF          -> solved=%d [B=%d C=%d P=%d]",
                            result["tuf_solved"],
                            result["tuf_easy"],
                            result["tuf_medium"],
                            result["tuf_hard"],
                        )
                        return result
                except (aiohttp.ClientError, asyncio.TimeoutError) as exc:
                    if isinstance(exc, aiohttp.ClientResponseError) and exc.status in (400, 401, 403, 404):
                        return failed_result
                    log.warning("    ERROR fetching %s (Attempt %d/3) — %s", url, attempt + 1, exc)
                    if attempt < 2:
                        await asyncio.sleep(retry_delay(None, attempt))
                        continue
                    return failed_result
                except Exception as exc:  # noqa: BLE001
                    log.warning("    Unexpected error fetching %s — %s", url, exc)
                    return failed_result
        finally:
            await asyncio.sleep(random.uniform(1.8, 2.5))

    return failed_result
