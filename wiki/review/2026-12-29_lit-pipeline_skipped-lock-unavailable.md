# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-29, 02:35 EST (session started 00:33 EST)
- **Run ID:** local-lit-2026-12-29 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

The acquire command was sent through Desktop Commander `start_process`, the only route this session has to a shell on the Mac. It was declined automatically: unattended run, no one to approve. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Today's work was done by the cloud copy

`cloud-lit-2026-12-29` logged LOCKED 05:35:19Z, RELEASED 05:39:48Z (00:35-00:40 EST) in `review/lit_pipeline.lock`. Read-only check: all 8 new literature items are tagged searched and dispositioned, all 16 result files exist, and REVISE-563 to -566 are in `revision_flags.md`. `monitor_queue.md` has four entries dated today, matching the four MONITOR items (736 to 739) in the cloud log; their numbers were not checked individually. The content of the evaluations was not reviewed. The other 4 items from that pass are [IN-HOUSE] and remain untested.

**The two copies overlapped today.** At 00:33 this run saw the 8 items unsearched; the cloud copy started at 00:35. Had the acquire been approved, both could have written the same files, because the cloud copy logs its lock by hand and never takes the real one.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one first, then pre-approve `start_process` for this task.
2. **Backlog (OPEN-296, raised 2026-11-08):** 163 older literature items, per the cloud run's 12-28 count, plus 15d's re-check blocks. Not re-counted here. Left alone until OPEN-296 is answered.
