#!/bin/bash
#
# publish_sociogram.sh -- weekly regen-then-publish for the Sociogram,
# wiki/wiki_narration.html.
#
# Why this exists: the Sociogram had no scheduled job. Its data was last rebuilt
# by hand on 2026-09-28; by 2026-12-06 roughly 700 dated vault files were missing
# from the graph and the "Since" slider ended ten weeks in the past. A UI patch
# on 2026-10-25 touched the file and made it look maintained. Every other live
# artifact (connectome, metabolism, heartbeat) already had a job; this is the
# same pattern as publish_prs_connectome.sh, kept deliberately smaller.
#
# Runs ON THE MAC (git push creds). Regeneration goes through
# wiki/c2a2-wiki-narration/regen_sociogram.sh and nothing else -- that wrapper
# owns the --summa flag, the agent layer and the delta guards.
#
# Exit codes:
#   0 = pushed, or nothing to do (regen produced no change)
#   1 = a gate or the regen failed, or the push was rejected. On regen failure the
#       artifact and build_meta.json are restored from HEAD. On push reject the
#       commit stays LOCAL; `git pull --no-rebase --autostash origin main` on the Mac
#       (merge, never rebase -- CLAUDE.md), then re-run.
#
# Safety properties (same as the connectome job):
#   - Single instance via an atomic mkdir lock.
#   - Refuses to run off main. Never force-pushes. Never `git add -A`.
#   - Refuses to run if either output already has uncommitted changes, so it can
#     never clobber hand work and its restore-on-failure is always safe.
#   - Commits exactly two files by pathspec and verifies that afterwards.
#
# Usage: publish_sociogram.sh [--dry-run]
#   --dry-run runs every gate and the regen, reports what would be committed,
#   then restores both files and stops before `git commit`.

set -uo pipefail

REPO="/Users/tomloughran/Documents/Claude/Projects/RC Karpathy Wiki Project"
ART="wiki/wiki_narration.html"
META="wiki/c2a2-wiki-narration/scripts/build_meta.json"
REGEN="wiki/c2a2-wiki-narration/regen_sociogram.sh"
DEPLOY_BRANCH="main"
LOCKDIR="/tmp/publish_sociogram.lock"
LOG="$HOME/Library/Logs/c2a2-sociogram-publish.log"

DRYRUN=0
[ "${1:-}" = "--dry-run" ] && DRYRUN=1

ts() { date "+%Y-%m-%dT%H:%M:%S%z"; }
log() { echo "[$(ts)] $*" | tee -a "$LOG"; }
fail() { log "FAIL: $*"; log "Nothing published."; rmdir "$LOCKDIR" 2>/dev/null; exit 1; }
done_ok() { log "$*"; log "=== publish_sociogram done ==="; rmdir "$LOCKDIR" 2>/dev/null; exit 0; }
restore() { git checkout -q HEAD -- "$ART" "$META" 2>>"$LOG" || log "WARN: could not restore $ART / $META from HEAD"; }
date_end() { grep -oE "var DATE_END = '[0-9-]*'" "$ART" | head -1 | grep -oE "[0-9]{4}-[0-9]{2}-[0-9]{2}" || echo "none"; }
node_count() { python3 -c 'import json,sys;print(json.load(open(sys.argv[1])).get("nodes","?"))' "$META" 2>/dev/null || echo "?"; }

cd "$REPO" || { echo "repo not found: $REPO"; exit 1; }
mkdir -p "$(dirname "$LOG")"

# --- Gate 0: single instance. mkdir is atomic; macOS has no flock. ------------
if ! mkdir "$LOCKDIR" 2>/dev/null; then
  log "another publish_sociogram is running (lock $LOCKDIR held). Exiting."
  exit 0
fi
if [ "$DRYRUN" -eq 1 ]; then log "=== publish_sociogram start (DRY RUN) ==="; else log "=== publish_sociogram start ==="; fi

# --- Gate 1: the deploy branch. ----------------------------------------------
branch=$(git symbolic-ref --short HEAD 2>/dev/null) || fail "cannot read current branch"
[ "$branch" = "$DEPLOY_BRANCH" ] || fail \
  "on branch '$branch', not '$DEPLOY_BRANCH'. Deploy is origin/$DEPLOY_BRANCH; publishing from here would not update the live site."
for f in "$ART" "$META" "$REGEN"; do [ -f "$f" ] || fail "missing $f"; done

# --- Gate 2: outputs must be clean. ------------------------------------------
# An uncommitted change to either file is someone's work in progress (a session
# mid-regen, a hand patch). Regenerating over it would destroy it, and the
# restore below would too. Leave it alone and say so.
if ! git diff --quiet HEAD -- "$ART" "$META"; then
  fail "$ART or $META has uncommitted changes. Commit or discard them first; not regenerating over work in progress."
fi

before_end=$(date_end); before_n=$(node_count)
log "before: $before_n nodes, newest node date $before_end"

# --- Regenerate (the wrapper carries the Summa / agent / delta guards). ------
if ! regen_out=$(bash "$REGEN" 2>&1); then
  log "$regen_out"; restore
  fail "regen_sociogram.sh rejected the build. $ART and $META restored from HEAD."
fi
log "$(echo "$regen_out" | tail -1)"

after_end=$(date_end); after_n=$(node_count)
log "after:  $after_n nodes, newest node date $after_end"

# --- Guard: time must not run backwards. -------------------------------------
# The stall this job exists to end showed up as a frozen DATE_END. A build whose
# newest node is OLDER than the one it replaces has lost recent files.
if [ "$before_end" != "none" ] && { [ "$after_end" = "none" ] || [ "$after_end" \< "$before_end" ]; }; then
  restore
  fail "newest node date went backwards ($before_end -> $after_end). Restored from HEAD."
fi

# --- Guard: GitHub rejects any file over 100 MB. ------------------------------
# The artifact was 63 MB at 5,287 nodes and grows with the vault. A commit that
# carries an oversized blob cannot be pushed and is awkward to unwind, so stop
# BEFORE committing, with room to spare.
bytes=$(wc -c < "$ART" | tr -d ' ')
log "artifact size: $(( bytes / 1048576 )) MB"
if [ "$bytes" -gt $(( 95 * 1048576 )) ]; then
  restore
  fail "$ART is $(( bytes / 1048576 )) MB; GitHub's hard limit is 100 MB. Restored from HEAD. The Sociogram needs slimming before it can publish."
fi

# --- Nothing to publish? ------------------------------------------------------
if git diff --quiet HEAD -- "$ART" "$META"; then
  done_ok "regen produced no change; nothing to publish."
fi

if [ "$DRYRUN" -eq 1 ]; then
  restore
  done_ok "DRY RUN: would commit and push ($before_n -> $after_n nodes, newest $before_end -> $after_end). Files restored; no git write performed."
fi

# --- Commit, waiting out a held index.lock. ----------------------------------
msg="Regen Sociogram: ${before_n} -> ${after_n} nodes, newest ${after_end} (weekly, automated)"
committed=0
for attempt in 1 2 3 4 5 6; do
  if commit_err=$(git commit -q -m "$msg" -- "$ART" "$META" 2>&1); then committed=1; break; fi
  case "$commit_err" in
    *index.lock*) log "git index locked by another process (attempt $attempt/6); waiting 15s"; sleep 15 ;;
    *"nothing to commit"*) done_ok "nothing to commit (raced with another publisher)." ;;
    *) fail "git commit failed: $commit_err" ;;
  esac
done
[ "$committed" -eq 1 ] || fail "git index still locked after 6 attempts (90s). NOT pushed; regen is uncommitted on disk."

# --- Verify the commit touched only the two outputs. -------------------------
changed=$(git show --name-only --pretty=format: HEAD | grep -v '^$' | sort | tr '\n' ' ')
case "$changed" in
  "$ART "|"$META $ART "|"$META ") log "commit scope OK: $changed" ;;
  *) fail "commit touched unexpected files -- NOT pushing. Committed: $changed" ;;
esac

# --- Push. Never force. -------------------------------------------------------
if ! git push origin "$DEPLOY_BRANCH" >>"$LOG" 2>&1; then
  fail "push rejected (likely non-fast-forward; origin moved). Commit is LOCAL. Run 'git pull --no-rebase --autostash origin main' on the Mac (merge, never rebase), then re-run. NOT force-pushing."
fi
done_ok "PUBLISHED: ${before_n} -> ${after_n} nodes, newest node ${after_end}, pushed to origin/$DEPLOY_BRANCH."
