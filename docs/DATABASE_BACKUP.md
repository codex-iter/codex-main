# Daily Encrypted Database Backup & Restore Guide

The workflow [`.github/workflows/backup.yml`](../.github/workflows/backup.yml) runs daily at **00:30 UTC (06:00 AM IST)** (and manually via **workflow_dispatch**). It dumps the full `public` schema (tables, rows, views, indexes, constraints, and RLS policies), compresses it with `gzip -9`, encrypts it using your **`age` public key**, and stores the encrypted file as a GitHub Actions artifact for **30 days**.

> Your **private key** stays strictly on your local machine (or password manager) and is **never** stored in GitHub. You can decrypt backups from **any** machine as long as you have that private key.

---

## Part 1: One-Time Setup (What You Need to Do)

### Step 1: Generate Your `age` Keypair Locally
On macOS (or Linux / Windows via `winget install FiloSottile.age` — use **`age >= 1.3.0`** if your key starts with `age1pq1...`):

```bash
brew install age
age-keygen -o ~/.codex-backup-key.txt
chmod 600 ~/.codex-backup-key.txt
```

This prints your **Public key** (`age1...`) in the terminal and saves your **Private key** (`AGE-SECRET-KEY-1...`) inside `~/.codex-backup-key.txt`.

> **CRITICAL:** Back up the contents of `~/.codex-backup-key.txt` (the `AGE-SECRET-KEY-1...` string) in your password manager (1Password, Bitwarden, iCloud Secure Notes, etc.). If you lose it, the encrypted backups cannot be decrypted by anyone.

### Step 2: Copy Your Supabase Session Pooler Connection String
GitHub Actions runners use IPv4, while Supabase's direct DB hostname (`db.<ref>.supabase.co`) requires IPv6 unless you use the **Session Pooler** URI:

1. Open **Supabase Dashboard** → **Connect** (top bar) → **Connection String** (URI).
2. Select **Method: Session pooler** (port **`5432`** — **do not** pick Transaction pooler port `6543`).
3. Replace `[YOUR-PASSWORD]` with your database password.
   - Example format:
     ```text
     postgresql://postgres.<project-ref>:<db-password>@aws-0-<region>.pooler.supabase.com:5432/postgres
     ```
   - *(If your database password contains special URL characters like `@`, `#`, `%`, `?`, or `/`, URL-encode them.)*

### Step 3: Add Two Secrets to GitHub
Go to your GitHub repo → **Settings** → **Secrets and variables** → **Actions** → **New repository secret** and add:

1. **`BACKUP_AGE_PUBLIC_KEY`**
   - Value: your **public** key starting with `age1...` *(never paste `AGE-SECRET-KEY-...` here)*.
2. **`SUPABASE_DB_URL`**
   - Value: your Supabase **Session Pooler** Postgres URI from Step 2.

### Step 4: Test Immediately
1. Go to GitHub → **Actions** → **Daily Encrypted Database Backup** → **Run workflow**.
2. Once green, download the `codex-db-backup-YYYY-MM-DD` artifact ZIP and unzip it locally to get `codex_db_YYYY-MM-DD_HHMMSS_UTC.sql.gz.age`.

---

## Part 2: How to Decrypt & Restore

### 1. Decrypt (Inspect SQL Locally First)
```bash
age -d -i ~/.codex-backup-key.txt codex_db_2026-12-20_003000_UTC.sql.gz.age | gunzip > restore.sql
```
Open/verify `restore.sql` (e.g. `head -n 40 restore.sql` and `tail -n 40 restore.sql`) before restoring into production.

### 2. Restore into Supabase (or Any Postgres Database)
Using your **Session Pooler** `SUPABASE_DB_URL` (the same `5432` pooler string or a new project's pooler string):

```bash
age -d -i ~/.codex-backup-key.txt codex_db_2026-12-20_003000_UTC.sql.gz.age \
  | gunzip \
  | psql "$SUPABASE_DB_URL" -v ON_ERROR_STOP=1
```

Because the dump uses `--schema=public --no-owner --no-privileges --clean --if-exists`:
- It cleanly drops and recreates `public` tables, views (`club_daily_activity`, `club_stats_summary`), constraints, indexes, RLS policies, and rows without touching Supabase internal schemas (`auth`, `storage`, `realtime`).
- Works for restoring onto either the **same database** or a **brand-new Supabase project**.
