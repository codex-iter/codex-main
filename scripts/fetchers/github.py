import os
import logging
import asyncio
from datetime import datetime, timezone
import aiohttp
from .utils import safe_fetch, _safe_int

log = logging.getLogger(__name__)

gh_search_semaphore = asyncio.Semaphore(1)

async def fetch_github(
    session: aiohttp.ClientSession,
    handle: str,
    reference_date: str | None = None,
) -> dict:
    """
    Fetch GitHub calendar-year contributions, public non-fork repo count, PRs, and Issues.

    Queries fixed UTC calendar years (currYear and prevYear) instead of GitHub's default
    rolling 365-day window so expiring year-old commits never reduce the baseline mid-year.
    """
    token = os.environ.get("GH_PAT") or os.environ.get("LEADERBOARD_GH_PAT") or ""
    headers = {"Content-Type": "application/json"}
    rest_headers = {"Accept": "application/vnd.github.v3+json"}
    
    if token:
        headers["Authorization"] = f"bearer {token}"
        rest_headers["Authorization"] = f"token {token}"

    if reference_date:
        curr_year = int(reference_date[:4])
    else:
        curr_year = datetime.now(timezone.utc).year
    prev_year = curr_year - 1

    query = """
    query($login: String!, $currFrom: DateTime!, $currTo: DateTime!, $prevFrom: DateTime!, $prevTo: DateTime!) {
      user(login: $login) {
        repositories(privacy: PUBLIC, isFork: false) { totalCount }
        currYear: contributionsCollection(from: $currFrom, to: $currTo) {
          contributionCalendar { totalContributions }
        }
        prevYear: contributionsCollection(from: $prevFrom, to: $prevTo) {
          contributionCalendar { totalContributions }
        }
      }
    }
    """
    variables = {
        "login": "",
        "currFrom": f"{curr_year}-01-01T00:00:00Z",
        "currTo": f"{curr_year}-12-31T23:59:59Z",
        "prevFrom": f"{prev_year}-01-01T00:00:00Z",
        "prevTo": f"{prev_year}-12-31T23:59:59Z",
    }
    
    import urllib.parse
    from .utils import clean_handle
    clean_h = clean_handle(handle)
    variables["login"] = clean_h
    encoded_handle = urllib.parse.quote(clean_h, safe="")
    
    pr_url = f"https://api.github.com/search/issues?q=author:{encoded_handle}+type:pr"
    issue_url = f"https://api.github.com/search/issues?q=author:{encoded_handle}+type:issue"

    async def _fetch_graphql():
        return await safe_fetch(
            session,
            "https://api.github.com/graphql",
            method="POST",
            headers=headers,
            json_body={"query": query, "variables": variables},
        )
    
    async def _fetch_rest(url):
        async with gh_search_semaphore:
            try:
                return await safe_fetch(session, url, method="GET", headers=rest_headers)
            finally:
                await asyncio.sleep(2.0)

    gql_data, pr_data, issue_data = await asyncio.gather(
        _fetch_graphql(),
        _fetch_rest(pr_url),
        _fetch_rest(issue_url),
        return_exceptions=True
    )
    
    gql_dict = gql_data if isinstance(gql_data, dict) else {}
    gql_user = (gql_dict.get("data") or {}).get("user") if isinstance(gql_dict.get("data"), dict) else None
    gql_ok = gql_user is not None
    prs_ok = bool(
        isinstance(pr_data, dict)
        and "total_count" in pr_data
        and not pr_data.get("incomplete_results")
    )
    issues_ok = bool(
        isinstance(issue_data, dict)
        and "total_count" in issue_data
        and not issue_data.get("incomplete_results")
    )

    result = {
        "github_contributions": 0,
        "github_repos": 0,
        "github_prs": 0,
        "github_issues": 0,
        "_gh_year": curr_year,
        "_gh_curr_year_commits": 0,
        "_gh_prev_year_commits": 0,
        "_gql_ok": gql_ok,
        "_prs_ok": prs_ok,
        "_issues_ok": issues_ok,
        "_fetch_ok": gql_ok,
    }

    if gql_user is not None:
        curr_cc = gql_user.get("currYear") or gql_user.get("contributionsCollection") or {}
        prev_cc = gql_user.get("prevYear") or {}
        curr_contributions = _safe_int(
            ((curr_cc.get("contributionCalendar") or {}).get("totalContributions", 0))
        )
        prev_contributions = _safe_int(
            ((prev_cc.get("contributionCalendar") or {}).get("totalContributions", 0))
        )
        repos = (gql_user.get("repositories") or {}).get("totalCount", 0)
        result["github_contributions"] = curr_contributions
        result["_gh_curr_year_commits"] = curr_contributions
        result["_gh_prev_year_commits"] = prev_contributions
        result["github_repos"] = _safe_int(repos)
        
    if isinstance(pr_data, dict):
        result["github_prs"] = _safe_int(pr_data.get("total_count", 0))
        
    if isinstance(issue_data, dict):
        result["github_issues"] = _safe_int(issue_data.get("total_count", 0))

    log.info("    ✓ GitHub       -> %s", result)
    return result
