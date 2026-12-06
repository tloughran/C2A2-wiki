# Lit pipeline (15a/15b/15c) — run skipped: lock not acquired

- **Date:** 2026-12-06
- **Run ID:** cowork-353fddf0-2026-12-06 (scheduled task `c2a2-lit-search-pipeline`, Cowork local session)
- **Outcome:** STOPPED at Step 0. Nothing written: no result files, no register appends, no queue tags, no backups.

## Why

Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac. This run could not do that:

1. **Desktop Commander `start_process`** (the only Mac-side shell available) was auto-declined — nobody was present to approve the tool call during the scheduled run.
2. **The sandbox shell** can't reach the script: only `wiki/` and `wiki/review/` are mounted; `RC Karpathy Wiki Project/scripts/` is not.

That is the "exit 1" case (lock could not be created), so the run did not proceed unlocked. It did not read or touch `review/lit_pipeline.lock` or `review/lit_pipeline.lock.d`. Nothing was acquired, so there is nothing to release (Step 7 not applicable).

## To fix for future runs (pick one)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Add `RC Karpathy Wiki Project/scripts/` (or the project root) as a connected folder so the sandbox can run the script. Note: a sandbox `mkdir` on a mounted folder should still be atomic on the host, but check that before relying on it.

The duplicate-registration issue from 2026-10-01 and 2026-10-15 (local plus cloud routine) is still the underlying problem. If the cloud routine ran today with working shell access, it may have handled the queue.
