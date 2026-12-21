#!/bin/bash
#
# test_publish_formal.sh -- drives publish_formal.sh through its gates against
# throwaway repositories under /tmp. Every refusal and every hold asserts that
# the fake origin did NOT move and that wiki/formal.html is unchanged: the point
# of the job's gates is that a bad day publishes nothing.
#
# The build is a stub (the gates are what is under test, not the page): it
# writes a page shaped like the real one from a small data.json in the fake
# theory repository.
#
# Usage: bash scripts/test_publish_formal.sh

set -u
SELF="$(cd "$(dirname "$0")" && pwd)"
SUT="$SELF/publish_formal.sh"
T=$(mktemp -d /tmp/test_publish_formal.XXXXXX)
PASS=0; FAILS=0

ok()  { PASS=$((PASS+1)); echo "  ok   $1"; }
bad() { FAILS=$((FAILS+1)); echo "  FAIL $1"; }
check() { if [ "$2" = "$3" ]; then ok "$1"; else bad "$1 (got '$2', wanted '$3')"; fi; }

g() { git -C "$1" -c user.name=test -c user.email=test@example.invalid "${@:2}"; }

setup() {
  rm -rf "$T/w" "$T/w.git" "$T/f" "$T/f.git" "$T/lock" "$T/log"
  git init -q --bare -b main "$T/f.git"; git init -q -b main "$T/f"
  mkdir -p "$T/f/prs-formal-links"
  echo 'theory A begin end' > "$T/f/A.thy"; echo 'session X' > "$T/f/ROOT"; echo '# ledger' > "$T/f/RULINGS_LEDGER.md"
  echo '{}' > "$T/f/prs-formal-links/prs_formal_links.json"; echo '{}' > "$T/f/prs-formal-links/trip.json"
  echo '{"props": 20}' > "$T/f/data.json"
  g "$T/f" add -A; g "$T/f" commit -q -m init; g "$T/f" remote add origin "$T/f.git"; g "$T/f" push -q -u origin main

  git init -q --bare -b main "$T/w.git"; git init -q -b main "$T/w"
  mkdir -p "$T/w/wiki" "$T/w/formal"
  cat > "$T/w/formal/build_formal_site.py" <<'PY'
import json, os, subprocess, sys, datetime
F = os.environ['C2A2_FORMAL']
d = json.load(open(os.path.join(F, 'data.json')))
if d.get('fail'):
    print('REFUSED: stub'); sys.exit(1)
head = subprocess.run(['git', '-C', F, 'rev-parse', '--short', 'HEAD'], capture_output=True, text=True).stdout.strip()
D = {'built': datetime.datetime.now().isoformat(), 'head': head, 'bridges': [], 'pairs': [],
     'thinkers': [{'props': [{'id': i} for i in range(d['props'])]}]}
js = 'const D=' + json.dumps(D) + ';\n' + ('function (' if d.get('badjs') else 'var ok=1;')
open(os.environ['C2A2_FORMAL_OUT'], 'w').write('<html><script>\n' + js + '\n</script></html>\n')
print('stub wrote page')
PY
  ( cd "$T/w" && C2A2_FORMAL="$T/f" C2A2_FORMAL_OUT="$T/w/wiki/formal.html" python3 formal/build_formal_site.py >/dev/null )
  printf 'scheduler/\n*.FAILED\n' > "$T/w/.gitignore"
  g "$T/w" add -A; g "$T/w" commit -q -m init; g "$T/w" remote add origin "$T/w.git"; g "$T/w" push -q -u origin main
}

run() {
  OUT=$(C2A2_WIKI_REPO="$T/w" C2A2_FORMAL="$T/f" C2A2_FORMAL_LOCK="$T/lock" C2A2_FORMAL_LOG="$T/log" \
        GIT_AUTHOR_NAME=test GIT_AUTHOR_EMAIL=test@example.invalid GIT_COMMITTER_NAME=test GIT_COMMITTER_EMAIL=test@example.invalid \
        bash "$SUT" "$@" 2>&1); RC=$?
}
origin_head() { git -C "$T/w.git" rev-parse main; }
page_sum() { shasum "$T/w/wiki/formal.html" | cut -d' ' -f1; }
verdict() { python3 -c 'import json,sys;print(json.load(open(sys.argv[1]))["verdict"])' "$T/w/scheduler/formal_site.json" 2>/dev/null || echo none; }
# A theory change that is committed, pushed, and carries a links json at least as new.
theory_change() {
  echo "{\"props\": $1}" > "$T/f/data.json"; echo "theory A begin (* $1 *) end" > "$T/f/A.thy"
  echo "{\"n\": $1}" > "$T/f/prs-formal-links/prs_formal_links.json"
  g "$T/f" add -A; g "$T/f" commit -q -m "change $1"; g "$T/f" push -q origin main
}
unmoved() { check "$1: origin did not move" "$(origin_head)" "$2"; check "$1: page unchanged" "$(page_sum)" "$3"; }

echo "1. nothing changed since the page was built: a no-op, even though the build stamp differs"
setup; o=$(origin_head); p=$(page_sum); run
check "1: exit 0" "$RC" 0; unmoved 1 "$o" "$p"; check "1: verdict CURRENT" "$(verdict)" CURRENT

echo "2. a pushed theory change is published, as exactly one file"
setup; o=$(origin_head); theory_change 22; run
check "2: exit 0" "$RC" 0; check "2: verdict PUBLISHED" "$(verdict)" PUBLISHED
if [ "$(origin_head)" != "$o" ]; then ok "2: origin moved"; else bad "2: origin moved"; fi
check "2: commit holds only the page" "$(git -C "$T/w.git" show --name-only --pretty=format: main | grep -v '^$' | tr '\n' ' ')" "wiki/formal.html "
check "2: origin's page carries the new count" "$(git -C "$T/w.git" show main:wiki/formal.html | grep -o '"id": 21' | head -1)" '"id": 21'

echo "3. theory work committed but NOT pushed is not published (publishing waits for Tom's push)"
setup; o=$(origin_head); p=$(page_sum)
echo '{"props": 25}' > "$T/f/data.json"; echo '{"n": 25}' > "$T/f/prs-formal-links/prs_formal_links.json"
g "$T/f" add -A; g "$T/f" commit -q -m unpushed; run
check "3: exit 0 (a hold is a verdict)" "$RC" 0; check "3: verdict HELD" "$(verdict)" HELD; unmoved 3 "$o" "$p"

echo "4. a theory file newer than the links json would show source at the wrong lines: held"
setup; o=$(origin_head); p=$(page_sum)
sleep 1; echo 'theory A begin (* a new header comment *) end' > "$T/f/A.thy"; echo '{"props": 21}' > "$T/f/data.json"
g "$T/f" add -A; g "$T/f" commit -q -m "theory only"; g "$T/f" push -q origin main; run
check "4: exit 0" "$RC" 0; check "4: verdict HELD" "$(verdict)" HELD; unmoved 4 "$o" "$p"
case "$OUT" in *"links json is older"*) ok "4: says why";; *) bad "4: says why";; esac

echo "5. an uncommitted theory file is someone mid-session: held"
setup; o=$(origin_head); p=$(page_sum); echo 'theory A begin (* editing *) end' > "$T/f/A.thy"; run
check "5: verdict HELD" "$(verdict)" HELD; unmoved 5 "$o" "$p"

echo "6. hand work on the page is never built over"
setup; o=$(origin_head); theory_change 22; echo '<!-- hand edit -->' >> "$T/w/wiki/formal.html"; p=$(page_sum); run
check "6: exit 1" "$RC" 1; unmoved 6 "$o" "$p"

echo "7. off main: refuse"
setup; o=$(origin_head); p=$(page_sum); theory_change 22; g "$T/w" checkout -q -b side; run
check "7: exit 1" "$RC" 1; unmoved 7 "$o" "$p"

echo "8. a build that loses propositions is not published"
setup; o=$(origin_head); p=$(page_sum); theory_change 10; run
check "8: exit 1" "$RC" 1; check "8: verdict FAIL" "$(verdict)" FAIL; unmoved 8 "$o" "$p"

echo "9. a page whose script does not parse is not published (the no-blind-push rule's original failure)"
setup; o=$(origin_head); p=$(page_sum); theory_change 22
echo '{"props": 22, "badjs": true}' > "$T/f/data.json"; g "$T/f" commit -q -am badjs; g "$T/f" push -q origin main; run
check "9: exit 1" "$RC" 1; unmoved 9 "$o" "$p"

echo "10. a build that refuses publishes nothing"
setup; o=$(origin_head); p=$(page_sum); theory_change 22
echo '{"props": 22, "fail": true}' > "$T/f/data.json"; g "$T/f" commit -q -am fail; g "$T/f" push -q origin main; run
check "10: exit 1" "$RC" 1; unmoved 10 "$o" "$p"

echo "11. --dry-run with a real change writes nothing at all"
setup; o=$(origin_head); p=$(page_sum); theory_change 22; run --dry-run
check "11: exit 0" "$RC" 0; unmoved 11 "$o" "$p"; check "11: no status file" "$(verdict)" none
check "11: no local commit" "$(git -C "$T/w" rev-parse HEAD)" "$o"

echo "12. origin moved meanwhile (the heartbeat cron): level by merge, then publish"
setup; theory_change 22
git clone -q "$T/w.git" "$T/other"; echo x > "$T/other/other.txt"; g "$T/other" add -A; g "$T/other" commit -q -m "C2A2 heartbeat"; g "$T/other" push -q origin main; rm -rf "$T/other"
run
check "12: exit 0" "$RC" 0; check "12: verdict PUBLISHED" "$(verdict)" PUBLISHED
check "12: the other commit's file survives on origin" "$(git -C "$T/w.git" show main:other.txt 2>/dev/null)" x
check "12: origin's page carries the new count" "$(git -C "$T/w.git" show main:wiki/formal.html | grep -o '"id": 21' | head -1)" '"id": 21'

echo "13. a failure leaves a marker the health check reads; the next good run clears it"
setup; theory_change 10; run
if [ -s "$T/w/formal_site.FAILED" ]; then ok "13: FAIL wrote the marker"; else bad "13: FAIL wrote the marker"; fi
case "$(cat "$T/w/formal_site.FAILED" 2>/dev/null)" in "["20??-??-??\ ??:??:??"] "*) ok "13: marker carries a stamp the health check parses";; *) bad "13: marker carries a stamp the health check parses";; esac
theory_change 21; run
check "13: then published" "$(verdict)" PUBLISHED
if [ -e "$T/w/formal_site.FAILED" ]; then bad "13: marker cleared"; else ok "13: marker cleared"; fi

echo "14. a hold is quiet at first, and an alarm once it has lasted a week"
setup; echo 'theory A begin (* editing *) end' > "$T/f/A.thy"; run
check "14: verdict HELD" "$(verdict)" HELD
if [ -e "$T/w/formal_site.FAILED" ]; then bad "14: a fresh hold writes no marker"; else ok "14: a fresh hold writes no marker"; fi
python3 - "$T/w/scheduler/formal_site.json" <<'PY'
import json, sys, datetime
p = sys.argv[1]; d = json.load(open(p))
d['held_since'] = (datetime.datetime.now().astimezone() - datetime.timedelta(days=8)).isoformat(timespec='seconds')
json.dump(d, open(p, 'w'))
PY
run
check "14: still HELD, exit 0" "$RC" 0
if [ -s "$T/w/formal_site.FAILED" ]; then ok "14: a hold 8 days old writes the marker"; else bad "14: a hold 8 days old writes the marker"; fi

rm -rf "$T"
echo
echo "passed $PASS, failed $FAILS"
[ "$FAILS" -eq 0 ]
