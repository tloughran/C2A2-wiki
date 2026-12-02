# Lit pipeline run skipped: lock could not be acquired (2026-12-02)

**Run:** scheduled task `c2a2-lit-search-pipeline`, Cowork session 1582da46, run-id `cowork-1582da46-2026-12-02`
**Outcome:** Treated as Step 0 **exit 1** (lock could not be created). Nothing was read from or written to the pipeline: no 15a/15b/15c result files, no register appends, no queue tags, no backups. Queue not inspected.

## Why

- `scripts/lit_pipeline_lock.sh` is outside this session's connected folders (only `wiki/` and `wiki/review/` are mounted), so the sandbox shell can't reach it.
- The only Mac shell available (Desktop Commander `start_process`) was **auto-declined**: no one was present to approve the tool call during the scheduled run.
- The task says only the script may create or remove `review/lit_pipeline.lock.d`. Running unlocked, or making the lock directory by hand, would break that rule. So the run stopped.

## Lock state

Not touched. Nothing was acquired, so there is nothing to release (Step 7 not applicable).

## To fix for future runs (pick one)

1. Pre-approve Desktop Commander `start_process` for this scheduled task, so the lock script can run on the Mac; or
2. Add `RC Karpathy Wiki Project/scripts/` (or the project root) as a connected folder for this task, so the sandbox shell can run the script directly.
