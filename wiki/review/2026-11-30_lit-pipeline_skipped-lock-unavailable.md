# Lit pipeline (15a/15b/15c) — run skipped: lock could not be acquired

- **Date:** 2026-11-30
- **Run:** scheduled task `c2a2-lit-search-pipeline`, Cowork local session (run-id intended: `cowork-local-1582da46-2026-11-30`)
- **Outcome:** STOPPED at Step 0. Nothing was written apart from this note.

## What happened

Step 0 says to run `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.

1. The Cowork Linux sandbox cannot reach the script. `RC Karpathy Wiki Project/scripts/` is outside the mounted folders (only `wiki/` and `wiki/review/` are mounted). The sandbox is also Linux, not the Mac.
2. Desktop Commander, the only Mac shell available, was **declined automatically** because no one was there to approve the tool call during this scheduled run.

So the lock script never ran and no exit code came back. Step 0 says to treat a lock that cannot be created like exit 1: **do not run unlocked**. This run did not:

- read the queue (`architecture/for_lit_search.md`)
- write any 15a/15b result files
- append to `lit_search_returns.md`, `validated_premises.md`, `monitor_queue.md` or `revision_flags.md`
- add queue tags or make backups
- create or touch `review/lit_pipeline.lock.d` or `review/lit_pipeline.lock`

Step 7 (release) does not apply, because this run never held the lock.

## For Tom

- To let this local copy run unattended, approve Desktop Commander's `start_process` for scheduled runs, or give the task some other Mac-shell route to `scripts/lit_pipeline_lock.sh`.
- If the cloud routine copy ran today and took the lock, today's queue may already be processed. Check `review/lit_pipeline.lock` (the audit trail) for its entry.
- Until one of the two registrations is removed, this local copy will keep stopping at Step 0 whenever approvals aren't available. It fails safe, but it does nothing.
