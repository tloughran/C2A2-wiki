# Lit pipeline run skipped — lock could not be acquired (2026-11-29)

**Run:** scheduled task `c2a2-lit-search-pipeline`, Cowork session 079adc56, 2026-11-29
**Outcome:** STOPPED at Step 0. Treated as exit 1 ("lock could not be created"). Nothing else was done.

## What happened
- Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
- The only Mac shell available to this session (Desktop Commander `start_process`) needs approval. The request was **declined automatically** because no one was there to approve it during the scheduled run.
- The sandbox shell can't reach `RC Karpathy Wiki Project/scripts/`. Only `wiki/` and `wiki/review/` are mounted, so the lock script couldn't be run another way.
- No exit code was obtained, so per Step 0 the pipeline did **not** run unlocked.

## What was NOT done
- No agent definitions or queue read (Steps 1–2)
- No 15a / 15b / 15c work, result files, register appends, queue tags or backups (Steps 3–6)
- No lock release (Step 7). No lock was taken, so there is nothing to release and no stale-break should follow from this run.

## To fix for future runs
Do one of these:
- Pre-approve Desktop Commander `start_process` for scheduled runs, or
- Mount the project root (or `scripts/`) in this task's session, so the lock script can run from the sandbox shell.

Either way, the queue is unchanged and will be picked up by the next run that gets the lock.
