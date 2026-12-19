# Lit pipeline (15a/15b/15c): run skipped because the lock could not be acquired

- **Date:** 2026-12-19
- **Run ID:** local-2026-12-19-lit-pipeline (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all; do not run unlocked").

## What happened

1. Step 0 requires `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. Desktop Commander `start_process` was **auto-declined** (unattended run, no approver).
3. The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/`. Only `wiki/` and `wiki/review/` are mounted.
4. I did not create, inspect or modify `review/lit_pipeline.lock.d` or `review/lit_pipeline.lock`.

## What was NOT done

- Agent definitions, the queue check, the 15a/15b searches and the 15c dispositions did not run.
- Nothing was written to the queue, results, returns, validated_premises, monitor_queue or revision_flags files.
- No lock was acquired, so Step 7 (release) did not apply.
- Queue state is **unknown** for this run.

## Pattern

This is the **9th consecutive** local skip (12-11 through 12-19). The literature lane has had no successful run for **18 days** (since 12-01).

## To fix (Tom's call)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Mount `RC Karpathy Wiki Project/scripts/` (or the project root) into the task, **or**
- Retire this local registration and find out why the cloud routine stopped after 12-01.
