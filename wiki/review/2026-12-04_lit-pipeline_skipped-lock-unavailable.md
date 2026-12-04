# Lit pipeline (15a/15b/15c) — 2026-12-04 run skipped: lock not acquired

**Run:** cowork-1582da46-20261204 (local Cowork scheduled task `c2a2-lit-search-pipeline`), ~05:33Z
**Outcome:** STOPPED at Step 0. Nothing written: no result files, no register appends, no queue tags, no backups. Queue not read.

## Why
- Step 0 requires `scripts/lit_pipeline_lock.sh acquire` run in a shell on the Mac.
- The only Mac shell available (Desktop Commander `start_process`) was **auto-declined** — scheduled run, nobody present to approve the tool.
- The Linux sandbox can't reach `RC Karpathy Wiki Project/scripts/` (only `wiki/` and `wiki/review/` are mounted), so the script couldn't run there either.
- That puts this run in the spec's exit-1 case ("lock could not be created at all"), and the spec says not to run unlocked.
- At check time, `review/lit_pipeline.lock.d` did **not** exist, so no other copy appeared to be holding the lock. This was a tooling failure, not contention.

## Conflict to resolve (Rule 7)
The last three cloud runs (2026-11-21, -11-22, -12-01) recorded `LOCKED ... (manual append; script unavailable)` in `review/lit_pipeline.lock` and went ahead anyway. The current task spec forbids both hand-editing that file and running unlocked. I followed the spec. Pick one:
1. Make the script reachable from both registrations (for example, a copy under `wiki/` that the sandbox can mount), or
2. Pre-approve Desktop Commander `start_process` for this scheduled task, or
3. Remove one of the two registrations (the root cause from 2026-10-01 and -10-15), then relax Step 0.

## To recover
Re-run manually, or wait for the next firing once one of the fixes above is in place. Any items queued since 2026-12-01 are still waiting.
