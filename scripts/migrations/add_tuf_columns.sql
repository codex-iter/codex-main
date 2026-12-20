-- Add takeUforward (TUF) handle and standalone problem tracking columns.
-- Note: TUF metrics are fetched and displayed strictly on individual member profiles
-- and are excluded from scoring, streaks, Leaderboard, and Arena rankings.

ALTER TABLE members
  ADD COLUMN IF NOT EXISTS tuf_handle VARCHAR;

ALTER TABLE activity_snapshots
  ADD COLUMN IF NOT EXISTS tuf_solved INT DEFAULT 0,
  ADD COLUMN IF NOT EXISTS tuf_easy INT DEFAULT 0,
  ADD COLUMN IF NOT EXISTS tuf_medium INT DEFAULT 0,
  ADD COLUMN IF NOT EXISTS tuf_hard INT DEFAULT 0;
