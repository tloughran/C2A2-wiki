# Lit pipeline run skipped — lock could not be acquired

- **Date:** 2026-12-09 (~05:33 UTC)
- **Run ID:** cowork-1582da46-20261209 (local Cowork scheduled run of `c2a2-lit-search-pipeline`)
- **Outcome:** STOPPED at Step 0. Nothing written: no 15a/15b result files, no register appends, no queue tags, no backups. Queue and agent definitions were not read.

## Why

Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.

1. **Desktop Commander `start_process`** (the only Mac shell available): the call was auto-declined because no one was present to approve it during the scheduled run.
2. **Sandbox Linux shell:** cannot reach the script. Only `wiki/` and `wiki/review/` are mounted; `RC Karpathy Wiki Project/scripts/` is not. Running the script from the sandbox would also not be "on the Mac" as the task requires.

Treated as the exit-1 case ("lock could not be created at all — do not run unlocked").

## Observed state (read-only, before stopping)

- `review/lit_pipeline.lock.d` did **not** exist at ~05:33 UTC, so no other copy appeared to be holding the lock. This run did not create it, so there is nothing to release.

## To fix for future runs

- Pre-approve Desktop Commander `start_process` for this scheduled task (or for this specific `lit_pipeline_lock.sh` command), **or**
- Mount the project's `scripts/` folder into the Cowork session and amend Step 0 to allow running the lock script from the sandbox shell (the lock directory lives in the mounted `review/` folder, so mutual exclusion would still hold, if the cloud routine uses the same path).

Any items queued in `architecture/for_lit_search.md` remain unprocessed until the next run that can take the lock.
