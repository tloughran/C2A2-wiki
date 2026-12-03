# Lit pipeline run skipped: lock could not be acquired

- **Date:** 2026-12-03
- **Run ID:** cowork-1582da46-2026-12-03 (Cowork scheduled task `c2a2-lit-search-pipeline`)
- **Outcome:** STOPPED at Step 0. Nothing written: no 15a/15b/15c result files, no register appends, no queue tags, no backups. This note is the only file created.

## Why

Step 0 says to run `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac. This run had no way to do that:

1. **The sandbox shell can't reach the script.** It mounts only `wiki/` and `wiki/review/`. `RC Karpathy Wiki Project/scripts/` sits outside those folders, so it doesn't exist in the sandbox.
2. **The Mac shell call was declined.** The Desktop Commander `start_process` call was declined automatically, because nobody was there to approve it during the scheduled run.

The lock state was never checked: the script never ran, so there was no exit code to read. Following Step 0, I treated this like **exit 1** (the lock could not be created) and did not run unlocked. I did not read or touch `review/lit_pipeline.lock` or `review/lit_pipeline.lock.d`.

## To fix for future runs (one of these)

- Pre-approve Desktop Commander `start_process` for this scheduled task, so it can run the lock script on the Mac.
- Or connect the project root (`RC Karpathy Wiki Project/`) as a Cowork folder, so the sandbox can see `scripts/`. Check first whether the script's `mkdir`-based lock behaves correctly through the sandbox mount.

Queued items in `architecture/for_lit_search.md` were not processed and will carry over to the next run that gets the lock.
