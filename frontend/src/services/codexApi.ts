import { supabase } from "../lib/supabase";

// ── Types ──────────────────────────────────────────────────────────────────

export interface LeaderboardEntry {
  id: string;
  snapshot_date: string;
  total_score: number;
  active_days: number;
  current_streak: number;
  dsa_score: number;
  dev_score: number;
  github_prs: number;
  github_issues: number;
  leetcode_total: number;
  leetcode_easy: number;
  leetcode_medium: number;
  leetcode_hard: number;
  codeforces_solved?: number;
  codechef_solved?: number;
  gfg_solved?: number;
  github_contributions: number;
  raw_github_commits: number;
  valid_github_commits: number;
  codeforces_rating: number;
  codechef_rating: number;
  hackerrank_badges: number;
  contests_attended: number;
  members: {
    id: string;
    full_name: string;
    roll_number: string | null;
    avatar_url: string | null;
    github_handle: string | null;
  };
}

// ── Service ────────────────────────────────────────────────────────────────

/**
 * Fetches today's leaderboard from Supabase.
 *
 * Query:
 *   SELECT activity_snapshots.*, members(id, full_name, roll_number, avatar_url, github_handle)
 *   FROM activity_snapshots
 *   WHERE snapshot_date = <today UTC>
 *   ORDER BY total_score DESC
 *
 * The foreign-key join on `member_id → members.id` is expressed via Supabase's
 * PostgREST syntax: `members(...)` inside the select string.
 */
export async function getDailyLeaderboard(): Promise<LeaderboardEntry[]> {
  const today = new Date().toISOString().slice(0, 10); // "YYYY-MM-DD" UTC

  const selectFields = `
    id,
    snapshot_date,
    total_score,
    active_days,
    current_streak,
    dsa_score,
    dev_score,
    github_prs,
    github_issues,
    leetcode_total,
    leetcode_easy,
    leetcode_medium,
    leetcode_hard,
    codeforces_solved,
    codechef_solved,
    gfg_solved,
    github_contributions,
    raw_github_commits,
    valid_github_commits,
    codeforces_rating,
    codechef_rating,
    hackerrank_badges,
    contests_attended,
    members!inner (
      id,
      full_name,
      roll_number,
      avatar_url,
      github_handle,
      is_active
    )
  `;

  // 1. Try today's snapshot
  const { data: todayData, error: todayError } = await supabase
    .from("activity_snapshots")
    .select(selectFields)
    .eq("snapshot_date", today)
    .eq("members.is_active", true)
    .order("total_score", { ascending: false });

  if (todayError) {
    console.error("[codexApi] getDailyLeaderboard error:", todayError.message);
    throw new Error(todayError.message);
  }

  if (todayData && todayData.length > 0) {
    return todayData as unknown as LeaderboardEntry[];
  }

  // 2. Fallback: If today's sync hasn't run yet, fetch the most recent completed snapshot date
  const { data: latestSnap, error: latestError } = await supabase
    .from("activity_snapshots")
    .select("snapshot_date")
    .order("snapshot_date", { ascending: false })
    .limit(1)
    .maybeSingle();

  if (latestError) {
    console.error("[codexApi] getDailyLeaderboard latest snapshot error:", latestError.message);
    throw new Error(latestError.message);
  }

  if (!latestSnap?.snapshot_date) {
    return [];
  }

  const { data: fallbackData, error: fallbackError } = await supabase
    .from("activity_snapshots")
    .select(selectFields)
    .eq("snapshot_date", latestSnap.snapshot_date)
    .eq("members.is_active", true)
    .order("total_score", { ascending: false });

  if (fallbackError) {
    console.error("[codexApi] getDailyLeaderboard fallback error:", fallbackError.message);
    throw new Error(fallbackError.message);
  }

  return (fallbackData ?? []) as unknown as LeaderboardEntry[];
}

// ── Club Activity Map ──────────────────────────────────────────────────────

/** Shape required by react-activity-calendar */
export interface ActivityDay {
  date: string;           // "YYYY-MM-DD"
  count: number;
  level: 0 | 1 | 2 | 3 | 4;
}

/**
 * Maps a raw count to a level 0-4 relative to the max count in the dataset.
 *  0 → no activity
 *  1-4 → quartile-based intensity
 */
function countToLevel(count: number, max: number): 0 | 1 | 2 | 3 | 4 {
  if (count === 0 || max === 0) return 0;
  const ratio = count / max;
  if (ratio <= 0.25) return 1;
  if (ratio <= 0.5) return 2;
  if (ratio <= 0.75) return 3;
  return 4;
}

/**
 * Fetches the pre-aggregated `club_daily_activity` view from Supabase
 * and returns data formatted for `react-activity-calendar`.
 *
 * View shape: { date: string, count: number }
 */
export async function getClubActivityMap(): Promise<ActivityDay[]> {
  const cutoff = new Date();
  cutoff.setUTCDate(cutoff.getUTCDate() - 365);
  const cutoffIso = cutoff.toISOString().slice(0, 10);

  const { data, error } = await supabase
    .from("club_daily_activity")
    .select("date, count")
    .gte("date", cutoffIso)
    .order("date", { ascending: true });

  if (error) {
    console.error("[codexApi] getClubActivityMap error:", error.message);
    throw new Error(error.message);
  }

  const rows = (data ?? []) as { date: string; count: number }[];
  const max = Math.max(0, ...rows.map((r) => r.count));

  return rows.map((r) => ({
    date: r.date,
    count: r.count,
    level: countToLevel(r.count, max),
  }));
}

// ── Club GitHub Heatmap ───────────────────────────────────────────────────

export async function getClubGithubHeatmap(): Promise<ActivityDay[]> {
  const cutoff = new Date();
  cutoff.setUTCDate(cutoff.getUTCDate() - 365);
  const cutoffIso = cutoff.toISOString().slice(0, 10);

  const { data, error } = await supabase
    .from("club_github_history")
    .select("date, commits")
    .gte("date", cutoffIso)
    .order("date", { ascending: true });

  if (error) {
    console.error("[codexApi] getClubGithubHeatmap error:", error.message);
    throw new Error(error.message);
  }

  const rows = (data ?? []) as { date: string; commits: number }[];

  // Custom level scaling based on collective club volume
  const getLevel = (commits: number) => {
    if (commits === 0) return 0;
    if (commits <= 10) return 1;
    if (commits <= 30) return 2;
    if (commits <= 60) return 3;
    return 4; // 61+ commits in a single day
  };

  return rows.map((r) => ({
    date: r.date,
    count: r.commits,
    level: getLevel(r.commits),
  }));
}

// ── Club Stats Summary ─────────────────────────────────────────────────────

export interface ClubStatsSummary {
  total_leetcode: number;
  total_codeforces: number;
  total_codechef: number;
  total_gfg: number;
  total_hackerrank_badges: number;
  total_club_solved: number;
  total_fundamentals: number;
  total_dsa: number;
  total_cp: number;
  total_club_contests: number;
}

export async function getClubStatsSummary(): Promise<ClubStatsSummary | null> {
  try {
    const { data, error } = await supabase
      .from("club_stats_summary")
      .select("*")
      .limit(1)
      .single();

    if (error) {
      console.error("[codexApi] getClubStatsSummary error:", error.message);
      return null;
    }

    if (!data) return null;

    return {
      total_leetcode: data.total_leetcode || 0,
      total_codeforces: data.total_codeforces || 0,
      total_codechef: data.total_codechef || 0,
      total_gfg: data.total_gfg || 0,
      total_hackerrank_badges: data.total_hackerrank_badges || 0,
      total_club_solved: data.total_club_solved || 0,
      total_fundamentals: data.total_fundamentals || 0,
      total_dsa: data.total_dsa || 0,
      total_cp: data.total_cp || 0,
      total_club_contests: data.total_club_contests || 0,
    };
  } catch (err) {
    console.error("[codexApi] getClubStatsSummary error:", err);
    return null;
  }
}

// ── Member Profile ─────────────────────────────────────────────────────────

export interface MemberSnapshot {
  snapshot_date: string;
  total_score: number;
  dsa_score: number;
  dev_score: number;
  active_days: number;
  current_streak: number;
  max_streak: number;
  leetcode_easy: number;
  leetcode_medium: number;
  leetcode_hard: number;
  leetcode_total: number;
  gfg_school: number;
  gfg_basic: number;
  gfg_easy: number;
  gfg_medium: number;
  gfg_hard: number;
  github_contributions: number;
  raw_github_commits: number;
  valid_github_commits: number;
  github_prs: number;
  github_issues: number;
  codeforces_rating: number;
  codeforces_max_rating: number;
  codeforces_solved: number;
  codechef_rating: number;
  codechef_max_rating: number;
  codechef_solved: number;
  tuf_solved?: number;
  tuf_easy?: number;
  tuf_medium?: number;
  tuf_hard?: number;
  leetcode_rating: number;
  leetcode_max_rating: number;
  gfg_solved: number;
  gfg_score: number;
  hackerrank_badges: number;
  contests_attended: number;
  leetcode_contests: number;
  codeforces_contests: number;
  codechef_contests: number;
  topic_stats: Record<string, Record<string, number>> | null;
  badges_detail: Array<{ platform: string; id: string; name: string; icon?: string }> | null;
}

export interface MemberProfile {
  id: string;
  full_name: string;
  roll_number: string | null;
  avatar_url: string | null;
  github_handle: string | null;
  leetcode_handle: string | null;
  codeforces_handle: string | null;
  codechef_handle: string | null;
  gfg_handle: string | null;
  hackerrank_handle: string | null;
  tuf_handle?: string | null;
  bio: string | null;
  linkedin_url: string | null;
  github_url: string | null;
  portfolio_url: string | null;
  snapshot: MemberSnapshot | null;
}

function isMissingColumnError(err: { code?: string; message?: string } | null): boolean {
  if (!err) return false;
  return err.code === "42703" || /column .* does not exist/i.test(err.message ?? "");
}

/**
 * Fetches a member profile by github_handle (tried first), roll_number, or UUID id,
 * along with their most recent activity_snapshot row.
 */
export async function getMemberProfile(handle: string): Promise<MemberProfile | null> {
  const isUuid = /^[0-9a-f]{8}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{4}-[0-9a-f]{12}$/i.test(handle);
  const searchFields: ("github_handle" | "roll_number" | "id")[] = isUuid
    ? ["id", "github_handle", "roll_number"]
    : ["github_handle", "roll_number"];

  const baseMemberFields =
    "id, full_name, roll_number, avatar_url, github_handle, leetcode_handle, codeforces_handle, codechef_handle, gfg_handle, hackerrank_handle, bio, linkedin_url, github_url, portfolio_url";
  const tufMemberFields = `${baseMemberFields}, tuf_handle`;

  const baseSnapshotFields = `snapshot_date, total_score, dsa_score, dev_score, active_days, current_streak, max_streak,
         leetcode_easy, leetcode_medium, leetcode_hard, leetcode_total,
         leetcode_rating, leetcode_max_rating,
         gfg_school, gfg_basic, gfg_easy, gfg_medium, gfg_hard, gfg_solved, gfg_score,
         github_contributions, raw_github_commits, valid_github_commits, github_prs, github_issues, codeforces_rating, codeforces_max_rating, codeforces_solved,
         codechef_rating, codechef_max_rating, codechef_solved,
         hackerrank_badges, contests_attended, leetcode_contests, codeforces_contests, codechef_contests, topic_stats, badges_detail`;
  const tufSnapshotFields = `${baseSnapshotFields}, tuf_solved, tuf_easy, tuf_medium, tuf_hard`;

  type MemberRow = Omit<MemberProfile, "snapshot">;

  for (const field of searchFields) {
    const firstMemberRes = await supabase
      .from("members")
      .select(tufMemberFields)
      .eq(field, handle)
      .limit(1);

    let memberRows = firstMemberRes.data as unknown as MemberRow[] | null;
    let error = firstMemberRes.error;

    if (isMissingColumnError(error)) {
      const fallbackRes = await supabase
        .from("members")
        .select(baseMemberFields)
        .eq(field, handle)
        .limit(1);
      memberRows = fallbackRes.data as unknown as MemberRow[] | null;
      error = fallbackRes.error;
    }

    if (error) {
      console.error("[codexApi] getMemberProfile error:", error.message);
      throw new Error(error.message);
    }

    if (!memberRows || memberRows.length === 0) continue;

    const member = memberRows[0];

    const firstSnapRes = await supabase
      .from("activity_snapshots")
      .select(tufSnapshotFields)
      .eq("member_id", member.id)
      .order("snapshot_date", { ascending: false })
      .limit(1);

    let snapshotRows = firstSnapRes.data as unknown as MemberSnapshot[] | null;
    let snapshotsError = firstSnapRes.error;

    if (isMissingColumnError(snapshotsError)) {
      const fallbackSnapRes = await supabase
        .from("activity_snapshots")
        .select(baseSnapshotFields)
        .eq("member_id", member.id)
        .order("snapshot_date", { ascending: false })
        .limit(1);
      snapshotRows = fallbackSnapRes.data as unknown as MemberSnapshot[] | null;
      snapshotsError = fallbackSnapRes.error;
    }

    if (snapshotsError) {
      console.error("[codexApi] getMemberProfile snapshot error:", snapshotsError.message);
      throw new Error(snapshotsError.message);
    }

    return {
      ...member,
      snapshot: snapshotRows && snapshotRows.length > 0 ? snapshotRows[0] : null,
    };
  }

  return null;
}

// ── Monthly Leaderboard ────────────────────────────────────────────────────

export interface MonthlyLeaderboardEntry {
  member_id: string;
  full_name: string;
  handle: string;
  avatar_url: string | null;
  monthly_total_score: number;
  monthly_dsa_score: number;
  monthly_dev_score: number;
  monthly_problems_solved: number;
  monthly_commits: number;
  monthly_prs: number;
  monthly_leetcode: number;
  monthly_codeforces: number;
  monthly_codechef: number;
  monthly_gfg: number;
  current_streak: number;
}

interface MonthlySnapshotRow {
  member_id: string;
  snapshot_date: string;
  total_score: number;
  dsa_score: number;
  dev_score: number;
  leetcode_total: number;
  codeforces_solved: number;
  codechef_solved: number;
  gfg_solved: number;
  github_contributions: number;
  raw_github_commits: number;
  valid_github_commits: number;
  github_prs: number;
  current_streak: number;
}

const getCommits = (s: MonthlySnapshotRow) => s.valid_github_commits || s.github_contributions || 0;

const processPlatform = (pVal: number | undefined | null, cVal: number | undefined | null) => {
  const p = pVal || 0;
  const c = cVal || 0;
  const delta = Math.max(0, c - p);
  
  // Backfill protection: If jumping from 0 to a large number in one day (e.g. adding an existing handle),
  // cap initial daily surge to 10 rather than completely zeroing genuine first-day progress.
  if (p === 0 && delta > 10) return 10;
  
  // Hard cap for daily spam or extreme glitches
  if (delta > 30) return 30;
  
  return delta;
};

export async function getMonthlyLeaderboard(targetYear?: number, targetMonth?: number): Promise<MonthlyLeaderboardEntry[]> {
  try {
    const now = new Date();
    // Get the last day of the previous month in UTC to use as the true baseline
    const year = targetYear !== undefined ? targetYear : now.getUTCFullYear();
    const month = targetMonth !== undefined ? targetMonth : now.getUTCMonth(); // 0-indexed
    const lastDayPrevMonth = new Date(Date.UTC(year, month, 0));
    const lastDayStr = lastDayPrevMonth.toISOString().split("T")[0];
    const lastDayTargetMonth = new Date(Date.UTC(year, month + 1, 0));
    const lastDayTargetStr = lastDayTargetMonth.toISOString().split("T")[0];

    // Step B: Query active members
    const { data: members, error: membersError } = await supabase
      .from("members")
      .select("id, full_name, github_handle, avatar_url")
      .eq("is_active", true);

    if (membersError) {
      console.error("[codexApi] getMonthlyLeaderboard members error:", membersError.message);
      throw new Error(membersError.message);
    }

    if (!members || members.length === 0) return [];

    const memberIds = members.map(m => m.id);

    // Step C: Query activity_snapshots with pagination to avoid 1,000-row PostgREST ceiling
    const PAGE_SIZE = 1000;
    let snapshots: MonthlySnapshotRow[] = [];
    let from = 0;
    let hasMore = true;

    while (hasMore) {
      const { data: pageData, error: snapshotsError } = await supabase
        .from("activity_snapshots")
        .select(`
          member_id,
          snapshot_date,
          total_score,
          dsa_score,
          dev_score,
          leetcode_total,
          codeforces_solved,
          codechef_solved,
          gfg_solved,
          github_contributions,
          raw_github_commits,
          valid_github_commits,
          github_prs,
          current_streak
        `)
        .gte("snapshot_date", lastDayStr)
        .lte("snapshot_date", lastDayTargetStr)
        .in("member_id", memberIds)
        .order("snapshot_date", { ascending: true })
        .order("member_id", { ascending: true })
        .range(from, from + PAGE_SIZE - 1);

      if (snapshotsError) {
        console.error("[codexApi] getMonthlyLeaderboard snapshots error:", snapshotsError.message);
        throw new Error(snapshotsError.message);
      }

      if (pageData && pageData.length > 0) {
        snapshots = snapshots.concat(pageData as unknown as MonthlySnapshotRow[]);
        if (pageData.length < PAGE_SIZE) {
          hasMore = false;
        } else {
          from += PAGE_SIZE;
        }
      } else {
        hasMore = false;
      }
    }

    // Step D: Group by member_id
    const snapshotsByMember = new Map<string, MonthlySnapshotRow[]>();
    for (const snap of (snapshots || [])) {
      if (!snapshotsByMember.has(snap.member_id)) {
        snapshotsByMember.set(snap.member_id, []);
      }
      snapshotsByMember.get(snap.member_id)!.push(snap);
    }

    const results: MonthlyLeaderboardEntry[] = [];

    for (const member of members) {
      const memberSnaps = snapshotsByMember.get(member.id) || [];

      if (memberSnaps.length === 0) {
        results.push({
          member_id: member.id,
          full_name: member.full_name,
          handle: member.github_handle || member.id,
          avatar_url: member.avatar_url,
          monthly_total_score: 0,
          monthly_dsa_score: 0,
          monthly_dev_score: 0,
          monthly_problems_solved: 0,
          monthly_commits: 0,
          monthly_prs: 0,
          monthly_leetcode: 0,
          monthly_codeforces: 0,
          monthly_codechef: 0,
          monthly_gfg: 0,
          current_streak: 0,
        });
        continue;
      }

      const baseline = memberSnaps[0];
      const latest = memberSnaps[memberSnaps.length - 1];

      // If only 1 snapshot exists in this month (e.g. baseline is latest), delta is 0
      const isSingleSnap = memberSnaps.length <= 1;

      let monthly_problems_solved = 0;
      let monthly_leetcode = 0;
      let monthly_codeforces = 0;
      let monthly_codechef = 0;
      let monthly_gfg = 0;
      let monthly_prs = 0;
      if (!isSingleSnap) {
        let maxPrSeen = baseline.github_prs || 0;
        for (let i = 1; i < memberSnaps.length; i++) {
          const prev = memberSnaps[i - 1];
          const curr = memberSnaps[i];

          const lcDelta = processPlatform(prev.leetcode_total, curr.leetcode_total);
          const cfDelta = processPlatform(prev.codeforces_solved, curr.codeforces_solved);
          const ccDelta = processPlatform(prev.codechef_solved, curr.codechef_solved);
          const gfgDelta = processPlatform(prev.gfg_solved, curr.gfg_solved);
          const currPrs = curr.github_prs || 0;
          if (currPrs > maxPrSeen) {
            monthly_prs += processPlatform(maxPrSeen, currPrs);
            maxPrSeen = currPrs;
          }

          monthly_leetcode += lcDelta;
          monthly_codeforces += cfDelta;
          monthly_codechef += ccDelta;
          monthly_gfg += gfgDelta;
          monthly_problems_solved += (lcDelta + cfDelta + ccDelta + gfgDelta);
        }
      }

      const monthly_commits = isSingleSnap ? 0 : Math.max(0, getCommits(latest) - getCommits(baseline));

      results.push({
        member_id: member.id,
        full_name: member.full_name,
        handle: member.github_handle || member.id,
        avatar_url: member.avatar_url,
        monthly_total_score: isSingleSnap ? 0 : Math.max(0, (latest.total_score || 0) - (baseline.total_score || 0)),
        monthly_dsa_score: monthly_problems_solved,
        monthly_dev_score: monthly_commits + monthly_prs,
        monthly_problems_solved,
        monthly_commits,
        monthly_prs,
        monthly_leetcode,
        monthly_codeforces,
        monthly_codechef,
        monthly_gfg,
        current_streak: latest.current_streak || 0,
      });
    }

    // Sort descending by monthly_total_score, with tie-breaking on monthly_dsa_score then current_streak
    return results.sort((a, b) => {
      if (b.monthly_total_score !== a.monthly_total_score) {
        return b.monthly_total_score - a.monthly_total_score;
      }
      if (b.monthly_dsa_score !== a.monthly_dsa_score) {
        return b.monthly_dsa_score - a.monthly_dsa_score;
      }
      return (b.current_streak || 0) - (a.current_streak || 0);
    });
  } catch (err) {
    console.error("[codexApi] getMonthlyLeaderboard unexpected error:", err);
    throw err;
  }
}

