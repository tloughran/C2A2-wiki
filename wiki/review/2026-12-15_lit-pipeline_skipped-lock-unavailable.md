# Lit pipeline (15a/15b/15c) — run skipped: lock could not be acquired

- **Date:** 2026-12-15
- **Run ID:** sched-2026-12-15-cowork-25be0b27 (Cowork scheduled task `c2a2-lit-search-pipeline`, local registration)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all — do not run unlocked").

## What happened

1. Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. The only Mac-side shell available to this run is Desktop Commander `start_process`. That call was **auto-declined** because the run is unattended and no one was present to approve the tool.
3. The sandbox shell cannot reach `RC Karpathy Wiki Project/scripts/` — only `wiki/` and `wiki/review/` are mounted — so the script could not be run there either.
4. Per the task, I did not hand-create or inspect `review/lit_pipeline.lock.d` or `review/lit_pipeline.lock`.

## What was NOT done

- No agent definitions read, no queue check, no 15a/15b searches, no 15c dispositions.
- No writes to `for_lit_search.md`, `lit_search_results/`, `lit_search_returns.md`, `validated_premises.md`, `monitor_queue.md`, or `revision_flags.md`.
- No lock acquired, so no release was needed (Step 7 not applicable).

Whether the queue had [QUEUED] items is **unknown** — this run did not look.

## To fix for future runs (Tom's call)

- Pre-approve Desktop Commander `start_process` for this scheduled task, **or**
- Mount the `RC Karpathy Wiki Project/scripts/` folder (or the project root) into the task so the lock script can run from the sandbox shell, **or**
- Rely on the cloud routine registration for this pipeline and remove this local one (which also settles the double-fire problem the lock exists for).
