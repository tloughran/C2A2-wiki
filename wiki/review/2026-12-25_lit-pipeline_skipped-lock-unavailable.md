# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-25, 02:35 EST
- **Run ID:** local-lit-2026-12-25 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

Running a command on the Mac through Desktop Commander `start_process` (a read of `scripts/lit_pipeline_lock.sh`, before the acquire) was declined automatically: unattended run, no one to approve. The acquire itself was therefore not attempted. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Today's work was done by the cloud copy

`cloud-lit-2026-12-25` logged LOCKED 05:36:03Z, RELEASED 05:38:08Z (00:36-00:38 EST). Read-only check: all 5 new literature items are tagged searched and dispositioned, all 10 result files exist, and MONITOR-734/-735 and REVISE-558/-559/-560 are in their registers. The other 7 items from that pass are [IN-HOUSE]. The content of the evaluations was not reviewed.

## New problem: the cloud copy logged its lock in the wrong file

Today's cloud LOCKED/RELEASED lines are in `architecture/lit_pipeline.lock`, not `review/lit_pipeline.lock`, whose last entry is 12-23. Before today, the last line in the `architecture/` file was from 2026-10-15. Anyone checking only the `review/` trail would conclude that no cloud run happened today. Neither file was edited by this run.

Both lines are also manual appends ("script unavailable"), so they do not exclude another copy.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one and pre-approve `start_process` for this task. Approving it without retiring one copy could bring back the October overwrites.
2. **Cloud lock path:** point the cloud copy at `review/lit_pipeline.lock`.
3. **Backlog (OPEN-296):** 163 older literature items and 78 premise blocks marked for re-check, per the cloud run's 12-24 count; not re-counted here.
