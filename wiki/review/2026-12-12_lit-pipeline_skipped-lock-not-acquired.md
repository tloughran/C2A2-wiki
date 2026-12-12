# Lit pipeline (15a/15b/15c) — skipped, lock not acquired — 2026-12-12

**Run:** scheduled task `c2a2-lit-search-pipeline`, local Cowork run `cowork-353fddf0-2026-12-12`
**Outcome:** STOPPED at Step 0. Treated as exit 1 (lock could not be created). Nothing written except this note.

## What happened
- Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
- The only Mac shell available (Desktop Commander `start_process`) was **auto-declined**: the run was unattended and nobody could approve the tool call.
- The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/` (only `wiki/` and `wiki/review/` are mounted), so the script could not be run there either.
- Per Step 0 ("Do not run unlocked"; only the script may create/remove the lock), I did not create `review/lit_pipeline.lock.d` by hand and did not append to `review/lit_pipeline.lock`.

## State observed (read-only)
- `review/lit_pipeline.lock.d` does not exist — no other run holds the lock.
- Last audit-trail entry: RELEASED 2026-12-01T05:44:18Z by cloud-lit-2026-12-01.
- No queue read, no searches, no result files, no register appends, no queue tags, no backups.

## Pattern — needs your attention
This is the **6th consecutive skip** (12-07 through 12-12). The queue has not been processed since 12-01.
Also note: the 11-22 and 12-01 cloud runs logged "manual append; script unavailable", so they ran without the script-managed lock, which the current Step 0 forbids.

## Fix options (pick one)
1. Pre-approve Desktop Commander `start_process` for this scheduled task, so the local run can call the lock script.
2. Mount the `scripts/` folder (or the whole project folder) into the Cowork session so the sandbox can run the script. The script would need to work on the mounted path.
3. Remove one of the two registrations (local vs cloud), as Step 0 anticipates. Then decide whether the lock step is still needed.
