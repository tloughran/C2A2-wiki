# Lit pipeline (15a/15b/15c): local run skipped, lock could not be acquired

- **Date:** 2026-12-28, 02:35 EST (session started 00:34 EST)
- **Run ID:** local-lit-2026-12-28 (scheduled task `c2a2-lit-search-pipeline`, local Cowork run)
- **Outcome:** STOPPED at Step 0. Treated as the exit-1 branch ("do not run unlocked"). The lock script never ran, so there is no real exit code.

## What happened

The sandbox shell cannot reach `scripts/`. This run asked to connect that folder (`request_cowork_directory`, `scripts/` only); the request was declined automatically because no one was available to approve it. The script was not then tried through Desktop Commander, since that would have gone around the declined request. This run wrote only this note: no searches, result files, register appends, queue tags or backups. No lock was acquired, so no release is due.

## Nothing new was missed today

`cloud-lit-2026-12-28` logged a null run at the end of `architecture/for_lit_search.md` (file modified 00:35 EST): nothing was registered for 12-27, and it found 0 new literature items unsearched and 0 searched-but-undispositioned. That is the cloud run's count, not re-checked here. It took no lock; the last entry in `review/lit_pipeline.lock` is 12-26.

## Still open (Tom's call)

1. **Two registrations:** recommended fix is to remove the local one, since the cloud copy does the work. If the local copy is preferred, remove the cloud one and give this task standing access to run the lock script. Do not do that while both remain: the cloud copy logs its lock by hand, which does not exclude another copy.
2. **Backlog (OPEN-296, raised 2026-11-08):** 163 older literature items, per the cloud run today, plus 15d's premise re-check blocks and weekly re-search requests (297 and 105 per the 12-27 evening sync, as quoted by the cloud run). Not re-counted here. Both copies are leaving these alone until OPEN-296 is answered.
