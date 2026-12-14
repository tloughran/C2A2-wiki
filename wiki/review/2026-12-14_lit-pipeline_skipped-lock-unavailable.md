# Lit pipeline (15a/15b/15c) — run skipped, lock not acquired — 2026-12-14

- **Run ID:** sched-2026-12-14-353fddf0 (local Cowork scheduled task `c2a2-lit-search-pipeline`)
- **Outcome:** STOPPED at Step 0. I treated this as **exit 1**. Nothing was committed.

## What happened
- Step 0 needs `scripts/lit_pipeline_lock.sh acquire` to run in a shell on the Mac.
- The Desktop Commander `start_process` call was **auto-declined**, because nobody was there to approve it during the scheduled run. The reply came back about 2 hours later.
- The sandbox shell can't stand in for it. `scripts/` isn't mounted (only `wiki/` and `wiki/review/` are). A lock taken in the sandbox also wouldn't protect against the cloud copy.

## State I saw (read-only)
- `review/lit_pipeline.lock.d` is absent, so no other run holds the lock.
- The last audit-trail entry is RELEASED 2026-12-01T05:44:18Z by cloud-lit-2026-12-01.

## Writes this run made
- Only this note. I did not read or touch the queue, result files, returns or registers. I made no queue tags and no backups, and did not append to the lock audit trail.
- There is no lock to release, so Step 7 doesn't apply.

## Pattern
- This is the **8th consecutive skip** (12-07 through 12-14).
- The queue has not been processed since 12-01.
- Any `[QUEUED]` items carry over.

## Fix options (pick one)
1. Pre-approve Desktop Commander `start_process` for this scheduled task.
2. Mount the project root, or `scripts/`, into the Cowork session.
3. Remove one of the two registrations (local or cloud), as Step 0 anticipates.
