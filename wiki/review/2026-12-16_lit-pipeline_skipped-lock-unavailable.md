# Lit pipeline (15a/15b/15c): run skipped because the lock could not be acquired

- **Date:** 2026-12-16
- **Run ID:** sched-2026-12-16-cowork-96603cea (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. I treated this as the exit-1 branch ("lock could not be created at all; do not run unlocked").

## What happened

1. Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. The only Mac shell available to this run is Desktop Commander `start_process`. The system **declined the call automatically** because the run was unattended and nobody was there to approve it.
3. The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/`, because only `wiki/` and `wiki/review/` are mounted.
4. I did not create or inspect `review/lit_pipeline.lock.d`. I read only the tail of the audit trail `review/lit_pipeline.lock` and did not change it.

## What was NOT done

- None of these steps ran: reading the agent definitions, checking the queue, the 15a/15b searches, or the 15c dispositions.
- Nothing was written to `for_lit_search.md`, `lit_search_results/`, `lit_search_returns.md`, `validated_premises.md`, `monitor_queue.md` or `revision_flags.md`.
- No lock was acquired, so Step 7 (release) did not apply.

This run did not check the queue, so it is **unknown** whether it held [QUEUED] items.

## Pattern

This is the **6th consecutive** local skip (12-11 through 12-16). The audit trail shows the last cloud-routine run on 2026-12-01. From 12-02 on, the literature lane has had no successful run from either registration.

## To fix (Tom's call)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Mount `RC Karpathy Wiki Project/scripts/` (or the project root) into the task so the sandbox shell can run the lock script, **or**
- Retire this local registration and confirm that the cloud routine is still firing.
