# Lit pipeline (15a/15b/15c): run skipped, lock not acquired

- **Date:** 2026-12-01
- **Run ID:** cowork-1582da46-2026-12-01 (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. Nothing was written: no result files, no register appends, no queue tags, no backups. The queue was not read.

## What happened

Step 0 needs a shell on the Mac to run:

    bash ".../RC Karpathy Wiki Project/scripts/lit_pipeline_lock.sh" acquire --run-id "cowork-1582da46-2026-12-01"

- The Cowork Linux sandbox can't reach `scripts/`. Only `wiki/` and `wiki/review/` are mounted.
- The Desktop Commander `start_process` call (the Mac shell) was **declined automatically** because no one was there to approve it during the scheduled run.

So the script never ran and there's no exit code. Per the task, "lock could not be created → do not run unlocked → write note and STOP". This run followed that. I didn't inspect `review/lit_pipeline.lock` or `lit_pipeline.lock.d` to decide anything.

## To fix for future runs

1. Pre-approve Desktop Commander `start_process` for this scheduled task, limited to the lock script if possible. Or:
2. Mount the project root (or `scripts/`) into the Cowork session so the sandbox can run the script.
   - Caveat: `mkdir` locks over a mount may not behave atomically against the cloud copy.
3. Still open from the task file: remove one of the two registrations (local vs cloud routine).

Lock release (Step 7) wasn't needed because this run never held the lock.
