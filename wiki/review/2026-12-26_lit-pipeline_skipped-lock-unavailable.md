# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-26, 02:35 EST (session started 00:33 EST)
- **Run ID:** local-lit-2026-12-26 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

The `acquire` command, sent through Desktop Commander `start_process`, was declined automatically: unattended run, no one to approve. The sandbox shell cannot reach `scripts/`. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Today's work was done by the cloud copy

`cloud-lit-2026-12-26` logged LOCKED 05:35:27Z, RELEASED 05:37:47Z (00:35-00:37 EST). Read-only check: ASSUMPTION-2192 and PRESUMPTION-1285/-1286 are tagged searched and dispositioned, all 6 result files exist, and PREMISE-240 and REVISE-561/-562 are in their registers. The other 6 items from that pass are [IN-HOUSE]. The content of the evaluations was not reviewed.

The cloud lock lines are back in `review/lit_pipeline.lock` (on 12-25 they went to `architecture/lit_pipeline.lock`).

## The two copies overlapped today

This session read the queue at 00:33:53 EST, when the 3 items were still unsearched. The cloud copy logged its lock 94 seconds later, by manual append ("script unavailable"), not through the script. Had the acquire been approved, both copies could have worked the same 3 items at once. The lock only excludes copies that use the script.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one and pre-approve `start_process` for this task. Do not approve it while both remain.
2. **Backlog (OPEN-296):** 163 older literature items and 78 premise blocks marked for re-check, per the cloud run's 12-24 count; not re-counted here.
