# Lit pipeline (15a/15b/15c) — 2026-12-08 — SKIPPED, lock unavailable

- **Run id:** cowork-353fddf0-2026-12-08T0033 (scheduled task `c2a2-lit-search-pipeline`, Cowork local)
- **Time:** 2026-12-08 00:33 EST
- **Outcome:** Step 0 failed. Treated as **exit 1** (lock could not be created). Pipeline not run.

## What happened
- `scripts/lit_pipeline_lock.sh` sits outside the folders mounted in the Cowork sandbox, and it needs a shell on the Mac.
- The run tried the Desktop Commander `start_process` call (the only Mac shell available). It was **declined automatically** because no one was there to approve it during the scheduled run.
- So the lock script never ran, and no exit code came back.

## What was written
- Only this note. Nothing else: no result files, no register appends, no queue tags, no backups. The queue was not read. `review/lit_pipeline.lock` and `lit_pipeline.lock.d` were not touched. Step 7 release is not needed because no lock was acquired.

## Pattern
- This is the latest in a daily run of skip notes going back to at least 2026-11-21 (`*_skipped-lock-unavailable` / `*_lock-not-acquired`). The queue has not been processed in that time.

## Fix (needs Tom)
Pick one:
1. Pre-approve Desktop Commander `start_process` for this scheduled task, or allow just the lock-script command, so unattended runs can get the lock.
2. Mount `RC Karpathy Wiki Project/scripts` in the task's session so the lock can run in the sandbox. Check first that `mkdir`-based locking is atomic across that mount.
3. Remove one of the two registrations (local vs cloud routine), then simplify Step 0.
