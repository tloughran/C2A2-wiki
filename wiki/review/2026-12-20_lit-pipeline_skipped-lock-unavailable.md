# Lit pipeline (15a/15b/15c): run skipped because the lock could not be acquired

- **Date:** 2026-12-20 (fired ~02:33 EST)
- **Run ID:** cowork-353fddf0-2026-12-20 (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all; do not run unlocked").

## What happened

1. Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. Desktop Commander `start_process` was **auto-declined** because this was an unattended run with no one to approve it.
3. The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/`. Only `wiki/` and `wiki/review/` are mounted.
4. I did not create, inspect or modify `review/lit_pipeline.lock.d` or `review/lit_pipeline.lock`. I only ran a read-only `ls`, which showed that `lit_pipeline.lock.d` does not exist.

## What was NOT done

- The agent definitions were not read. The queue check, the 15a/15b searches and the 15c dispositions did not run.
- Nothing was written to the queue, results, returns, validated_premises, monitor_queue or revision_flags files.
- No lock was acquired, so Step 7 (release) did not apply.
- Queue state is **unknown** for this run.

## Pattern

This is the **10th consecutive** local skip (12-11 through 12-20). The literature lane has had no successful run for **19 days** (since 12-01).

## To fix (Tom's call)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Mount `RC Karpathy Wiki Project/scripts/` (or the project root) into the task, **or**
- Retire this local registration and find out why the cloud routine has not run since 12-01.
