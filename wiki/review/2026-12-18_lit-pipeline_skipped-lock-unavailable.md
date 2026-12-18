# Lit pipeline (15a/15b/15c): run skipped because the lock could not be acquired

- **Date:** 2026-12-18
- **Run ID:** cowork-353fddf0-2026-12-18 (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all; do not run unlocked").

## What happened

1. Step 0 requires `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. Desktop Commander `start_process` was **auto-declined** (unattended run, no approver).
3. The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/`; only `wiki/` and `wiki/review/` are mounted.
4. I did not create or inspect `review/lit_pipeline.lock.d`. I read only the tail of the `review/lit_pipeline.lock` audit trail and left it unchanged.

## What was NOT done

- Agent definitions, the queue check, the 15a/15b searches and the 15c dispositions did not run.
- Nothing was written to `for_lit_search.md`, `lit_search_results/`, `lit_search_returns.md`, `validated_premises.md`, `monitor_queue.md` or `revision_flags.md`.
- No lock was acquired, so Step 7 (release) did not apply.
- Queue state is **unknown** for this run.

## Pattern

This is the **8th consecutive** local skip (12-11 through 12-18). The literature lane has had no successful run for **17 days** (since 12-01).

## To fix (Tom's call)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Mount `RC Karpathy Wiki Project/scripts/` (or the project root) into the task, **or**
- Retire this local registration and find out why the cloud routine stopped after 12-01.
