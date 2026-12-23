# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-23
- **Run ID:** cowork-353fddf0-2026-12-23 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

1. Running `scripts/lit_pipeline_lock.sh acquire` on the Mac through Desktop Commander `start_process` was declined automatically (unattended run, no one to approve).
2. A request to connect the project's `scripts/` folder to this session was declined for the same reason.
3. This run did not search, disposition, tag, append to a register, or make a backup. It wrote only this note. No lock was acquired, so no release is due.

## The cloud copy did process items today

The audit trail `review/lit_pipeline.lock` shows `cloud-lit-2026-12-23` releasing at 05:38:26Z (00:38 EST): five items searched, dispositions 1165-1169 (MONITOR-732, -733; REVISE-555, -556, -557). It also shows a completed cloud run on 2026-12-22 (dispositions 1160-1164).

**Correction:** the 2026-12-22 local note said the cloud copy "appears to be idle or failing too". That was wrong: the cloud copy's 12-22 run had finished before that note was written.

## The lock is not protecting anything

- Recent cloud entries read "manual append; script unavailable". The cloud copy records a lock by hand and does not use the script.
- Today's cloud LOCKED and RELEASED lines carry the same timestamp, so they were probably written together, not before and after the work.
- If the local copy were given access to the script, it could get the lock while the cloud copy was working. Approving access without retiring one copy could bring back the October overwrites.

## Recommended fix (Tom's call)

Remove the local registration and keep the cloud one, which is doing the work. If the local copy is preferred, remove the cloud one and pre-approve Desktop Commander `start_process` for this task.
