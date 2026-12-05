# Lit pipeline (15a/15b/15c): 2026-12-05 run skipped, lock not acquired

**Run:** cowork-1582da46-2026-12-05 (local Cowork scheduled task `c2a2-lit-search-pipeline`)
**Outcome:** STOPPED at Step 0. Nothing was written: no result files, no register appends, no queue tags, no backups. The queue was not read.

## Why
- Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
- The only Mac shell available, Desktop Commander `start_process`, was **auto-declined** because this is a scheduled run and nobody was present to approve it.
- The Linux sandbox can't reach `RC Karpathy Wiki Project/scripts/`. Only `wiki/` and `wiki/review/` are mounted.
- That puts this run in the spec's exit-1 case ("lock could not be created at all"), and the spec says not to run unlocked.
- When I checked, `review/lit_pipeline.lock.d` did **not** exist. No other copy appeared to hold the lock, so this was a tooling failure, not contention.

## Still unresolved (carried from 2026-12-04)
- This is the same failure as 12-04 and most local runs since 10-31.
- The cloud registration last ran on 12-01, by hand-appending `LOCKED ... (manual append; script unavailable)` to `lit_pipeline.lock`. The current spec forbids that.
- Any of these fixes would work:
  1. Pre-approve Desktop Commander `start_process` for this task.
  2. Put the lock script somewhere both registrations can reach.
  3. Remove one registration and relax Step 0.

## To recover
Re-run manually, or wait for the next firing after one fix is in place. Any items queued since 2026-12-01 are still waiting.
