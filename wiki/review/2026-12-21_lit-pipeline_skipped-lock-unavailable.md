# Lit pipeline (15a/15b/15c) — run skipped: lock could not be acquired

- **Date:** 2026-12-21
- **Run ID:** cowork-353fddf0-2026-12-21 (scheduled task `c2a2-lit-search-pipeline`, Cowork local run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all — do not run unlocked").

## What happened

1. The Cowork Linux sandbox cannot reach `RC Karpathy Wiki Project/scripts/lit_pipeline_lock.sh` — only `wiki/` and `wiki/review/` are mounted, not the project-root `scripts/` folder.
2. Running the script on the Mac through Desktop Commander (`start_process`) was **declined automatically**: no one was present to approve the tool in this scheduled run.
3. The lock script never ran, so this run neither holds the lock nor knows whether it is held.

## What was NOT done

- No queue read, no 15a/15b/15c searches, no result files, no register appends, no queue tags, no backups.
- No lock acquire, so no release is due. `review/lit_pipeline.lock` (the audit trail) was not touched.

## To fix for future runs (pick one)

- Pre-approve Desktop Commander `start_process` for scheduled runs, so Step 0 can run on the Mac; or
- Connect the project root (or `scripts/`) as a Cowork folder **and** confirm the script works from the Linux sandbox. Note: a lock taken from the sandbox only excludes the cloud copy if both copies see the same `review/lit_pipeline.lock.d` directory.

The queue (`architecture/for_lit_search.md`) is unchanged, so the next run that gets the lock will pick up any queued items.
