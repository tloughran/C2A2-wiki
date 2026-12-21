#!/bin/bash
#
# publish_formal.sh -- keep the Formal tab, wiki/formal.html, current with the
# theory repository ~/C2A2-Formal.
#
# Why this exists: the page was built by hand on 2026-12-18 and copied into
# wiki/. Nothing rebuilt it, so three days later its source lines and its
# history view were already behind the theory files. Same pattern as
# publish_sociogram.sh, smaller: the build takes seconds and the page is under
# 1 MB, so this polls daily and does nothing on most days.
#
# It READS the theory repository and never writes to it. In particular it does
# not regenerate the PRS-Formal links json (a tracked file over there, owned by
# the theory thread). If that json is older than the theory files, the line
# numbers it carries are wrong and the page would show the wrong Isabelle
# source under a proposition, so the job HOLDS and says so.
#
# Runs ON THE MAC (git push creds, and the theory folder is outside ~/Documents).
#
# Exit codes:
#   0 = published, or nothing to do, or HELD (the theory repository is not in a
#       publishable state: see the gates). A hold is a verdict, not a fault.
#   1 = a gate, the build or a check failed, or the push was rejected. The page
#       is left as it was. On a push reject the commit stays LOCAL.
#
# Safety properties:
#   - Single instance via an atomic mkdir lock.
#   - Refuses to run off main. Never force-pushes. Never `git add -A`.
#   - Refuses if wiki/formal.html has uncommitted changes.
#   - Builds to a temp file; the page is replaced only after every check passes.
#   - Publishes only what the theory repository has already pushed.
#   - Commits exactly one file by pathspec and verifies that afterwards.
#
# Writes scheduler/formal_site.json (every real run) and one line per run to
# scheduler/formal_site.md. Writes formal_site.FAILED at the repo root on a FAIL,
# and on a hold that has lasted HOLD_ALARM_DAYS (a page frozen behind a hold
# nobody clears looks exactly like a quiet theory repository); removes it
# otherwise. check_scheduler_health.py reads both.
#
# Usage: publish_formal.sh [--dry-run]
#   --dry-run runs every gate, the build and the checks, reports what it would
#   do, and writes nothing (no page, no git, no status file).

set -uo pipefail

REPO="${C2A2_WIKI_REPO:-/Users/tomloughran/Documents/Claude/Projects/RC Karpathy Wiki Project}"
FORMAL="${C2A2_FORMAL:-$HOME/C2A2-Formal}"
export C2A2_FORMAL="$FORMAL"
ART="wiki/formal.html"
BUILD="formal/build_formal_site.py"
DEPLOY_BRANCH="main"
LOCKDIR="${C2A2_FORMAL_LOCK:-/tmp/publish_formal.lock}"
LOG="${C2A2_FORMAL_LOG:-$HOME/Library/Logs/c2a2-formal-publish.log}"
STATUS_DIR="scheduler"
MAX_DROP_PCT=10
HOLD_ALARM_DAYS=7
MARKER="formal_site.FAILED"

DRYRUN=0
[ "${1:-}" = "--dry-run" ] && DRYRUN=1

thead=""; new_n=""; TMP=""

ts() { date "+%Y-%m-%dT%H:%M:%S%z"; }
log() { echo "[$(ts)] $*" | tee -a "$LOG"; }

record() {
  [ "$DRYRUN" -eq 1 ] && return 0
  python3 - "$STATUS_DIR" "$1" "$2" "$thead" "$new_n" "$MARKER" "$HOLD_ALARM_DAYS" <<'PY' 2>>"$LOG" || log "WARN: could not write the status file"
import sys, json, os, datetime
d, verdict, reason, head, n, marker, alarm_days = sys.argv[1:8]
os.makedirs(d, exist_ok=True)
p = os.path.join(d, 'formal_site.json')
try:
    old = json.load(open(p))
except Exception:
    old = {}
now = datetime.datetime.now().astimezone().isoformat(timespec='seconds')
held = ''
if verdict == 'HELD':
    held = old.get('held_since') if old.get('verdict') == 'HELD' and old.get('held_since') else now
new = {'checked_at': now, 'verdict': verdict, 'reason': reason, 'theory_head': head,
       'propositions': n, 'held_since': held,
       'published_at': now if verdict == 'PUBLISHED' else old.get('published_at', '')}
with open(p, 'w') as f:
    json.dump(new, f, indent=1)
with open(os.path.join(d, 'formal_site.md'), 'a') as f:
    f.write('%s %s -- %s\n' % (now, verdict, reason))
alarm = ''
if verdict == 'FAIL':
    alarm = reason
elif verdict == 'HELD':
    days = (datetime.datetime.fromisoformat(now) - datetime.datetime.fromisoformat(held)).days
    if days >= int(alarm_days):
        alarm = 'held %d days: %s' % (days, reason)
if alarm:
    with open(marker, 'w') as f:
        f.write('[%s] %s\n' % (datetime.datetime.now().strftime('%Y-%m-%d %H:%M:%S'), alarm))
elif os.path.exists(marker):
    os.remove(marker)
PY
}

finish() { [ -n "$TMP" ] && rm -rf "$TMP"; rmdir "$LOCKDIR" 2>/dev/null; }
fail() { log "FAIL: $*"; log "Nothing published."; record FAIL "$*"; finish; exit 1; }
hold() { log "HELD: $*"; log "Nothing published."; record HELD "$*"; finish; exit 0; }
done_ok() { log "$2"; log "=== publish_formal done ==="; record "$1" "$2"; finish; exit 0; }

# Prints "<propositions> <pairs> <theory head> <hash of everything but the build stamp>".
page_stats() {
  python3 - "$1" <<'PY'
import sys, json, hashlib
line = next((l for l in open(sys.argv[1], encoding='utf-8') if l.startswith('const D=')), None)
if line is None:
    sys.exit(2)
D = json.loads(line.strip()[len('const D='):].rstrip(';'))
if not isinstance(D, dict):
    sys.exit(2)
D.pop('built', None)
n = sum(len(t['props']) for t in D['thinkers']) + len(D['bridges'])
h = hashlib.sha1(json.dumps(D, sort_keys=True).encode()).hexdigest()[:12]
print(n, len(D['pairs']), D.get('head') or 'none', h)
PY
}

tgit() { git -C "$FORMAL" "$@"; }

cd "$REPO" || { echo "repo not found: $REPO"; exit 1; }
mkdir -p "$(dirname "$LOG")"

# --- Gate 0: single instance. mkdir is atomic; macOS has no flock. ------------
if ! mkdir "$LOCKDIR" 2>/dev/null; then
  log "another publish_formal is running (lock $LOCKDIR held). Exiting."
  exit 0
fi
if [ "$DRYRUN" -eq 1 ]; then log "=== publish_formal start (DRY RUN) ==="; else log "=== publish_formal start ==="; fi
TMP=$(mktemp -d /tmp/publish_formal.XXXXXX) || fail "cannot make a temp folder"

# --- Gate 1: the deploy branch, and the files this needs. --------------------
branch=$(git symbolic-ref --short HEAD 2>/dev/null) || fail "cannot read current branch"
[ "$branch" = "$DEPLOY_BRANCH" ] || fail \
  "on branch '$branch', not '$DEPLOY_BRANCH'. Deploy is origin/$DEPLOY_BRANCH; publishing from here would not update the live site."
for f in "$ART" "$BUILD"; do [ -f "$f" ] || fail "missing $f"; done
[ -d "$FORMAL/.git" ] || fail "theory repository not found at $FORMAL"
command -v node >/dev/null 2>&1 || fail "node not found; the page script cannot be checked, so nothing is published"

# --- Gate 2: the page must be clean. -----------------------------------------
# An uncommitted change is someone's work in progress. Leave it alone.
if ! git diff --quiet HEAD -- "$ART"; then
  fail "$ART has uncommitted changes. Commit or discard them first; not building over work in progress."
fi

# --- Gate 3: the theory repository must be in a publishable state. -----------
# The page carries Isabelle source and links to GitHub by line. Both are only
# right when what is on disk is what is on origin. Pushing over there needs
# Tom's word and a clean build; this job must not publish ahead of that.
tbranch=$(tgit symbolic-ref --short HEAD 2>/dev/null) || fail "cannot read the theory repository's branch"
[ "$tbranch" = "main" ] || hold "theory repository is on branch '$tbranch', not main"
thead=$(tgit rev-parse --short HEAD 2>/dev/null) || fail "cannot read the theory repository's head"
if [ "$(tgit rev-parse HEAD)" != "$(tgit rev-parse origin/main 2>/dev/null)" ]; then
  hold "theory repository head $thead is not origin/main (commits not yet pushed, or not yet pulled)"
fi
tdirty=$(tgit status --porcelain --untracked-files=no -- ':(glob)*.thy' ROOT RULINGS_LEDGER.md \
  prs-formal-links/prs_formal_links.json prs-formal-links/trip.json 2>/dev/null)
[ -z "$tdirty" ] || hold "theory repository has uncommitted changes to files the page reads: $(echo "$tdirty" | tr '\n' ' ')"

# The links json records the LINE of each proposition. A theory file committed
# after the json was last generated may have moved those lines (2026-12-21: a
# header comment added to Levin.thy shifted every Levin proposition, and a
# rebuild showed the comment where an axiom should be).
json_ct=$(tgit log -1 --format=%ct -- prs-formal-links/prs_formal_links.json)
thy_ct=$(tgit log -1 --format=%ct -- ':(glob)*.thy')
[ -n "$json_ct" ] || fail "the theory repository has no committed prs-formal-links/prs_formal_links.json"
if [ -n "$thy_ct" ] && [ "$json_ct" -lt "$thy_ct" ]; then
  hold "the PRS-Formal links json is older than the newest theory-file commit; regenerate the links (theory thread) and push"
fi

# --- Build to a temp file. ----------------------------------------------------
NEW="$TMP/formal.html"
if ! build_out=$(C2A2_FORMAL_OUT="$NEW" python3 "$BUILD" 2>&1); then
  log "$build_out"
  fail "the build refused or crashed; $ART untouched."
fi
log "$(echo "$build_out" | tail -1)"
[ -s "$NEW" ] || fail "the build wrote no page"

# --- Checks on the new page. --------------------------------------------------
old_stats=$(page_stats "$ART") || fail "cannot read the data in the current $ART"
new_stats=$(page_stats "$NEW") || fail "cannot read the data in the new page"
old_n=$(echo "$old_stats" | cut -d' ' -f1); old_hash=$(echo "$old_stats" | cut -d' ' -f4)
new_n=$(echo "$new_stats" | cut -d' ' -f1); new_hash=$(echo "$new_stats" | cut -d' ' -f4)
new_pairs=$(echo "$new_stats" | cut -d' ' -f2)
log "before: $old_n propositions (theory $(echo "$old_stats" | cut -d' ' -f3)); after: $new_n propositions, $new_pairs pairs (theory $thead)"

if [ "$new_hash" = "$old_hash" ]; then
  done_ok CURRENT "page already current with theory $thead; nothing to publish."
fi

if [ $(( new_n * 100 )) -lt $(( old_n * (100 - MAX_DROP_PCT) )) ]; then
  fail "propositions fell from $old_n to $new_n (more than ${MAX_DROP_PCT}%). $ART untouched."
fi

python3 - "$NEW" "$TMP/page.js" <<'PY' || fail "the new page has no script block"
import sys, re
s = open(sys.argv[1], encoding='utf-8').read()
blocks = re.findall(r'<script>(.*?)</script>', s, re.S)
if not blocks:
    sys.exit(1)
open(sys.argv[2], 'w', encoding='utf-8').write('\n;\n'.join(blocks))
PY
if ! js_err=$(node --check "$TMP/page.js" 2>&1); then
  log "$js_err"
  fail "the new page's script does not parse. $ART untouched."
fi

if [ "$DRYRUN" -eq 1 ]; then
  done_ok DRYRUN "DRY RUN: would publish ($old_n -> $new_n propositions, theory $thead). Nothing written."
fi

# --- Replace, commit, waiting out a held index.lock. -------------------------
cp "$NEW" "$ART" || fail "could not write $ART"
msg="Regen Formal tab: theory ${thead}, ${new_n} propositions (automated)"
committed=0
for attempt in 1 2 3 4 5 6; do
  if commit_err=$(git commit -q -m "$msg" -- "$ART" 2>&1); then committed=1; break; fi
  case "$commit_err" in
    *index.lock*) log "git index locked by another process (attempt $attempt/6); waiting 15s"; sleep 15 ;;
    *) git checkout -q HEAD -- "$ART" 2>>"$LOG"; fail "git commit failed: $commit_err" ;;
  esac
done
if [ "$committed" -ne 1 ]; then
  git checkout -q HEAD -- "$ART" 2>>"$LOG"
  fail "git index still locked after 6 attempts (90s). $ART restored from HEAD."
fi

changed=$(git show --name-only --pretty=format: HEAD | grep -v '^$' | sort | tr '\n' ' ')
[ "$changed" = "$ART " ] || fail "commit touched unexpected files -- NOT pushing. Committed: $changed"
log "commit scope OK: $changed"

# --- Level with origin by merge, then push. Never rebase, never force. -------
if ! git pull -q --no-rebase --autostash origin "$DEPLOY_BRANCH" >>"$LOG" 2>&1; then
  fail "could not merge origin/$DEPLOY_BRANCH. Commit is LOCAL and unpushed."
fi
if ! git push -q origin "$DEPLOY_BRANCH" >>"$LOG" 2>&1; then
  fail "push rejected. Commit is LOCAL. NOT force-pushing."
fi
done_ok PUBLISHED "PUBLISHED: $old_n -> $new_n propositions, theory $thead, pushed to origin/$DEPLOY_BRANCH."
