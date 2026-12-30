# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-30, 02:35 EST (session started 00:33 EST)
- **Run ID:** local-lit-2026-12-30 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

Desktop Commander `start_process` is the only route this session has to a shell on the Mac. The first call, a read of the lock script before running it, was declined automatically: unattended run, no one to approve. The acquire command itself was therefore not sent. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Today's work was done by the cloud copy

`cloud-lit-2026-12-30` logged LOCKED 05:35:56Z, RELEASED 05:37:43Z (00:35-00:37 EST) in `review/lit_pipeline.lock`. Read-only check: all 4 new literature items (ASSUMPTION-2205, PRESUMPTION-1294, -1296, -1297) are tagged searched and dispositioned, all 8 result files exist, MONITOR-740 is in `monitor_queue.md`, and REVISE-567 to -569 are in `revision_flags.md`. The content of the evaluations was not reviewed. The other 4 items from that pass (ASSUMPTION-2202, -2204, PRESUMPTION-1295, -1298) are [IN-HOUSE] and remain untested.

**The two copies overlapped again.** This session started at 00:33 and the cloud copy at 00:35. The cloud copy logs its lock by hand and never takes the real one, so if shell access had been approved, both could have written the same files.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one first, then pre-approve `start_process` for this task. There were already 43 lock-unavailable notes in `review/` before this one, the earliest dated 2026-10-31.
2. **Backlog (OPEN-296, raised 2026-11-08):** 163 older literature items, per the cloud run's 12-28 count, plus 15d's re-check blocks. Not re-counted here. Left alone until OPEN-296 is answered.
