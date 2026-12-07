# Lit pipeline (15a/15b/15c) — run skipped: lock could not be acquired

- **Date:** 2026-12-07
- **Run ID:** cowork-1b3e883c-2026-12-07 (scheduled Cowork run, local registration)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all — do not run unlocked").

## What happened

Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.

- The Mac shell tool (Desktop Commander `start_process`) was **declined automatically** because no one was present to approve it during the scheduled run.
- The Linux sandbox shell cannot reach `scripts/`: only `wiki/` and `wiki/review/` are mounted, so the lock script isn't available there. I did not hand-create `review/lit_pipeline.lock.d` or edit `review/lit_pipeline.lock`, because the task says only the script may do that.

So no lock was taken, and per the task nothing else was done.

## What was NOT done (nothing written besides this note)

- Agent definitions, provenance protocol and `for_lit_search.md` not read. I don't know whether anything is queued.
- No 15a/15b result files, no `lit_search_returns.md` appends, no queue tags, no 15c dispositions, no backups.
- No release call was needed (nothing was acquired).

## To fix for future runs

Do one of these:

1. Pre-approve Desktop Commander `start_process` for this scheduled task, so the lock script can run on the Mac unattended.
2. Or mount the project's `scripts/` folder in the Cowork session and confirm the script is safe to run from the Linux sandbox against the mounted `review/` dir (mkdir-based locks over the mount need checking first).

If the cloud copy of this routine ran today, its result is in its own note or results. This run did not interfere with it.
