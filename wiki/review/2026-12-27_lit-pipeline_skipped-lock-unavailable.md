# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-27, 02:35 EST (session started 00:34 EST)
- **Run ID:** local-lit-2026-12-27 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

The `acquire` command, sent through Desktop Commander `start_process`, was declined automatically: unattended run, no one to approve. The sandbox shell cannot reach `scripts/`. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Nothing new was missed today

`cloud-lit-2026-12-27` logged a null run at the end of `architecture/for_lit_search.md` (file modified 00:35 EST): nothing was registered for 12-26, and no new literature item is waiting. It took no lock, so `review/lit_pipeline.lock` has no 12-27 entry. Read-only check here: every item from the 12-25 pass (the latest) is either dispositioned or [IN-HOUSE].

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one and pre-approve `start_process` for this task. Do not approve it while both remain: the cloud copy logs its lock by hand, which does not exclude another copy.
2. **Backlog (OPEN-296, raised 2026-11-08):** 163 older literature items, per the cloud run's count today, plus the premise blocks marked for re-check (78 as last counted 12-24). Not re-counted here. Both copies are leaving these alone until OPEN-296 is answered.
