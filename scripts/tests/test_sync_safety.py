import sys
import types
import unittest
from pathlib import Path
from unittest.mock import AsyncMock, patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

sys.modules.setdefault("supabase", types.SimpleNamespace(Client=object, create_client=lambda *_: None))
sys.modules.setdefault("dotenv", types.SimpleNamespace(load_dotenv=lambda *args, **kwargs: None))

import db
import main


FAILED_CODECHEF = {
    "codechef_rating": 0,
    "codechef_max_rating": 0,
    "codechef_solved": 0,
    "cc_contests_attended": 0,
    "_fetch_ok": False,
}


class SnapshotSafetyTests(unittest.IsolatedAsyncioTestCase):
    async def test_skips_a_new_member_when_a_linked_platform_fails(self):
        member = {"id": "member-1", "full_name": "New Member", "codechef_handle": "unreachable"}

        with patch.object(main, "fetch_codechef", new=AsyncMock(return_value=FAILED_CODECHEF)), patch.object(db, "get_recent_snapshots", return_value=[]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result, {"_skip_sync": True})

    async def test_preserves_an_existing_platform_record_when_fetch_fails(self):
        previous = {
            "snapshot_date": "2026-11-14",
            "codechef_rating": 1255,
            "codechef_max_rating": 1255,
            "codechef_solved": 161,
            "codechef_contests": 7,
        }
        member = {"id": "member-1", "full_name": "Existing Member", "codechef_handle": "zesty_wasp_34"}

        with patch.object(main, "fetch_codechef", new=AsyncMock(return_value=FAILED_CODECHEF)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result["codechef_rating"], 1255)
        self.assertEqual(result["codechef_max_rating"], 1255)
        self.assertEqual(result["codechef_solved"], 161)
        self.assertEqual(result["codechef_contests"], 7)

    async def test_preserves_codeforces_rating_when_user_info_fails_but_status_succeeds(self):
        previous = {
            "snapshot_date": "2026-11-14",
            "codeforces_rating": 1850,
            "codeforces_max_rating": 1850,
            "codeforces_rank_title": "Candidate Master",
            "codeforces_solved": 150,
            "codeforces_contests": 25,
        }
        member = {"id": "member-cf", "full_name": "CF Master", "codeforces_handle": "tourist"}
        # user.status succeeded (solved 152), but user.info timed out (rating 0)
        cf_partial = {
            "codeforces_rating": 0,
            "codeforces_max_rating": 0,
            "codeforces_rank_title": "Unrated",
            "codeforces_solved": 152,
            "cf_contests_attended": 25,
            "_info_ok": False,
            "_status_ok": True,
            "_rating_ok": True,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_codeforces", new=AsyncMock(return_value=cf_partial)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result["codeforces_rating"], 1850)
        self.assertEqual(result["codeforces_max_rating"], 1850)
        self.assertEqual(result["codeforces_rank_title"], "Candidate Master")
        self.assertEqual(result["codeforces_solved"], 152)

    async def test_preserves_github_prs_and_issues_when_search_api_rate_limits(self):
        previous = {
            "snapshot_date": "2026-11-14",
            "raw_github_commits": 100,
            "valid_github_commits": 100,
            "github_contributions": 100,
            "github_repos": 15,
            "github_prs": 30,
            "github_issues": 12,
        }
        member = {"id": "member-gh", "full_name": "GH Dev", "github_handle": "octocat"}
        # GraphQL succeeded (commits 105), but Search API 403 throttled PRs and issues to 0
        gh_partial = {
            "github_contributions": 105,
            "github_repos": 15,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True,
            "_prs_ok": False,
            "_issues_ok": False,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_partial)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result["github_contributions"], 105)
        self.assertEqual(result["github_prs"], 30)
        self.assertEqual(result["github_issues"], 12)

    async def test_increments_active_days_when_activity_detected(self):
        previous = {
            "snapshot_date": "2026-11-14",
            "active_days": 14,
            "raw_github_commits": 10,
            "valid_github_commits": 10,
            "github_contributions": 10,
        }
        member = {"id": "member-act", "full_name": "Active Coder", "github_handle": "coder"}
        gh_new = {
            "github_contributions": 12,
            "github_repos": 1,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True,
            "_prs_ok": True,
            "_issues_ok": True,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_new)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result["active_days"], 15)

    async def test_streak_grace_window_across_missed_day(self):
        previous = {
            "snapshot_date": "2026-11-13",  # 2 days ago (missed sync on 2026-11-14)
            "active_days": 20,
            "current_streak": 5,
            "max_streak": 5,
            "raw_github_commits": 10,
            "valid_github_commits": 10,
            "github_contributions": 10,
        }
        member = {"id": "member-str", "full_name": "Streak Hero", "github_handle": "hero"}
        gh_new = {
            "github_contributions": 15,
            "github_repos": 1,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True,
            "_prs_ok": True,
            "_issues_ok": True,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_new)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        # Streak should increment from 5 to 6 instead of collapsing to 1
        self.assertEqual(result["current_streak"], 6)
        self.assertEqual(result["max_streak"], 6)

    async def test_preserves_leetcode_contest_metrics_when_contest_endpoint_fails(self):
        previous = {
            "snapshot_date": "2026-11-14",
            "leetcode_total": 200,
            "leetcode_easy": 100,
            "leetcode_medium": 80,
            "leetcode_hard": 20,
            "leetcode_rating": 1850,
            "leetcode_max_rating": 1900,
            "leetcode_contests": 15,
        }
        member = {"id": "member-lc", "full_name": "LC Knight", "leetcode_handle": "knight123"}
        lc_partial = {
            "leetcode_total": 201,
            "leetcode_easy": 100,
            "leetcode_medium": 81,
            "leetcode_hard": 20,
            "leetcode_rating": 0,
            "leetcode_max_rating": 0,
            "lc_contests_attended": 0,
            "_summary_ok": True,
            "_contest_ok": False,
            "_badges_ok": True,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_partial)), patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        self.assertEqual(result["leetcode_total"], 201)
        self.assertEqual(result["leetcode_rating"], 1850)
        self.assertEqual(result["leetcode_max_rating"], 1900)
        self.assertEqual(result["leetcode_contests"], 15)

    async def test_streak_persists_when_rolling_github_contributions_drop(self):
        # 1-year rolling calendar dropped past contributions from 500 to 495, but member solved 1 new question
        previous = {
            "snapshot_date": "2026-11-14",
            "current_streak": 10,
            "max_streak": 10,
            "valid_github_commits": 50,
            "raw_github_commits": 500,
            "github_contributions": 500,
            "leetcode_total": 100,
        }
        member = {"id": "member-rolling", "full_name": "Rolling Hero", "leetcode_handle": "hero"}
        lc_data = {
            "leetcode_total": 101,  # Solved 1 problem today
            "leetcode_easy": 101,
            "leetcode_medium": 0,
            "leetcode_hard": 0,
            "_summary_ok": True,
            "_contest_ok": True,
            "_badges_ok": True,
            "_fetch_ok": True,
        }
        # GitHub contributions rolled off from 500 to 495
        gh_data = {
            "github_contributions": 495,
            "github_repos": 5,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True,
            "_prs_ok": True,
            "_issues_ok": True,
            "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_data)), \
             patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_data)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-15")

        # Streak should increment from 10 to 11 because valid_github_commits + leetcode_total advanced
        self.assertEqual(result["current_streak"], 11)

    def test_clean_handle_normalizes_urls_and_symbols(self):
        from fetchers import clean_handle
        self.assertEqual(clean_handle("https://leetcode.com/u/john_doe/"), "john_doe")
        self.assertEqual(clean_handle("https://github.com/octocat/"), "octocat")
        self.assertEqual(clean_handle("  @tourist  "), "tourist")
        self.assertEqual(clean_handle("https://codeforces.com/profile/petr"), "petr")
        self.assertEqual(clean_handle("https://www.codechef.com/users/chef_123"), "chef_123")
        self.assertEqual(clean_handle(""), "")
        self.assertEqual(clean_handle(None), "")

    async def test_new_member_with_valid_hackerrank_is_not_skipped(self):
        member = {
            "id": "1f7e6fd6-6585-4319-9088-5276a0263ca2",
            "full_name": "Aditya Gupta",
            "github_handle": "adityagupta2786",
            "leetcode_handle": "adityagupta2786",
            "gfg_handle": "adityagupta2786",
            "hackerrank_handle": "aditya_gupta2781",
        }
        gh_data = {"github_contributions": 10, "github_repos": 1, "github_prs": 0, "github_issues": 0, "_gql_ok": True, "_fetch_ok": True}
        lc_data = {"leetcode_total": 5, "leetcode_easy": 5, "leetcode_medium": 0, "leetcode_hard": 0, "_summary_ok": True, "_fetch_ok": True}
        gfg_data = {"gfg_solved": 2, "gfg_score": 2, "gfg_school": 0, "gfg_basic": 0, "gfg_easy": 2, "gfg_medium": 0, "gfg_hard": 0, "_fetch_ok": True}
        hr_data = {"hackerrank_badges": 1, "hr_badges_list": [{"id": "java", "name": "Java"}], "hr_topics": {}, "_fetch_ok": True}

        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_data)), \
             patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_data)), \
             patch.object(main, "fetch_gfg", new=AsyncMock(return_value=gfg_data)), \
             patch.object(main, "fetch_hackerrank", new=AsyncMock(return_value=hr_data)), \
             patch.object(db, "get_recent_snapshots", return_value=[]):
            result = await main.sync_member_async(object(), object(), member, "2026-11-22")

        self.assertNotIn("_skip_sync", result)
        self.assertEqual(result["hackerrank_badges"], 1)
        self.assertEqual(result["_is_new_member"], True)

    async def test_fetch_hackerrank_validates_retrieved_message_payload(self):
        from fetchers.hackerrank import fetch_hackerrank
        from unittest.mock import MagicMock
        badges_resp = {
            "status": "success",
            "message": "retrieved",
            "badges": [{"id": "java", "displayName": "Java"}],
            "data": {"count": 1, "list": [{"id": "java", "name": "Java"}]}
        }
        stats_resp = {
            "status": "success",
            "message": "retrieved",
            "data": {"topicAnalysis": [{"topic": "Introduction", "count": 10}]}
        }
        with patch("fetchers.hackerrank.safe_fetch", new=AsyncMock(side_effect=[badges_resp, stats_resp])):
            res = await fetch_hackerrank(MagicMock(), "aditya_gupta2781")

        self.assertTrue(res["_fetch_ok"])
        self.assertEqual(res["hackerrank_badges"], 1)
        self.assertEqual(res["hr_topics"], {"Introduction": 10})

    async def test_fetch_hackerrank_rejects_error_payload(self):
        from fetchers.hackerrank import fetch_hackerrank
        from unittest.mock import MagicMock
        err_resp = {
            "status": "error",
            "message": "user does not exist",
            "badges": [],
            "data": None
        }
        with patch("fetchers.hackerrank.safe_fetch", new=AsyncMock(return_value=err_resp)):
            res = await fetch_hackerrank(MagicMock(), "non_existent_user")

        self.assertFalse(res["_fetch_ok"])
        self.assertEqual(res["hackerrank_badges"], 0)

    async def test_preserves_gfg_breakdown_when_stats_endpoint_fails(self):
        from fetchers.gfg import fetch_gfg
        from unittest.mock import MagicMock
        previous = {
            "snapshot_date": "2026-12-13",
            "gfg_solved": 100,
            "gfg_score": 100,
            "gfg_school": 10,
            "gfg_basic": 10,
            "gfg_easy": 30,
            "gfg_medium": 40,
            "gfg_hard": 10,
            "topic_stats": {"gfg": {"Arrays": 20}},
        }
        member = {"id": "m-gfg", "full_name": "GFG User", "gfg_handle": "gfg_user"}
        with patch("fetchers.gfg.safe_fetch", new=AsyncMock(side_effect=[{"data": {"totalSolved": 101}}, {}, {}])):
            gfg_data = await fetch_gfg(MagicMock(), "gfg_user")

        self.assertTrue(gfg_data["_fetch_ok"])
        self.assertFalse(gfg_data["_stats_ok"])

        with patch.object(main, "fetch_gfg", new=AsyncMock(return_value=gfg_data)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        self.assertEqual(res["gfg_solved"], 101)
        self.assertEqual(res["gfg_medium"], 40)
        self.assertEqual(res["gfg_hard"], 10)
        self.assertEqual(res["topic_stats"]["gfg"], {"Arrays": 20})

    async def test_preserves_badges_per_platform_on_partial_failure(self):
        previous = {
            "snapshot_date": "2026-12-13",
            "badges_detail": [
                {"platform": "leetcode", "id": "b1", "name": "50 Days Badge"},
                {"platform": "hackerrank", "id": "sql", "name": "SQL"},
            ],
        }
        member = {"id": "m-badges", "full_name": "Badge User", "leetcode_handle": "lc", "hackerrank_handle": "hr"}
        lc_failed = {
            "leetcode_total": 10, "leetcode_easy": 10, "leetcode_medium": 0, "leetcode_hard": 0,
            "_summary_ok": True, "_contest_ok": True, "_badges_ok": False, "_lc_badges_list": [], "_fetch_ok": True,
        }
        hr_ok = {
            "hackerrank_badges": 1, "hr_badges_list": [{"id": "sql", "name": "SQL"}], "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_failed)), \
             patch.object(main, "fetch_hackerrank", new=AsyncMock(return_value=hr_ok)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        platforms = {b["platform"] for b in res["badges_detail"]}
        self.assertEqual(platforms, {"leetcode", "hackerrank"})

    async def test_repo_count_updates_during_rolling_github_commit_dip(self):
        previous = {
            "snapshot_date": "2026-12-13",
            "raw_github_commits": 500,
            "valid_github_commits": 500,
            "github_contributions": 500,
            "github_repos": 10,
        }
        member = {"id": "m-repo", "full_name": "Repo Builder", "github_handle": "builder"}
        gh_data = {
            "github_contributions": 495,
            "github_repos": 15,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_data)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        self.assertEqual(res["raw_github_commits"], 495)
        self.assertEqual(res["valid_github_commits"], 500)
        self.assertEqual(res["github_repos"], 15)

    async def test_streak_does_not_reset_against_auto_seeded_baseline(self):
        day1 = {"snapshot_date": "2026-12-14", "leetcode_total": 10, "current_streak": 1, "active_days": 1, "max_streak": 1}
        baseline = {"snapshot_date": "2026-12-01", "leetcode_total": 10, "current_streak": 1, "active_days": 1, "max_streak": 1}
        lc_day2 = {"leetcode_total": 11, "leetcode_easy": 11, "leetcode_medium": 0, "leetcode_hard": 0, "_summary_ok": True, "_contest_ok": True, "_badges_ok": True, "_fetch_ok": True}
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_day2)), \
             patch.object(db, "get_recent_snapshots", return_value=[day1, baseline]):
            res = await main.sync_member_async(object(), object(), {"id": "m-new", "full_name": "New", "leetcode_handle": "u"}, "2026-12-15")

        self.assertEqual(res["current_streak"], 2)
        self.assertEqual(res["max_streak"], 2)

    async def test_streak_does_not_reset_against_flagged_adjacent_baseline(self):
        day1 = {"snapshot_date": "2026-12-02", "leetcode_total": 10, "current_streak": 1, "active_days": 1, "max_streak": 1}
        baseline = {"snapshot_date": "2026-12-01", "is_baseline": True, "leetcode_total": 10, "current_streak": 1, "active_days": 1, "max_streak": 1}
        lc_day2 = {"leetcode_total": 11, "leetcode_easy": 11, "leetcode_medium": 0, "leetcode_hard": 0, "_summary_ok": True, "_contest_ok": True, "_badges_ok": True, "_fetch_ok": True}
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_day2)), \
             patch.object(db, "get_recent_snapshots", return_value=[day1, baseline]):
            res = await main.sync_member_async(object(), object(), {"id": "m-new2", "full_name": "New2", "leetcode_handle": "u"}, "2026-12-03")

        self.assertEqual(res["current_streak"], 2)

    def test_backfill_aborts_upsert_and_exits_nonzero_on_fetch_failure(self):
        import os
        from unittest.mock import MagicMock
        with patch.dict(os.environ, {"SUPABASE_URL": "https://example.supabase.co", "SUPABASE_SERVICE_ROLE_KEY": "stub"}, clear=False):
            import backfill_club_github
        mock_sb = MagicMock()
        mock_sb.table.return_value.select.return_value.eq.return_value.range.return_value.execute.return_value.data = [{"github_handle": "https://github.com/octocat"}]
        with patch.object(backfill_club_github, "supabase", mock_sb), \
             patch.object(backfill_club_github, "fetch_github_native_contributions", return_value=None) as mock_fetch:
            with self.assertRaises(SystemExit) as ctx:
                backfill_club_github.backfill()
        mock_fetch.assert_called_once_with("octocat")
        self.assertEqual(ctx.exception.code, 1)
        mock_sb.table.return_value.upsert.assert_not_called()

    async def test_preserves_hr_badges_when_hr_returns_fewer_badges_ok(self):
        previous = {
            "snapshot_date": "2026-12-13",
            "hackerrank_badges": 3,
            "badges_detail": [
                {"platform": "leetcode", "id": "50d", "name": "50 Days"},
                {"platform": "hackerrank", "id": "sql", "name": "SQL"},
            ],
        }
        member = {"id": "m-hr-drop", "full_name": "HR Drop", "leetcode_handle": "lc", "hackerrank_handle": "hr"}
        lc_ok = {
            "leetcode_total": 10, "leetcode_easy": 10, "leetcode_medium": 0, "leetcode_hard": 0,
            "_summary_ok": True, "_contest_ok": True, "_badges_ok": True,
            "_lc_badges_list": [{"name": "50 Days", "icon": "https://lc/icon.png"}], "_fetch_ok": True,
        }
        hr_dropped = {"hackerrank_badges": 0, "hr_badges_list": [], "_fetch_ok": True}
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_ok)), \
             patch.object(main, "fetch_hackerrank", new=AsyncMock(return_value=hr_dropped)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        self.assertEqual(res["hackerrank_badges"], 3)
        self.assertEqual({b["platform"] for b in res["badges_detail"]}, {"leetcode", "hackerrank"})

    async def test_deduplicates_lc_badge_and_preserves_contest_badge(self):
        previous = {
            "snapshot_date": "2026-12-13",
            "badges_detail": [
                {"platform": "leetcode", "id": "Knight", "name": "Knight", "icon": "https://lc/knight.png"},
                {"platform": "leetcode", "id": "lc_badge", "name": "Guardian"},
            ],
        }
        member = {"id": "m-lc-b", "full_name": "LC Badge", "leetcode_handle": "lc"}
        lc_gql_fail = {
            "leetcode_total": 10, "leetcode_easy": 10, "leetcode_medium": 0, "leetcode_hard": 0,
            "_summary_ok": True, "_contest_ok": True, "_badges_ok": False,
            "lc_badge_name": "Knight", "_lc_badges_list": [], "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_gql_fail)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        knights = [b for b in res["badges_detail"] if b["name"] == "Knight"]
        self.assertEqual(len(knights), 1)
        self.assertEqual(knights[0].get("icon"), "https://lc/knight.png")

    async def test_preserves_lc_contest_badge_when_contest_fails(self):
        previous = {
            "snapshot_date": "2026-12-13",
            "badges_detail": [{"platform": "leetcode", "id": "lc_badge", "name": "Knight"}],
        }
        member = {"id": "m-lc-cf", "full_name": "LC Contest Fail", "leetcode_handle": "lc"}
        lc_contest_fail = {
            "leetcode_total": 10, "leetcode_easy": 10, "leetcode_medium": 0, "leetcode_hard": 0,
            "_summary_ok": True, "_contest_ok": False, "_badges_ok": True,
            "lc_badge_name": "", "_lc_badges_list": [{"name": "50 Days", "icon": "https://lc/50.png"}], "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_contest_fail)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-14")

        self.assertEqual({b["name"] for b in res["badges_detail"]}, {"Knight", "50 Days"})

    async def test_null_json_fields_do_not_crash_fetchers(self):
        from fetchers.github import fetch_github
        from fetchers.leetcode import fetch_leetcode
        from fetchers.gfg import fetch_gfg
        from fetchers.hackerrank import fetch_hackerrank
        from unittest.mock import MagicMock

        with patch("fetchers.github.safe_fetch", new=AsyncMock(side_effect=[{"data": None}, {"total_count": 5, "incomplete_results": True}, {"total_count": 2}])):
            gh = await fetch_github(MagicMock(), "alice")
        self.assertFalse(gh["_gql_ok"])
        self.assertFalse(gh["_prs_ok"])

        with patch("fetchers.leetcode.safe_fetch", new=AsyncMock(side_effect=[{"submitStats": {}}, {}, {"data": None}])):
            lc = await fetch_leetcode(MagicMock(), "alice")
        self.assertFalse(lc["_badges_ok"])

        with patch("fetchers.gfg.safe_fetch", new=AsyncMock(side_effect=[{"data": {"totalSolved": 10}}, {"data": {"byDifficulty": None, "topicAnalysis": None}}, {}])):
            gfg = await fetch_gfg(MagicMock(), "alice")
        self.assertFalse(gfg["_stats_ok"])

        with patch("fetchers.hackerrank.safe_fetch", new=AsyncMock(side_effect=[{"data": {}, "badges": None}, {}])):
            hr = await fetch_hackerrank(MagicMock(), "alice")
        self.assertEqual(hr["hackerrank_badges"], 0)

    def test_scoring_handles_partial_gfg_breakdown_and_none_activity(self):
        import scoring
        from fetchers.utils import clean_handle
        partial = scoring.calculate_score({"gfg_solved": 101, "gfg_school": 1})
        self.assertGreater(partial["dsa_score"], 12.0)
        self.assertEqual(main.calculate_total_activity({"leetcode_total": None, "github_prs": 3}), 3)
        self.assertEqual(clean_handle("HTTP://github.com/alice/"), "alice")
        self.assertIn("Simple Math", main.sanitize_topic_map({"Simple Math": 4, "simple": 1}))

    async def test_streak_resets_after_idle_gap_day(self):
        day12 = {"snapshot_date": "2026-12-12", "leetcode_total": 100, "current_streak": 5, "active_days": 5, "max_streak": 5}
        day10 = {"snapshot_date": "2026-12-10", "leetcode_total": 100, "current_streak": 5, "active_days": 5, "max_streak": 5}
        lc_day13 = {"leetcode_total": 101, "leetcode_easy": 101, "leetcode_medium": 0, "leetcode_hard": 0, "_summary_ok": True, "_contest_ok": True, "_badges_ok": True, "_fetch_ok": True}
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_day13)), \
             patch.object(db, "get_recent_snapshots", return_value=[day12, day10]):
            res = await main.sync_member_async(object(), object(), {"id": "m-gap", "full_name": "Gap", "leetcode_handle": "u"}, "2026-12-13")

        self.assertEqual(res["current_streak"], 1)

    async def test_monotonic_guards_for_lc_and_cc_ratings_contests(self):
        prev = {
            "snapshot_date": "2026-12-13",
            "leetcode_rating": 1800, "leetcode_max_rating": 2000, "leetcode_contests": 15,
            "codechef_rating": 1500, "codechef_max_rating": 1600, "codechef_solved": 50, "codechef_contests": 10,
        }
        lc = {"leetcode_total": 10, "leetcode_easy": 10, "leetcode_medium": 0, "leetcode_hard": 0, "leetcode_rating": 1750, "leetcode_max_rating": 1750, "lc_contests_attended": 0, "_summary_ok": True, "_contest_ok": True, "_badges_ok": True, "_fetch_ok": True}
        cc = {"codechef_rating": 0, "codechef_max_rating": 0, "codechef_solved": 52, "cc_contests_attended": 0, "_fetch_ok": True}
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc)), \
             patch.object(main, "fetch_codechef", new=AsyncMock(return_value=cc)), \
             patch.object(db, "get_recent_snapshots", return_value=[prev]):
            res = await main.sync_member_async(object(), object(), {"id": "m-mono", "full_name": "Mono", "leetcode_handle": "lc", "codechef_handle": "cc"}, "2026-12-14")

        self.assertEqual(res["leetcode_max_rating"], 2000)
        self.assertEqual(res["leetcode_contests"], 15)
        self.assertEqual(res["codechef_rating"], 1500)
        self.assertEqual(res["codechef_max_rating"], 1600)
        self.assertEqual(res["codechef_contests"], 10)
        self.assertEqual(res["codechef_solved"], 52)

    async def test_tuf_fetcher_parses_and_handles_invalid_inputs(self):
        import json
        from fetchers.tuf import _profile_metrics, fetch_tuf

        rsc_inner = json.dumps({
            "dsaProgress": {
                "byPlatform": {
                    "TUF": {
                        "solved": 206,
                        "categories": [
                            {"label": "Basic", "solved": 68},
                            {"label": "Core", "solved": 131},
                            {"label": "Pro", "solved": 7},
                        ],
                    }
                }
            }
        })
        rsc_html = f"<html><script>self.__next_f.push({json.dumps([1, rsc_inner])})</script></html>"
        self.assertEqual(
            _profile_metrics(rsc_html),
            {"tuf_solved": 206, "tuf_easy": 68, "tuf_medium": 131, "tuf_hard": 7},
        )

        dom_html = '''
        <span class="Profile-module__X__dsaChartSolved">206</span>
        <span class="Profile-module__X__dsaLegendLabel">Basic</span><span class="Profile-module__X__dsaLegendSolved">68</span>
        <span class="Profile-module__X__dsaLegendLabel">Core</span><span class="Profile-module__X__dsaLegendSolved">131</span>
        <span class="Profile-module__X__dsaLegendLabel">Pro</span><span class="Profile-module__X__dsaLegendSolved">7</span>
        '''
        self.assertEqual(
            _profile_metrics(dom_html),
            {"tuf_solved": 206, "tuf_easy": 68, "tuf_medium": 131, "tuf_hard": 7},
        )
        self.assertIsNone(_profile_metrics("<html>Just a moment...</html>"))

        class _Resp:
            def __init__(self, status, text, url="https://takeuforward.org/profile/abhishekraj28"):
                self.status = status
                self._text = text
                self.url = url
                self.headers = {}

            def raise_for_status(self):
                if self.status >= 400:
                    raise RuntimeError(f"HTTP {self.status}")

            async def text(self, **_kwargs):
                return self._text

            async def __aenter__(self):
                return self

            async def __aexit__(self, *args):
                return False

        class _Session:
            def __init__(self, resp):
                self._resp = resp

            def get(self, *args, **kwargs):
                return self._resp

        with patch("fetchers.tuf.asyncio.sleep", new=AsyncMock()):
            ok_res = await fetch_tuf(_Session(_Resp(200, rsc_html)), "https://takeuforward.org/plus/profile/abhishekraj28")
            self.assertTrue(ok_res["_fetch_ok"])
            self.assertEqual((ok_res["tuf_solved"], ok_res["tuf_easy"], ok_res["tuf_medium"], ok_res["tuf_hard"]), (206, 68, 131, 7))

            not_found = await fetch_tuf(_Session(_Resp(404, "Page Not Found | takeUforward")), "missing_user")
            self.assertFalse(not_found["_fetch_ok"])
            self.assertEqual(not_found["tuf_solved"], 0)

            forbidden = await fetch_tuf(_Session(_Resp(403, "Forbidden")), "forbidden_user")
            self.assertFalse(forbidden["_fetch_ok"])

            login_redirect = await fetch_tuf(_Session(_Resp(200, "<html>Login</html>", url="https://takeuforward.org/login")), "redirected")
            self.assertFalse(login_redirect["_fetch_ok"])

            cf_blocked = await fetch_tuf(_Session(_Resp(200, "<title>Just a moment...</title>")), "blocked_user")
            self.assertFalse(cf_blocked["_fetch_ok"])

        class _RetrySession:
            def __init__(self, responses):
                self._responses = list(responses)
                self.calls = 0

            def get(self, *args, **kwargs):
                resp = self._responses[self.calls]
                self.calls += 1
                return resp

        retry_sess = _RetrySession([_Resp(429, "Too many requests"), _Resp(200, rsc_html)])
        with patch("fetchers.tuf.asyncio.sleep", new=AsyncMock()):
            retried = await fetch_tuf(retry_sess, "abhishekraj28")
        self.assertTrue(retried["_fetch_ok"])
        self.assertEqual(retry_sess.calls, 2)
        self.assertEqual(retried["tuf_solved"], 206)

        invalid_handle = await fetch_tuf(object(), "bad handle")
        self.assertFalse(invalid_handle["_fetch_ok"])

    async def test_tuf_stored_for_profile_only_and_excluded_from_scoring_and_streaks(self):
        tuf_payload = {"tuf_solved": 150, "tuf_easy": 50, "tuf_medium": 75, "tuf_hard": 25, "_fetch_ok": True}
        with patch.object(main, "fetch_tuf", new=AsyncMock(return_value=tuf_payload)), \
             patch.object(db, "get_recent_snapshots", return_value=[]):
            res = await main.sync_member_async(
                object(),
                object(),
                {"id": "m-tuf", "full_name": "TUF Only", "tuf_handle": "striver_79"},
                "2026-12-20",
            )

        self.assertEqual(res["tuf_solved"], 150)
        self.assertEqual(res["tuf_easy"], 50)
        self.assertEqual(res["tuf_medium"], 75)
        self.assertEqual(res["tuf_hard"], 25)
        # Excluded from scoring, streaks, active days, and activity calculations
        self.assertEqual(res["dsa_score"], 0.0)
        self.assertEqual(res["dev_score"], 0.0)
        self.assertEqual(res["total_score"], 0.0)
        self.assertEqual(res["current_streak"], 0)
        self.assertEqual(res["active_days"], 0)
        self.assertEqual(main.calculate_total_activity(res), 0)

        # Failed subsequent TUF fetch preserves yesterday's TUF snapshot monotonically
        failed_tuf = {"tuf_solved": 0, "tuf_easy": 0, "tuf_medium": 0, "tuf_hard": 0, "_fetch_ok": False}
        with patch.object(main, "fetch_tuf", new=AsyncMock(return_value=failed_tuf)), \
             patch.object(db, "get_recent_snapshots", return_value=[res]):
            res2 = await main.sync_member_async(
                object(),
                object(),
                {"id": "m-tuf", "full_name": "TUF Only", "tuf_handle": "striver_79"},
                "2026-12-21",
            )
        self.assertEqual(res2["tuf_solved"], 150)
        self.assertEqual(res2["tuf_easy"], 50)

        # Partial breakdown wipe (total increased, but Easy/Medium/Hard came back 0/0/0) preserves breakdown
        partial_tuf = {"tuf_solved": 152, "tuf_easy": 0, "tuf_medium": 0, "tuf_hard": 0, "_fetch_ok": True}
        with patch.object(main, "fetch_tuf", new=AsyncMock(return_value=partial_tuf)), \
             patch.object(db, "get_recent_snapshots", return_value=[res]):
            res3 = await main.sync_member_async(
                object(),
                object(),
                {"id": "m-tuf", "full_name": "TUF Only", "tuf_handle": "striver_79"},
                "2026-12-22",
            )
        self.assertEqual(res3["tuf_solved"], 152)
        self.assertEqual(res3["tuf_easy"], 50)
        self.assertEqual(res3["tuf_medium"], 75)
        self.assertEqual(res3["tuf_hard"], 25)

    async def test_unclamped_github_baseline_unfreezes_commits_after_rolling_drop(self):
        # Exact Shubham Parida scenario: old rolling baseline was 264, live drops to 249,
        # then member pushes +4 on Dec 23 (253) and +7 on Dec 24 (260).
        day0 = {
            "snapshot_date": "2026-12-22",
            "raw_github_commits": 264,
            "valid_github_commits": 264,
            "github_contributions": 264,
            "github_repos": 48,
            "github_prs": 16,
            "current_streak": 0,
            "max_streak": 1,
            "active_days": 5,
        }
        member = {"id": "m-shubham", "full_name": "Shubham Parida", "github_handle": "shubham-parida01"}

        gh_dec23_drop = {
            "github_contributions": 249,
            "_gh_year": 2026,
            "_gh_curr_year_commits": 249,
            "_gh_prev_year_commits": 985,
            "github_repos": 48,
            "github_prs": 16,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_dec23_drop)), \
             patch.object(db, "get_recent_snapshots", return_value=[day0]):
            res1 = await main.sync_member_async(object(), object(), member, "2026-12-23")

        # Baseline resets to 249 when GraphQL succeeds, while monotonic valid stays at 264
        self.assertEqual(res1["raw_github_commits"], 249)
        self.assertEqual(res1["valid_github_commits"], 264)

        gh_dec24 = {
            "github_contributions": 253,
            "_gh_year": 2026,
            "_gh_curr_year_commits": 253,
            "_gh_prev_year_commits": 985,
            "github_repos": 48,
            "github_prs": 16,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_dec24)), \
             patch.object(db, "get_recent_snapshots", return_value=[res1, day0]):
            res2 = await main.sync_member_async(object(), object(), member, "2026-12-24")

        # +4 new commits are credited immediately even though 253 < 264!
        self.assertEqual(res2["raw_github_commits"], 253)
        self.assertEqual(res2["valid_github_commits"], 268)
        self.assertEqual(res2["current_streak"], 1)
        self.assertEqual(res2["active_days"], 6)

        gh_dec25 = {
            "github_contributions": 260,
            "_gh_year": 2026,
            "_gh_curr_year_commits": 260,
            "_gh_prev_year_commits": 985,
            "github_repos": 48,
            "github_prs": 16,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_dec25)), \
             patch.object(db, "get_recent_snapshots", return_value=[res2, res1]):
            res3 = await main.sync_member_async(object(), object(), member, "2026-12-25")

        self.assertEqual(res3["raw_github_commits"], 260)
        self.assertEqual(res3["valid_github_commits"], 275)
        self.assertEqual(res3["current_streak"], 2)
        self.assertEqual(res3["active_days"], 7)

    async def test_github_new_year_rollover_captures_late_dec31_and_jan1_commits(self):
        dec31 = {
            "snapshot_date": "2026-12-31",
            "raw_github_commits": 260,
            "valid_github_commits": 275,
            "github_contributions": 260,
            "github_repos": 48,
            "current_streak": 3,
            "max_streak": 5,
            "active_days": 10,
        }
        member = {"id": "m-ny", "full_name": "NY Coder", "github_handle": "nycoder"}
        # On Jan 1, 2027: 2 late commits landed on Dec 31 (2026 total 260->262) + 3 new commits on Jan 1 (2027 total 3)
        gh_jan1 = {
            "github_contributions": 3,
            "_gh_year": 2027,
            "_gh_curr_year_commits": 3,
            "_gh_prev_year_commits": 262,
            "github_repos": 48,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_jan1)), \
             patch.object(db, "get_recent_snapshots", return_value=[dec31]):
            res = await main.sync_member_async(object(), object(), member, "2027-01-01")

        self.assertEqual(res["raw_github_commits"], 3)
        self.assertEqual(res["valid_github_commits"], 280)
        self.assertEqual(res["active_days"], 11)

        # Real GraphQL failure on New Year's Day preserves previous baseline with 0 delta
        gh_fail = {
            "github_contributions": 0,
            "_gh_year": 2027,
            "_gh_curr_year_commits": 0,
            "_gh_prev_year_commits": 0,
            "_gql_ok": False, "_prs_ok": False, "_issues_ok": False, "_fetch_ok": False,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_fail)), \
             patch.object(db, "get_recent_snapshots", return_value=[dec31]):
            res_fail = await main.sync_member_async(object(), object(), member, "2027-01-01")

        self.assertEqual(res_fail["raw_github_commits"], 260)
        self.assertEqual(res_fail["valid_github_commits"], 275)
        self.assertEqual(res_fail["active_days"], 10)

    async def test_fetch_github_parses_calendar_year_fields_safely(self):
        from unittest.mock import MagicMock
        import fetchers.github as gh_mod

        gql_resp = {
            "data": {
                "user": {
                    "repositories": {"totalCount": 12},
                    "currYear": {"contributionCalendar": {"totalContributions": 258}},
                    "prevYear": {"contributionCalendar": {"totalContributions": 985}},
                }
            }
        }
        with patch.object(gh_mod, "safe_fetch", new=AsyncMock(side_effect=[gql_resp, {"total_count": 4}, {"total_count": 1}])):
            res = await gh_mod.fetch_github(MagicMock(), "shubham-parida01", reference_date="2026-12-25")

        self.assertTrue(res["_gql_ok"])
        self.assertEqual(res["github_contributions"], 258)
        self.assertEqual(res["_gh_curr_year_commits"], 258)
        self.assertEqual(res["_gh_prev_year_commits"], 985)
        self.assertEqual(res["_gh_year"], 2026)
        self.assertEqual(res["github_repos"], 12)
        self.assertEqual(res["github_prs"], 4)
        self.assertEqual(res["github_issues"], 1)

    async def test_github_repos_tracks_live_deletion_when_gql_ok_and_preserves_on_failure(self):
        previous = {
            "snapshot_date": "2026-12-24",
            "raw_github_commits": 260,
            "valid_github_commits": 260,
            "github_contributions": 260,
            "github_repos": 51,
            "github_prs": 16,
            "github_issues": 0,
        }
        member = {"id": "m-repos", "full_name": "Repo Owner", "github_handle": "owner"}
        gh_deleted = {
            "github_contributions": 260,
            "_gh_year": 2026,
            "_gh_curr_year_commits": 260,
            "_gh_prev_year_commits": 900,
            "github_repos": 47,
            "github_prs": 16,
            "github_issues": 0,
            "_gql_ok": True, "_prs_ok": True, "_issues_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_deleted)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-25")

        self.assertEqual(res["github_repos"], 47)

        gh_outage = {
            "github_contributions": 0,
            "github_repos": 0,
            "github_prs": 0,
            "github_issues": 0,
            "_gql_ok": False, "_prs_ok": False, "_issues_ok": False, "_fetch_ok": False,
        }
        with patch.object(main, "fetch_github", new=AsyncMock(return_value=gh_outage)), \
             patch.object(db, "get_recent_snapshots", return_value=[previous]):
            res_fail = await main.sync_member_async(object(), object(), member, "2026-12-25")

        self.assertEqual(res_fail["github_repos"], 51)

    async def test_active_days_heals_legacy_rows_below_max_streak(self):
        legacy = {
            "snapshot_date": "2026-12-24",
            "leetcode_total": 124,
            "current_streak": 0,
            "max_streak": 18,
            "active_days": 14,
        }
        member = {"id": "m-puja", "full_name": "Puja Sharma", "leetcode_handle": "pujashar"}
        lc_same = {
            "leetcode_total": 124,
            "leetcode_easy": 90,
            "leetcode_medium": 34,
            "leetcode_hard": 0,
            "_summary_ok": True, "_contest_ok": True, "_badges_ok": True, "_fetch_ok": True,
        }
        with patch.object(main, "fetch_leetcode", new=AsyncMock(return_value=lc_same)), \
             patch.object(db, "get_recent_snapshots", return_value=[legacy]):
            res = await main.sync_member_async(object(), object(), member, "2026-12-25")

        self.assertEqual(res["max_streak"], 18)
        self.assertEqual(res["active_days"], 18)
