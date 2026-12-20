---
project: CODEX Activity Tracker (codex-main)
repository: https://github.com/codex-iter/codex-main-activity-tracker.git
branch: main
head_commit: 7e2ab42
last_updated: 2026-12-20
status: clean working tree, build & tests passing
---

# CODEX Activity Tracker — Complete Project & Session Context

> Living handoff document capturing:
> 1. Everything built, audited, and fixed across this working session.
> 2. Every architectural & bug-fix change pulled from `origin/main` up to commit `7e2ab42` (PRs #21–#30).
> 3. Current system architecture, scoring formulas, operational quirks, and verification baseline.

---

## 1. Current Repository State (Verified 2026-12-20)

| Check | Command | Result |
|---|---|---|
| **Git Branch / HEAD** | `git log -n 1 --oneline` | `7e2ab42` (`Merge pull request #30 from MrinallSamal-byte/fix/sync-hardening-and-scoring`) |
| **Working Tree** | `git status` | Clean, up to date with `origin/main` |
| **Frontend Build** | `Set-Location "codex-main\frontend"; npm run build` (`tsc -b && vite build`) | **Passed** in 2.65s (2904 modules transformed) |
| **Backend Unit Tests** | `Set-Location "codex-main\scripts"; py -m unittest discover tests` | **Passed** — Ran 31 tests (`OK`) |

> **Windows Environment Note:** Python 3.13 is invoked with `py` (not `python`) on this machine. PowerShell 5.1 is the default shell (use `;` instead of `&&` for command chaining).

---

## 2. Chronological Work Done in This Chat

### Phase A: Global Skills Setup
- Added requested external skills to global skills configuration for reuse: `Gravitas`, `superpowers`, `anatomy`, `emilkowal.ski`, and `impeccable`.

### Phase B: Scoring Audit & Dev Score Rebalance (`scripts/scoring.py`)
- **Problem:** Members could inflate their Developer Score by spamming trivial commits.
- **Changes Made (`scripts/scoring.py`):**
  - **Commits:** Reduced weight from `0.2` pts/commit to `0.1` pts/commit and lowered cap from `200` pts to **`100` pts** (target: `1,000` valid commits).
  - **Repositories:** Reallocated the `100` points removed from commits into public non-fork repositories, raising the repo cap from `50` pts to **`150` pts** (target: `30` repos at `5.0` pts/repo).
  - **Pull Requests:** **`175` pts** max (target: `20` PRs).
  - **Issues:** **`75` pts** max (target: `25` issues).
  - **Total Cap Structure (1200 pts max):**
    - DSA Score: **500 pts** (Ratings 250 + Volume 150 + Contests 100)
    - Dev Score: **500 pts** (`min(500, commits_pts + repos_pts + prs_pts + issues_pts)`)
    - Consistency Bonus: **200 pts** (`active_days` target 150 → 100 pts + `max_streak` target 30 → 100 pts)

### Phase C: Branch Merges & Leaderboard Empty-State Fix
- Merged `krystal-tracker` changes with `main` and verified local frontend dev server.
- **Root Cause Diagnosed ("No Data Yet" on Leaderboard):**
  - `getDailyLeaderboard()` in `frontend/src/services/codexApi.ts` strictly filtered `.eq("snapshot_date", today)` in UTC.
  - Because GitHub Actions cron (`0 0,12 * * *` UTC = 05:30 AM & 05:30 PM IST) can be queued/delayed or run before UTC midnight rollover (e.g., 01:14 AM IST = 19:44 UTC previous day), querying UTC `today` before the first sync completed returned 0 rows and triggered `<EmptyState />`.
- **Fix Applied (`codexApi.ts`):**
  - Implemented a two-stage query in `getDailyLeaderboard()`: try today's UTC snapshot first; if empty, query the latest available `snapshot_date` (`ORDER BY snapshot_date DESC LIMIT 1`) and return that completed dataset.

### Phase D: Monthly Winners Investigation
- Audited Supabase schema and codebase for Arena winner persistence:
  - No dedicated `arena_winners` / `monthly_winners` table exists in Supabase.
  - Historical daily rows in `activity_snapshots` are preserved indefinitely, allowing past months to be computed dynamically on demand (which was subsequently implemented via `getMonthlyLeaderboard(targetYear, targetMonth)` in `codexApi.ts` + the Winners Archive modal in `Arena.tsx` starting November 2026).

### Phase E: Two-Pass Dead Code Cleanup & Bug Audit
- **Pass 1 (`3756497`):**
  - Deleted orphaned `frontend/src/components/leaderboard/LeaderboardRow.tsx`, `frontend/src/App.css`, and OneDrive conflict copy `App.css 13-03-07-750.css`.
  - Removed redundant `getClubGithubHeatmap()` call and unused `githubHeatmap` state from `useLeaderboard.ts`.
  - Removed duplicate empty check in `LeaderboardList.tsx`.
  - Removed unused `battlegroundRef` and memoized `filterList` with `useCallback` in `Arena.tsx`.
  - Extracted `getCommits` & `processPlatform` helpers and added `MonthlySnapshotRow` typing in `codexApi.ts`.
- **Pass 2 (`1a513a6`):**
  - Fixed division roster blackout in `Arena.tsx` when fewer than 3 members exist (`isPodiumActive` now requires `dsaSorted.length >= 3` / `devSorted.length >= 3`).
  - Added UUID fallback detection in `getMemberProfile()` (`codexApi.ts`) so members without `github_handle` resolve cleanly by `id`.
  - Aligned Arena countdown & month calculation strictly to UTC with `Math.max(0, ...)`.
  - Fixed light-mode favicon path in `frontend/index.html` (`/codex_light.png` → `/code_light.png`).
  - Replaced `any` casts with explicit `React.ReactElement<React.HTMLAttributes<SVGElement>>` & `ActivityDay` types in `ClubActivityCalendar.tsx`.
  - Deleted unused duplicate/template assets (`Codex ID.png`, `Codex ID_back.png`, `react.svg`, `vite.svg`).
- Drafted clean PR title and description for introducing the Leaderboard & Arena ecosystem.

### Phase F: Standalone takeUforward (TUF) Integration
- **Git History Exploration:** Reviewed original TUF implementation (`de0001b`, `4e7adb9`, `b6c5293`) and subsequent removal (`d80442d`, `67e5b6c`).
- **Scoped Re-implementation (Data Fetching & Individual Profile Display Only):**
  - **Migration SQL (`scripts/migrations/add_tuf_columns.sql`):** Adds `members.tuf_handle` and `activity_snapshots.tuf_solved/tuf_easy/tuf_medium/tuf_hard`.
  - **Fetcher (`scripts/fetchers/tuf.py`):** Scrapes `https://takeuforward.org/profile/{handle}` directly (Next.js RSC `byPlatform.TUF` + SSR DOM fallback, mirroring `codechef.py`) to get accurate `tuf_solved` and Basic/Core/Pro (`tuf_easy`/`tuf_medium`/`tuf_hard`) metrics with `clean_handle`, semaphore pacing (`1.5s`), challenge/404 detection, and retry backoff.
  - **Sync Pipeline (`scripts/main.py`):** Syncs `tuf_solved`, `tuf_easy`, `tuf_medium`, `tuf_hard` with monotonicity protection only when `tuf_handle` is configured.
  - **Frontend Profile (`codexApi.ts`, `PlatformOverview.tsx`, `DifficultyBreakdown.tsx`):** Fetches `tuf_*` fields in `getMemberProfile()` (with `isMissingColumnError` fallback until SQL migration runs) and renders a standalone `takeUforward` card (plus difficulty bars when `easy + medium + hard > 0`).
  - **Strict Exclusions Enforced:** Excluded from `scripts/scoring.py`, `calculate_total_activity()` / streaks / active days, `topic_stats` / `badges_detail`, `Leaderboard`, `Arena`, `HeroMetrics` Total Solved, `SkillDistribution`, and `PlatformOverview` volume donut.
  - **Tests (`scripts/tests/test_sync_safety.py`):** Added unit tests covering TUF parsing, invalid handles, monotonicity, and zero impact on score/streaks (31 tests total).

---

## 3. New Changes Merged Since Last Session (`cc8b75a` → `7e2ab42`)

After `1a513a6` and `cc8b75a` (PR #18: Monthly Winners modal, responsive 3-column podium pedestals, mobile typography, `Arena.tsx` cyber-duel HUD), **PRs #21, #22, #26, #27, #28, and #30** were merged into `main`:

### A. Sync Pipeline & Scraper Hardening (PR #22, PR #26, PR #30)

1. **Transient Retry & Handle Safety (`scripts/fetchers/utils.py`, `hackerrank.py`, `codechef.py`, `codeforces.py`, `leetcode.py`)**
   - `safe_fetch()` now retries with `retry_delay()` on `TimeoutError`, HTTP `500/502/503/504`, and transient exceptions (no retry on `400/404`).
   - `clean_handle()` handles case-insensitive `http://`/`https://` URLs; all fetchers use `urllib.parse.quote(clean_h, safe="")`.
   - `hackerrank.py`: Allows `"retrieved"` message in valid payloads while explicitly rejecting `"status": "error"`, `"error"`, `"does not exist"`, or `"not found"`; validates `isinstance(data, dict)` or `isinstance(badges, list)`.
   - `codechef.py`: Retries on `429, 500, 502, 503, 504` and transient client/timeout errors; removed loose `/users/<handle>` substring check from validity detection.
   - `leetcode.py`: Null-safe `(badges_resp.get("data") or {}).get("matchedUser")`.

2. **GitHub Fetcher & Heatmap Backfill Safety (`scripts/fetchers/github.py`, `scripts/backfill_club_github.py`)**
   - `github.py`: Safe nested dict extraction; `prs_ok` and `issues_ok` now require `not data.get("incomplete_results")`.
   - `backfill_club_github.py`:
     - Prioritizes `SUPABASE_URL` / `SUPABASE_SERVICE_ROLE_KEY` over `VITE_*` vars.
     - Cleans and deduplicates GitHub handles (`clean_handle`), handles `404` vs transient fetch failure (`None`), and parses comma-formatted counts (`^([\d,]+)`).
     - Aborts upsert (`sys.exit(1)`) if any handle fails or 0 valid calendars return, preventing partial failures from wiping `club_github_history`.

3. **Snapshot Monotonicity, GFG Scoring, Badges & Streak Integrity (`scripts/main.py`, `scripts/scoring.py`)**
   - **GitHub Repos Decoupling (`main.py`):** Rolling GitHub commit dips no longer freeze `github_repos` (commits and repos have separate monotonicity guards under `gql_ok`).
   - **Max Rating & Contest Monotonicity (`main.py`):** `codeforces_max_rating`, `leetcode_max_rating`, and `leetcode_contests` enforce `max(new, prev)` so historical peaks never regress.
   - **GFG Stats & Unaccounted Problems (`fetchers/gfg.py`, `main.py`, `scoring.py`):**
     - Added `_stats_ok` flag in `fetchers/gfg.py`; guarded `topicAnalysis` against `None`/non-dict items.
     - `scoring.py`: Added `unaccounted = max(0, gfg_solved - gfg_breakdown_sum)` weighted at `1.5` pts each so problems outside difficulty buckets still count fairly.
   - **Topic & Badge Merge Hardening (`main.py`):**
     - `sanitize_topic_map` regex updated from `simple` to `^simple$` so legitimate topics containing `"simple"` aren't stripped.
     - `calculate_total_activity` uses `or 0` for all fields to tolerate `None` values in JSON rows.
     - `badges_detail` now merges per-platform (`lc_badges_failed`, `lc_contest_failed`, `hr_badges_failed`) and deduplicates by `(platform, name)`, preserving icons when contest queries fail.
   - **Streak & Baseline Protection (`main.py`):**
     - Auto-seeded 1st-of-month snapshots set `is_baseline = True`.
     - Added `_coded_on_yesterday_snap()`: during `days_since_snap == 1` or `2` (grace window), checks `day_before_gap <= 2` and ignores `is_baseline` rows before advancing/preserving `current_streak`.
   - **Expanded Test Suite (`scripts/tests/test_sync_safety.py`):** Increased from 13 to **29 unit tests** covering partial fails, null payloads, GFG unaccounted solves, badge deduplication, gap streaks, and backfill abort safety.

### B. Leaderboard, Arena, Calendar & Profile Fixes (PR #27)

1. **Data Fetching & Error Propagation (`frontend/src/services/codexApi.ts`, `useLeaderboard.ts`)**
   - `getMonthlyLeaderboard(targetYear?, targetMonth?)`:
     - Supports querying archived months via `.gte("snapshot_date", lastDayStr)` and `.lte("snapshot_date", lastDayTargetStr)` with deterministic `.order("snapshot_date", { ascending: true }).order("member_id", { ascending: true })`.
     - Fixes `monthly_prs` tracking by iterating snapshots chronologically with `maxPrSeen` + `processPlatform()` (capping surges/backfills like DSA problems instead of raw `latest - baseline`).
     - Propagates query errors via `throw new Error(...)` / `throw err` instead of returning `[]`.
   - `getClubStatsSummary()` returns `null` on error instead of fake zeroes; `getMemberProfile()` throws if the snapshot query fails.
   - `useLeaderboard.ts`: Adds `member_id` to `LeaderboardMember`, prioritizes `(valid_github_commits || github_contributions)`, safely uses optional chaining (`entry.members?.full_name`), and trims `searchQuery`.

2. **Arena UI & UX (`frontend/src/pages/Arena.tsx`)**
   - Fixed error display (`error` banner for main Arena load, `historicalError` banner inside Monthly Winners modal).
   - Fixed async race condition when clicking month tabs rapidly via `winnersRequestIdRef`.
   - Updated profile links in Monthly Winners modal from broken `/member/...` to `/profile/${member.handle}` (and guarded `getCompetitorAvatars` against UUID fallback strings triggering 404 GitHub avatar requests).
   - Fixed `gapToFirst` / `gapToSecond` overtake badges by adding `+ 1` (`ceil(leader - self + 1)`).
   - Replaced scroll-blocking `overflow-hidden touch-none` on modals with `max-h-[90vh] overflow-y-auto`.
   - Updated Rank Mechanism modal copy ("pull requests opened") and tier grid (`#1 APEX`, `#2-3 TIER 1 (APEX)`, `#4-10 DIAMOND`, `#11+ CONTENDER`).

3. **Leaderboard, Heatmaps, Avatars & Profile Cards**
   - `ClubActivityCalendar.tsx` & `OpenSourceContributions.tsx`: Removed incorrect array reversal (`[...days].reverse()` / `transformData`) that scrambled weekday rows; renders Problem Solving and GitHub Commits sections independently when populated.
   - `LeaderboardTable.tsx` & `LeaderboardList.tsx`: Clamped pagination `safePage`, added `key={`${sortMode}-${isSearchActive}`}` to reset page cleanly when switching tabs/search, added `"No Matching Members"` search empty state, and added `member_id` fallback for profile links (`LeaderboardList.tsx`, `LeaderboardPodium.tsx`).
   - `AvatarImage.tsx`: Replaced effect-driven `setState` with synchronous initial state / prop change handling via `resolveInitialAvatar` + UUID handle guard (`UUID_RE`).
   - `HoloCard.tsx`: Eliminated dual `onerror` stage-advancement race between the hidden preloader `Image` and the visible `<img>` element.
   - `PlatformOverview.tsx` & `ContestRankings.tsx`: Normalized handle URLs safely (`clean`, `safeHttp`) and made rating font sizes responsive.

### C. Frontend Security, Routing, Sitemap & Content Fixes (PR #28)

- `frontend/src/lib/utils.ts`: Added `safeExternalUrl(url, allowRelative)` blocking `javascript:`, `//`, and `/\` open-redirect bypasses; reverted accidental edits to `mockData.ts`.
- `frontend/src/App.tsx`: Added wildcard `<Route path="*" element={<Navigate to="/" replace />} />`.
- `frontend/vite.config.ts`: Updated `vite-plugin-sitemap` `dynamicRoutes` to include `/projects`, `/team`, `/leaderboard`, `/arena`; fixed Rollup chunking (`react-router` matched before `react`).
- Hardened URLs, SEO tags, memory/listener cleanup, and Team card back-face `pointerEvents` across `AmbientBackground.tsx`, `CustomCursor.tsx`, `CustomScrollbar.tsx`, `TiltCard.tsx`, `ProjectCard.tsx`, `ProfileHeader.tsx`, `Home.tsx`, `Blogs.tsx`, `BlogDetail.tsx`, `Events.tsx`, `Projects.tsx`, and `Team.tsx`.

---

## 4. Key Files Map (Quick Reference)

| Area | Path | Purpose |
|---|---|---|
| **Scoring Engine** | `scripts/scoring.py` | Bounded 1200-pt calculation (DSA 500 + Dev 500 + Consistency 200) |
| **Sync Pipeline** | `scripts/main.py` | Async batch ingestion, monotonicity guards, streak/active-day engine, badge/topic merge |
| **DB Client** | `scripts/db.py` | Supabase client + paginated active members + snapshot upserts |
| **Platform Fetchers** | `scripts/fetchers/*.py` | Scrapers/APIs for GitHub, LeetCode, Codeforces, CodeChef, GFG, HackerRank + `utils.py` retries |
| **Heatmap Backfill** | `scripts/backfill_club_github.py` | 365-day club GitHub contribution aggregator -> `club_github_history` |
| **Backend Tests** | `scripts/tests/` | `test_sync_safety.py` & `test_codechef.py` (31 tests total) |
| **Cron Workflow** | `.github/workflows/sync.yml` | Runs `scripts/main.py` at `00:00` and `12:00 UTC` + `workflow_dispatch` |
| **Frontend API** | `frontend/src/services/codexApi.ts` | Supabase queries (`getDailyLeaderboard`, `getMonthlyLeaderboard`, `getMemberProfile`, heatmaps) |
| **Leaderboard** | `frontend/src/pages/Leaderboard.tsx`, `hooks/useLeaderboard.ts`, `components/leaderboard/*` | Lifetime Colosseum rankings, command center, skill donut, 3D podium, paginated list |
| **Monthly Arena** | `frontend/src/pages/Arena.tsx`, `components/ui/HoloCard.tsx` | Monthly DSA/DEV divisions, Threat Radar, Rank modal, Monthly Winners archive modal |
| **Activity Calendar** | `frontend/src/components/ClubActivityCalendar.tsx` | Club Problem Solving + GitHub Commit heatmaps |
| **URL Safety Utils** | `frontend/src/lib/utils.ts` | `cn()` and `safeExternalUrl()` |

---

## 5. Next-Session Guidelines

1. **Before Starting New Work:**
   - Run `git status` & `git pull origin main` in `codex-main` to verify sync.
   - Check backend tests with `Set-Location "codex-main\scripts"; py -m unittest discover tests`.
   - Check frontend build with `Set-Location "codex-main\frontend"; npm run build`.
2. **Known Future Enhancement Opportunity:**
   - Currently, Arena monthly winners are calculated live from `activity_snapshots` by month range (`getMonthlyLeaderboard(year, month)` starting Nov 2026). If permanent frozen/awarded records are desired later (e.g., if `members.is_active` changes or scoring rules change retroactively), introduce an `arena_monthly_winners` table in Supabase populated on the 1st of each month.
3. **Always Update This File:** Append or update sections in `PROJECT_CONTEXT.md` after major merges or refactors to prevent context loss across sessions.
