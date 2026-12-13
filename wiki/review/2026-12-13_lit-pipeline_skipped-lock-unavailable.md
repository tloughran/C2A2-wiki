# Lit pipeline (15a/15b/15c) — run skipped, lock not acquired

- **Date:** 2026-12-13
- **Run ID:** sched-2026-12-13-353fddf0 (Cowork scheduled task `c2a2-lit-search-pipeline`)
- **Outcome:** STOPPED at Step 0. Nothing committed.

## What happened

Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` on the Mac.

- The Desktop Commander shell call (`start_process`) was **auto-declined**: it needs approval, and nobody was there to give it during the scheduled run.
- The sandbox shell can't stand in for it. The `scripts/` folder is outside the folders mounted for this session (only `wiki/` and `wiki/review/` are mounted), and a lock taken from the sandbox wouldn't protect against the cloud copy anyway.

The task says that when the lock can't be created, the run must not go ahead unlocked. I treated this like **exit 1**.

## Writes this run made

- None to the queue, result files, returns, the premises/monitor/revision registers, or the lock directory.
- The only file written is this note.
- There was no lock to release (Step 7 doesn't apply).

## To fix for future runs

- Pre-approve Desktop Commander `start_process` for this scheduled task, or
- mount the project root (`RC Karpathy Wiki Project/`) so `scripts/` is reachable.

Any items still `[QUEUED]` in `architecture/for_lit_search.md` were not processed and will carry over to the next run.
