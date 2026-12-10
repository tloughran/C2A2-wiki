# Lit pipeline run skipped — lock could not be acquired

- **Date:** 2026-12-10
- **Run ID:** cowork-353fddf0-20261210 (scheduled task `c2a2-lit-search-pipeline`, Cowork local registration)
- **Outcome:** STOPPED at Step 0. Treated as exit 1 (lock could not be created). Nothing was written apart from this note.

## What happened

1. Step 0 requires running `scripts/lit_pipeline_lock.sh acquire` in a shell on the Mac.
2. The only Mac shell available in this session is Desktop Commander `start_process`. That call was **auto-declined** because no one was present to approve it during the scheduled run.
3. The sandbox shell can't stand in for it. `scripts/` sits outside the mounted folders (only `wiki/` and `wiki/review/` are mounted), so the script can't be reached from there. The protocol also says only that script may create `review/lit_pipeline.lock.d`.
4. So the lock was never acquired. Under the task rules, the pipeline did not run unlocked.

## Not done this run

- Agent definitions and queue (`architecture/for_lit_search.md`) were not read
- No 15a / 15b / 15c work: no result files, no tags, no register appends
- No lock release was needed, because no lock was taken

## To fix

- Pre-approve Desktop Commander `start_process` for this scheduled task (or for the lock script command), **or**
- Add the project's `scripts/` folder to the task's connected folders, so the script can be run from the sandbox. Only do this if the script's `mkdir`-based lock behaves correctly across the mount. That needs checking first.
- Separately, the duplicate registration (local vs. cloud routine) is still the root issue that Step 0 works around.
