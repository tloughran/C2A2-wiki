# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-24, 02:34 EST
- **Run ID:** local-lit-2026-12-24 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code and no known holder.

## What happened

Running `scripts/lit_pipeline_lock.sh acquire` on the Mac through Desktop Commander `start_process` was declined automatically (unattended run, no one to approve). This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Nothing new was missed today

- The cloud copy checked the queue at about 00:35 EST and logged a null run: no new intake. It says it did not take the lock.
- A read-only check of the newest queue entries (12-22 pass) agrees: all 5 literature items are dispositioned, and the other 5 are [IN-HOUSE].
- The cloud note says "empty" means nothing was queued, not that nothing happened on 12-23: neither 14a/14b copy found transcripts to read.

## Still open (Tom's call)

1. **Backlog (OPEN-296, raised 2026-11-08):** the cloud note counts 163 older literature items still unsearched, plus 78 premise blocks marked for re-check by 15d. Should this pipeline process them? Counts are the cloud run's; not re-counted here.
2. **Two registrations:** the local copy has been skipping on the lock since at least 2026-12-02 (by its notes), and the cloud copy does the work without using the lock script. Recommended: remove the local registration. If the local copy is preferred, remove the cloud one and pre-approve `start_process` for this task. Approving it without retiring one copy could bring back the October overwrites.
