# Lit pipeline run skipped: lock not acquired (2026-12-11)

**Run:** scheduled task `c2a2-lit-search-pipeline`, local Cowork session, run-id `local-cowork-2026-12-11-e346c41b`
**Outcome:** STOPPED at Step 0. Nothing committed.

## What happened
- Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
- The only Mac shell available in this session was Desktop Commander `start_process`. That call was **auto-declined**, because no one was there to approve it during the scheduled run.
- The sandbox shell can't reach `RC Karpathy Wiki Project/scripts/`, because only `wiki/` and `wiki/review/` are mounted. So the script couldn't run there either.
- The lock was never tried, so there is no exit code. I treated this as the **exit 1** case ("lock could not be created"): do not run unlocked, write a note, stop.

## What was NOT done
- No agent definitions, queue, or results were read or written.
- No 15a/15b result files, no queue tags, no register appends, no backups.
- No `release` was called, because no lock was acquired. `review/lit_pipeline.lock.d` was not touched.

## To fix for future runs (your choice)
1. Pre-approve Desktop Commander `start_process` for this scheduled task, or
2. Mount the `scripts/` folder in the task's session and allow the lock script to run from the sandbox. This only works if the script uses paths the sandbox can reach.

The queue state is unchanged. Any [QUEUED] items will be picked up by the next run that gets the lock (for example, the cloud routine).
