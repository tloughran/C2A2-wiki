# Lit pipeline (15a/15b/15c) — run skipped: lock could not be acquired

- **Date:** 2026-12-22
- **Run ID:** cowork-353fddf0-2026-12-22 (scheduled task `c2a2-lit-search-pipeline`, Cowork local run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("lock could not be created at all — do not run unlocked").

## What happened

1. The Cowork Linux sandbox still cannot reach `RC Karpathy Wiki Project/scripts/lit_pipeline_lock.sh`. Only `wiki/` and `wiki/review/` are mounted.
2. Running the script on the Mac through Desktop Commander (`start_process`) was **declined automatically** again, because no one was there to approve it during the scheduled run.
3. The lock script never ran. This run did not get the lock, so it cannot tell whether another copy holds it.

## What was NOT done

- No queue read, no 15a/15b/15c searches, no result files, no register appends, no queue tags, no backups.
- No lock acquire, so no release is due. `review/lit_pipeline.lock` (the audit trail) was not touched.

## Pattern

Every local run since 2026-11-14 has been skipped at Step 0: 39 days in a row. The last notes showing items processed are the cloud-run notes, and the newest is `2026-11-13_lit-pipeline_cloud-run_2-items-monitor.md`. Since then the cloud copy has left no notes, so it appears to be idle or failing too (not verified). Until one of the fixes below is applied, no queued item will be processed.

## Fix (pick one)

- Pre-approve Desktop Commander `start_process` for scheduled runs, so Step 0 can run on the Mac; or
- Connect the project root (or `scripts/`) as a Cowork folder **and** confirm the script works from the Linux sandbox. A lock taken from the sandbox only keeps the cloud copy out if both copies see the same `review/lit_pipeline.lock.d` directory.

The queue (`architecture/for_lit_search.md`) is unchanged.
