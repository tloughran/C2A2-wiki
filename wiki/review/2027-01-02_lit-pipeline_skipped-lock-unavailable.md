# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2027-01-02, 02:34 EST (session started 00:33 EST)
- **Run ID:** local-lit-2027-01-02 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

The acquire command was sent through Desktop Commander `start_process`, this session's route to a shell on the Mac. It was declined automatically: unattended run, no one to approve. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Today's work was done by the cloud copy

`cloud-lit-2027-01-02` logged LOCKED 05:35:06Z, RELEASED 05:37:17Z (00:35-00:37 EST) in `review/lit_pipeline.lock`. Read-only check: both new literature items (ASSUMPTION-2213, PRESUMPTION-1305) are tagged searched and dispositioned, their 4 result files exist, MONITOR-746 is in `monitor_queue.md`, and REVISE-573 is in `revision_flags.md`. The content of the evaluations was not reviewed. ASSUMPTION-2212 is [IN-HOUSE] and was not searched.

The two copies overlapped again (local start 00:33, cloud 00:35). The cloud copy logs its lock by hand and never takes the real one, so an approved local run could have collided with it.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one first, then pre-approve `start_process` for this task. `review/` already held 58 lock-skip notes before this one.
2. **Backlog (OPEN-296, raised 2026-11-08):** older literature items remain undispositioned (163 per the cloud run's 12-28 count, not re-counted here). Left alone until OPEN-296 is answered.
