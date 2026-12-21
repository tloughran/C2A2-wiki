#!/usr/bin/env python3
"""Assert that every scheduled job actually fired, and left a dated artifact.

Why this exists
---------------
Four failures in one week shared one shape: a job that reported nothing and was
believed. `com.c2a2.metabolism-publish` had `runs = 0` -- it had never fired, two
Sundays running, and wrote no log precisely because it never started, so "read the
log" found nothing and read as "not yet". `metabolism-regen-daily` reported a run
every morning while its data file sat five days old. A hand-built artifact with no
regen path counted zero for six weeks and every consumer believed the zero.

A watchdog for exactly this already existed -- `scheduler-health-check`, daily at
07:00 -- and caught none of them, because it was blind three ways:

1. It enumerated tasks with `mcp__scheduled-tasks__list_scheduled_tasks`, which
   returns only the *calling session's* registry: **1 task of the 70** on this
   machine. Its daily "all N enabled tasks healthy" was N=1. See memory
   `wiki-agents-run-on-openstory-not-claude-tasks`.
2. It knew nothing about launchd at all, so a `runs = 0` agent was never in scope.
3. Its output check compared file mtimes. Git does not preserve mtimes, so on a
   tracked file that check is blind by construction -- memory
   `mtime-freshness-unsound-for-git-files`. We read the date the artifact records
   about *itself* instead.

All three are code's job, not a model's (Rule 5). The skill now runs this and
reports what it says.

The three questions, and why they are all here
----------------------------------------------
    did it fire?        launchd `runs`, registry `lastRunAt` vs the cron
    did it survive?     launchd `last exit code`
    did it produce?     the artifact's own recorded generation date

They live in one script, behind one launchd agent, on purpose: every silent
failure in this repo has been a job that died with nothing said about it, so a
second agent is a second surface for exactly that. One job, one log, three
verdicts is fewer places to go quiet.

Usage
-----
    python3 scripts/check_scheduler_health.py
    python3 scripts/check_scheduler_health.py --quiet          # failures only
    python3 scripts/check_scheduler_health.py --status-file scheduler/scheduler_health.md

Exit 0 all-clear (WARNs included), 1 if anything FAILed, 2 if the check itself
could not run.
"""

import argparse
import glob
import json
import os
import plistlib
import re
import sqlite3
import subprocess
import sys
import urllib.parse
from datetime import datetime, timedelta, timezone

REPO = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))

REGISTRY_GLOB = os.path.expanduser(
    "~/Library/Application Support/Claude/*/*/*/scheduled-tasks.json"
)

# The launchd roster is the repo's own plists, not whatever happens to be loaded.
# Taking the roster from ~/Library/LaunchAgents would make an agent that was never
# installed invisible -- which is one of the failure modes we are here to catch.
PLIST_DIR = os.path.join(REPO, "scripts", "launchd")

# A task that missed this many consecutive scheduled fires is broken. Two, not one:
# a single miss is a laptop that was asleep at 03:00, which is normal here and not
# worth waking anyone for. Two in a row is not a coincidence.
MISSED_FIRES_ALLOWED = 2

# Artifact assertions. `field` is a dotted path into the JSON; the value must be an
# ISO-8601 timestamp the *producer wrote about itself*. Never an mtime.
#
# max_age_hours is the schedule interval plus slack, so a single missed run is not
# a scream but two are.
# Some agents ARE assertions, and exit nonzero to mean "what I checked is broken",
# not "I am broken". Reading that as an agent fault would put this permanently red
# on exactly the days the other watchdog is doing its job, and a report that is
# always red stops being read. Their finding is already reported through their own
# status files; here it is a WARN pointing at those.
#
# Only the codes listed are treated as verdicts. Anything else -- 2 (the check
# itself could not run), 78 (EX_CONFIG, the macl-xattr trap) -- is still a FAIL.
VERDICT_EXITS = {
    "com.c2a2.scheduled-commit-check": {"1"},
    # 3 = the CCL shell suite is RED (a verdict about the shell, not about the job).
    "com.c2a2.voice-shell-check": {"3"},
    # 3 = the PUBLIC site is not what main holds (a verdict about Pages, not the job).
    "com.c2a2.pages-live-check": {"3"},
}

ARTIFACTS = [
    {
        "owner": "metabolism-regen-daily",
        "path": "wiki/metabolism/metabolism_data.json",
        "field": "_meta.generated",
        "max_age_hours": 25,
        "note": "reported a run every day 07-30..08-04 while this stayed 5 days old",
    },
    {
        # The row above asks whether the FILE was rebuilt. This one asks whether
        # the DATA moved. They are independent, and during 2026-08-15..08-24 the
        # first was green every morning while the second had been frozen for
        # days: the regen ran on time, on a source that had stopped producing.
        # Nothing here could see that, because nothing here read the data.
        "owner": "openstory-ingest (data inside metabolism_data.json)",
        "path": "wiki/metabolism/metabolism_data.json",
        # 2026-10-23: was `_meta.t_max_event`, changed to `_meta.t_max`.
        # t_max_event is an ANY-event frontier, so the two-session trickle that
        # survived the 10-11 collapse (37-166 events/day, zero new sessions) kept
        # it advancing and kept this row green through a total outage. t_max is the
        # LANE frontier and it stopped at 2026-10-11T04:35:12Z -- the collapse, to
        # the second. The trickle cannot move it.
        "field": "_meta.t_max",
        "max_age_hours": 48,
        "failure_means": (
            "the newest OpenStory EVENT IN THE SNAPSHOT is that old. That has TWO "
            "causes and this row cannot tell them apart: the source stopped, or the "
            "snapshot did. Disambiguate before chasing the H-Drive -- if the row "
            "above is also red the FILE is stale and this date is just its frozen "
            "window. The test is one line against the live db: "
            "sqlite3 open-story.db 'select max(timestamp) from events'"
        ),
        "note": "48h chosen from 3150 sessions: p99.9 inter-session gap is 39.9h, and "
                "the only two gaps over 48h since 2026-05-07 were both real outages",
    },
    {
        # `checked_at` is stamped on EVERY fire, no-ops included, so this row asks
        # only "is the job alive". Whether the suite is RED is the marker row
        # voice_shell.FAILED below -- a gated job that correctly no-ops on a quiet
        # tree must not read as stale here (the prs_3d lesson, LAG_ARTIFACTS).
        "owner": "com.c2a2.voice-shell-check",
        "path": "scheduler/voice_shell.json",
        "field": "checked_at",
        "max_age_hours": 25,
        "failure_means": (
            "the daily CCL shell check did not fire, or died before writing its state. "
            "It is a launchd agent (needs real Chrome), so look at "
            "~/Library/Logs/c2a2-voice-shell-check.log, then `launchctl print "
            "gui/$(id -u)/com.c2a2.voice-shell-check`."
        ),
    },
    {
        # Liveness only, like voice_shell.json: `checked_at` is stamped on every
        # fire that could look. Whether the site is wrong is pages_live.FAILED below.
        "owner": "com.c2a2.pages-live-check",
        "path": "scheduler/pages_live.json",
        "field": "checked_at",
        "max_age_hours": 26,
        "failure_means": (
            "nothing has compared the public site with main for that long. Pages ran "
            "19 days stale (2026-10-06..10-25) while every other check was green. Look at "
            "~/Library/Logs/c2a2-pages-live-check.log (exit 2 = GitHub unreachable), then "
            "`launchctl print gui/$(id -u)/com.c2a2.pages-live-check`."
        ),
    },
    {
        # Liveness only: `checked_at` is stamped on every fire, including the days
        # the job finds nothing to publish or holds. Whether the Formal tab is
        # wrong or stuck is formal_site.FAILED below.
        "owner": "com.c2a2.formal-publish",
        "path": "scheduler/formal_site.json",
        "field": "checked_at",
        "max_age_hours": 26,
        "failure_means": (
            "nothing has compared the Formal tab with the theory repository for that "
            "long. The page was hand-built 2026-12-18 and three days later showed the "
            "wrong source lines for Levin. Look at ~/Library/Logs/c2a2-formal-publish.log, "
            "then `launchctl print gui/$(id -u)/com.c2a2.formal-publish`."
        ),
    },
    {
        # The agents tab's telemetry was frozen 06-08..06-26 while the job that builds
        # it reported runs. The feed dates itself.
        "owner": "com.loughran.openstory-feeds-refresh",
        "path": "wiki/agents/openstory/agent_telemetry.json",
        "field": "_meta.generated",
        "max_age_hours": 26,
        "failure_means": (
            "the agents tab is showing telemetry that old. The last line of "
            "wiki/agents/openstory/REFRESH_STATUS.md names the failing step (a stale "
            "OpenStory db, an extractor error, a feed that failed validation); "
            "~/Library/Logs/openstory-feeds-refresh.log has the full output."
        ),
    },
    {
        # The question nothing asked on 2026-09-30/10-01: the daily run committed on
        # the Mac both days, every local check said OK, and GitHub stayed two days
        # behind. This date is read from origin/main itself (the newest "C2A2 daily
        # run" commit there), so a local commit that never left the Mac cannot
        # satisfy it. 30h = one daily cycle plus slack for a late run.
        "owner": "push_daily_run.sh (com.c2a2.scheduled-commit-check)",
        "path": "scheduler/daily_push.json",
        "field": "origin_daily_run_at",
        "max_age_hours": 30,
        "failure_means": (
            "the newest daily-run commit ON GITHUB is that old. Read the `verdict` and "
            "`detail` in scheduler/daily_push.json: REFUSED names the gate that held "
            "the push (a foreign commit ahead of origin, a path outside the allowlist, "
            "broken inline JS, a merge conflict). If the file itself is old, the push "
            "step did not run -- the commit step refused first; see commit_check.md."
        ),
    },
]

# Live-DB assertions. These query open-story.db DIRECTLY rather than the
# metabolism snapshot, and that is the whole point of them: every other ingest
# signal in this repo reads the snapshot, so when the snapshot froze on 2026-10-18
# all of them went stale together and not one could still say whether ingest itself
# was alive. A question about the source has to be asked of the source.
#
# Both ask "is the EXPECTED VOLUME arriving?", not "did anything arrive?". The
# 10-11..10-17 collapse was survived by a trickle from exactly two session IDs,
# which answered yes to every did-anything-arrive check in this repo at once.
OPENSTORY_DB = os.path.expanduser(
    "~/Documents/Non-Claude Projects/OpenStory/data/open-story.db"
)

#
# Both carry `always_report`, which is a deliberate exception to this file's rule
# that only non-OK lines reach the status file and --quiet hides OK rows.
#
# 2026-10-24, found in production: the morning-project-status run reported "its two
# live-database checks ran and weren't flagged as warnings or failures, but OK rows
# aren't written out", so it had no ingest verdict and no volume number to give.
# Today's 09:45Z block held 42 lines and not one OK. The consumer could therefore
# only ever report bad news or nothing, and GREEN was indistinguishable from THE
# CHECK DID NOT RUN.
#
# That is the same shape as the bug these two assertions were written to kill -- a
# signal whose healthy state is silence -- reintroduced in the replacement. The
# other ~70 rows are pass/fail and their silence is genuinely fine; these two exist
# to report a MEASUREMENT ("2,797 events in the last day, newest session 1.6h ago"),
# and a measurement withheld when it is good is not a measurement. So these two
# always print and always append, with their value, whatever the verdict.
#
# Scoped to these two on purpose: making every OK row always-write would bury the
# findings under 70 lines, which is why --quiet exists.
DB_ASSERTIONS = [
    {
        "always_report": True,
        "owner": "openstory-ingest (new sessions, live db)",
        "question": "hours since the newest session was created",
        "sql": "SELECT (julianday('now') - julianday(MAX(first_event))) * 24.0 "
               "FROM sessions WHERE first_event <> '';",
        "unit": "h",
        # From 4,379 measured inter-session gaps since 2026-05-07: p50 0.46h,
        # p95 2.12h, p99 5.42h, p99.9 21.8h, max 111.4h. Only four gaps exceeded
        # 24h, and the three largest (55.1, 73.1, 111.4h) were all real outages.
        # 36h sits above p99.9 and below the smallest true outage, so a quiet night
        # cannot trip it and a real stoppage cannot hide under it.
        "threshold": 36.0,
        "failure_means": (
            "NO NEW SESSION has been created for that long. This is the signal the "
            "2026-10-11 collapse defeated: events kept trickling from two existing "
            "session IDs for six days while zero new sessions were created, so every "
            "any-event check stayed green. New sessions stop appearing when the "
            "watcher has stopped picking up transcripts."
        ),
    },
    {
        "always_report": True,
        "owner": "openstory-ingest (daily volume, live db)",
        "question": "events ingested in the last 24h",
        "sql": "SELECT COUNT(*) FROM events "
               "WHERE timestamp >= datetime('now', '-24 hours');",
        "unit": " events",
        # From 151 pre-collapse days: min 51, p01 223, p05 2,541, p50 8,829. The
        # post-collapse ceiling was 166 events/day. 1,000 is ~6x that ceiling and
        # below p05, so it separates a thin real day from a dead pipeline.
        "floor": 1000,
        "failure_means": (
            "ingest volume has collapsed to a trickle. This is a FLOOR, not a zero "
            "check: the 10-11 outage never reached zero (37-166 events/day), which "
            "is exactly why asking 'did anything arrive' saw nothing wrong."
        ),
    },
]

# Lag assertions. An age limit is the WRONG QUESTION for an artifact whose
# producer deliberately does nothing when there is no work. wiki/prs_3d.html is
# republished only when a vault source is newer than it, so from 2026-09-03 to
# 2026-09-09 it sat six days old while every part of the chain was healthy: the
# daily poll fired, read its gate, and correctly no-opped on a quiet vault. A
# max_age_hours row would have screamed FAIL through all six of those days, and
# a row that cries wolf is not read.
#
# So the question is LAG, not age: is the artifact behind its own inputs? That
# is the same comparison the publisher's gate makes, which is the point -- this
# row asks whether the publisher DID WHAT ITS GATE TOLD IT TO.
#
# stamp_regex reads the date the PRODUCER wrote into the page (the build stamp a
# viewer can see), never the file's mtime. The SOURCES are compared by mtime,
# deliberately, and that is a considered exception to this file's never-an-mtime
# rule: that rule protects the artifact's own production date, which is still
# self-recorded here. Mirroring the gate's own clock is what stops checker and
# publisher disagreeing for reasons that are not defects. A fresh clone restamps
# every source and turns this row red -- loud, and in the safe direction, on a
# tree nobody built on purpose.
LAG_ARTIFACTS = [
    {
        "owner": "com.c2a2.prs-connectome-publish",
        "path": "wiki/prs_3d.html",
        "stamp_regex": r'PRS_BUILD_TS\s*=\s*"([^"]+)"',
        # The publisher's own gate list, verbatim. If one moves, move both.
        "sources": [
            "wiki/traditions/*/prs_triplets.md",
            "wiki/master/prs_triplets.md",
            "wiki/master/cross_program_index.md",
            "wiki/flags/pattern_detector_findings.md",
            "wiki/c2a2-prs-3d/prs_pub_years.json",
            "wiki/c2a2-prs-3d/template_prs_3d.html",
            "wiki/c2a2-prs-3d/scripts/generate_prs_3d.py",
            "wiki/c2a2-prs-3d/scripts/extract_prs_data.py",
            # Added 2026-10-05 with the matching entry in the publisher's gate.
            # It is the sole source of first_seen and had never been watched by
            # either side, so the 89 triplets added 2026-09-24 reached the live
            # page with an empty first_seen and nothing called it out.
            "wiki/architecture/metrics/prs_yield_detail.csv",
        ],
        # The daily run writes the vault ~05:45; the publisher polls 04:30, so
        # morning work legitimately waits ~23h for the next fire. 48h passes that
        # plus ONE missed fire (a laptop asleep at 04:30) and fails on two --
        # MISSED_FIRES_ALLOWED's tolerance applied to the output, not the trigger.
        "grace_hours": 48,
        "failure_means": (
            "new PRS triplets are in the vault but not on the live page. The job "
            "may be firing and no-opping, so read its Gate 2 decision in "
            "~/Library/Logs/c2a2-prs-connectome-publish.log, not merely that it "
            "ran. The publisher logs one of two lines there: \"work found: "
            "<source> is newer than wiki/prs_3d.html (built <stamp>)\" or \"no "
            "source newer than wiki/prs_3d.html's build stamp <stamp> (newest: "
            "<source>). Nothing to regenerate.\""
        ),
    },
]

# Git debris left behind when a git process dies mid-write. Two kinds, one cause:
#
#   .git/objects/**/tmp_obj_*  -- a loose object begun and never renamed into place
#   .git/index.lock, HEAD.lock, refs/**/*.lock -- an index/ref lock never released
#
# 535 stranded tmp_obj files accumulated 2026-07-31..08-13 with nothing reporting
# it, and a stale index.lock is what made commit_daily_run.sh refuse outright on
# 2026-08-11 ("REFUSED: stale git lock present"). Both are invisible until someone
# goes looking, which is the failure mode this whole script exists to end.
#
# This is a repo-wide condition, not any one task's artifact, so it gets its own
# verdict rather than an ARTIFACTS row: it has no owning task and no self-dated
# JSON to read.
#
# mtime is sound here, unlike the artifact checks. These are local writes to a
# live tree that git itself makes and never commits -- there is no clone or
# checkout that could restamp them, and the file's age IS the fact in question.
#
# The age floor exists because a healthy `git add` creates tmp_obj files and
# renames them within milliseconds; flagging those would fire on every concurrent
# run. Anything still sitting an hour later was abandoned.
GIT_DEBRIS_MIN_AGE_HOURS = 1


def git_common_dir(repo):
    """The shared .git directory, resolved through worktrees.

    Worktrees share one object store, so a tmp_obj stranded by a run in any
    worktree lands in the primary repo's .git. Asking git rather than assuming
    `repo/.git` is a directory keeps this correct when run from a worktree,
    where .git is a file pointing elsewhere.
    """
    out = subprocess.run(
        ["git", "-C", repo, "rev-parse", "--git-common-dir"],
        capture_output=True, text=True,
    )
    if out.returncode != 0:
        return None
    path = out.stdout.strip()
    if not path:
        return None
    return path if os.path.isabs(path) else os.path.join(repo, path)


def scan_git_debris(git_dir, now_local, min_age_hours=GIT_DEBRIS_MIN_AGE_HOURS):
    """(stale_tmp_objects, stale_locks) as lists of (path, mtime), oldest first."""
    cutoff = now_local - timedelta(hours=min_age_hours)

    def aged(paths):
        found = []
        for path in paths:
            try:
                mtime = datetime.fromtimestamp(os.path.getmtime(path)).astimezone()
            except OSError:
                continue  # vanished mid-scan: a live git just finished with it
            if mtime <= cutoff:
                found.append((path, mtime))
        return sorted(found, key=lambda pair: pair[1])

    tmp = glob.glob(os.path.join(git_dir, "objects", "**", "tmp_obj_*"), recursive=True)
    locks = (glob.glob(os.path.join(git_dir, "*.lock"))
             + glob.glob(os.path.join(git_dir, "refs", "**", "*.lock"), recursive=True))
    return aged(tmp), aged(locks)


def verdict_git_debris(git_dir, now_local, min_age_hours=GIT_DEBRIS_MIN_AGE_HOURS):
    """FAIL on a stale lock, WARN on stranded objects, OK on a clean store.

    The lock outranks the objects on purpose. Stranded objects waste disk and
    point at a bug; a stale lock actively blocks the next commit, which is a
    thing that has already happened here.

    Both lines carry the oldest and newest timestamps. That is the whole point of
    the check: the previous accumulation could not be pinned on any job because
    the evidence was deleted before anyone read its mtimes. Whoever reads this
    next should be able to name the 05:45 slot, or rule it out.
    """
    if not git_dir or not os.path.isdir(git_dir):
        return (FAIL, f"git debris: no git directory at {git_dir!r} — cannot check")

    tmp, locks = scan_git_debris(git_dir, now_local, min_age_hours)

    def span(items):
        first, last = items[0][1], items[-1][1]
        if first == last:
            return f"at {first:%Y-%m-%d %H:%M}"
        return f"{first:%Y-%m-%d %H:%M} .. {last:%Y-%m-%d %H:%M}"

    if locks:
        names = ", ".join(sorted({os.path.basename(p) for p, _ in locks}))
        line = (f"git debris: {len(locks)} stale lock(s) ({names}), {span(locks)} — "
                f"this blocks the next commit; remove once no git process is live")
        if tmp:
            line += f"; also {len(tmp)} stranded tmp_obj, {span(tmp)}"
        return (FAIL, line)

    if tmp:
        return (WARN, f"git debris: {len(tmp)} stranded tmp_obj file(s), {span(tmp)} — "
                      f"a git process died mid-write; the newest mtime names the slot")

    return (OK, "git debris: no stale tmp_obj or lock files")


# --------------------------------------------------------- failure markers

# A file whose EXISTENCE is the report.
#
# sync_vault.sh writes sync_vault.FAILED on every failure path and rm -f's it
# on a clean run, so the file is present exactly when the last run died. That
# marker sat in the repo root from 21:01 on 2026-08-23 and nothing read it --
# the same defect that let 08-19..08-22 go unpublished.
#
# Every other check in this script is scoped to an artifact that a *running*
# job maintains, so a job that does not run produces nothing to be stale. A
# marker inverts that: the non-event is the subject.
#
# The timestamp is read from the line the writer stamps into the file, never
# from the mtime -- same rule as the artifact checks.
# Tasks that MUST carry an unattended permission mode.
#
# An unattended scheduled run has nobody to answer a permission prompt, so it holds
# until the permission stream closes. c282-wiki-agent-daily-run stalled on eight
# separate days in the 30 to 2026-09-03 -- 08-04 (13.7h), 08-06, 08-09, 08-27 (4.4h),
# 08-28, 08-30, 08-31, 09-03 -- each time on a DIFFERENT tool: WebSearch, TaskUpdate,
# mcp__workspace__bash, Desktop_Commander write_file and start_process, an MCP
# update_draft. Its approvedPermissions list held five Gmail tools and not one of
# them. Worst observed hold: 5.1 days. An allowlist chases tools one at a time and
# never converges, so the task carries permissionMode instead.
#
# This check exists because the registry is written by the Claude desktop app from
# its own in-memory state. The setting was applied by hand on 2026-09-03 while the
# app was running; if the app ever rewrites the file from a state that predates that
# edit, the field vanishes silently and the stalls resume with no other symptom.
UNATTENDED_PERMISSION_TASKS = [
    {
        "id": "c282-wiki-agent-daily-run",
        "note": "set 2026-09-03 after 8 stalls in 30 days on 8 different tools; "
                "the daily run commits its work BEFORE it hangs, so a stall costs "
                "the slot and every step that waits on the run to finish, not data",
    },
]

FAILURE_MARKERS = [
    {
        "owner": "com.c2a2.voice-shell-check",
        "path": "voice_shell.FAILED",
        "note": "written by check_voice_shell.sh when test_voice_shell.cjs ends RED (or dies "
                "without a summary); removed on the next GREEN run. The suite was red and "
                "unread 2026-08-12..09-17 because nothing scheduled ran it.",
    },
    {
        "owner": "com.c2a2.pages-live-check",
        "path": "pages_live.FAILED",
        "note": "written by check_pages_live.py while a Pages deploy is stuck or failed, or "
                "the live explorer.html differs from main past a 2h grace; removed on the next "
                "OK/WARN. Every deploy 2026-10-06..10-25 queued behind one stuck run, unseen.",
    },
    {
        "owner": "com.c2a2.formal-publish",
        "path": "formal_site.FAILED",
        "note": "written by publish_formal.sh when a gate, the build or the push fails, or "
                "when it has HELD for 7 days (theory work unpushed, or the PRS-Formal links "
                "json older than the theory files); removed on the next run that publishes, "
                "finds the page current, or starts a fresh hold.",
    },
    {
        "owner": "com.tloughran.summa-vault-sync",
        "path": "sync_vault.FAILED",
        "note": "written by sync_vault.sh fail_loud(); removed on a clean run",
    },
    {
        "owner": "com.tomloughran.openstory.watchdog",
        "path": "openstory_precondition.FAILED",
        "note": "H-Drive unmounted; written by openstory-watchdog.sh's precondition "
                "gate, cleared when the volume returns. The gate itself is correct "
                "-- restarting into a dangling symlink cannot help -- but it only "
                "ever notified, and 270 notifications 2026-07-24..08-24 bought "
                "nine days of dead ingest",
    },
]

MARKER_STAMP = re.compile(r"^\[(\d{4}-\d{2}-\d{2} \d{2}:\d{2}:\d{2})\]\s*(.*)")


def verdict_failure_marker(spec, repo=None):
    """FAIL while the marker exists, OK when it does not.

    Deliberately no age tolerance, unlike the artifact checks. A marker is not
    data that has gone stale and might still be fine; it is a job stating that
    it died, and it stays true until that job succeeds and clears it. Ageing it
    out would re-create the exact silence it exists to break.
    """
    repo = REPO if repo is None else repo
    rel = spec["path"]
    owner = spec["owner"]
    path = os.path.join(repo, rel)

    if not os.path.exists(path):
        return (OK, f"{owner}: no {rel} — last run did not fail")

    try:
        with open(path) as fh:
            first = fh.readline().strip()
    except OSError as exc:
        return (FAIL, f"{owner}: {rel} present but unreadable ({exc})")

    match = MARKER_STAMP.match(first)
    if match:
        return (FAIL, f"{owner}: FAILED at {match.group(1)} -- {match.group(2)}")
    return (FAIL, f"{owner}: {rel} present, first line unparsed: {first!r}")


# --------------------------------------------------------------------------- cron


def _expand(field, lo, hi):
    """One cron field -> the set of values it matches. Raises on anything unknown.

    Deliberately strict: a cron expression we cannot parse must not silently
    become "matches everything", which would turn every stale task into a pass.
    """
    values = set()
    for part in field.split(","):
        step = 1
        if "/" in part:
            part, _, raw_step = part.partition("/")
            step = int(raw_step)
            if step < 1:
                raise ValueError(f"bad step in {field!r}")
        if part == "*":
            start, end = lo, hi
        elif "-" in part.lstrip("-"):
            raw_start, _, raw_end = part.partition("-")
            start, end = int(raw_start), int(raw_end)
        else:
            start = end = int(part)
        if start < lo or end > hi or start > end:
            raise ValueError(f"out of range in {field!r}")
        values.update(range(start, end + 1, step))
    return values


def cron_matcher(expression):
    """Compile a 5-field cron into a predicate over naive local datetimes."""
    fields = expression.split()
    if len(fields) != 5:
        raise ValueError(f"expected 5 cron fields, got {len(fields)}: {expression!r}")
    minutes = _expand(fields[0], 0, 59)
    hours = _expand(fields[1], 0, 23)
    doms = _expand(fields[2], 1, 31)
    months = _expand(fields[3], 1, 12)
    # Cron accepts both 0 and 7 for Sunday; Python's weekday() calls Sunday 6.
    dows = {d % 7 for d in _expand(fields[4], 0, 7)}

    dom_restricted = fields[2] != "*"
    dow_restricted = fields[4] != "*"

    def matches(when):
        if when.minute not in minutes or when.hour not in hours:
            return False
        if when.month not in months:
            return False
        dom_ok = when.day in doms
        dow_ok = ((when.weekday() + 1) % 7) in dows
        # Standard cron: when BOTH day fields are restricted they are OR'd, not
        # AND'd. None of our expressions do this today, but getting it wrong
        # would make such a task look permanently overdue.
        if dom_restricted and dow_restricted:
            return dom_ok or dow_ok
        return dom_ok and dow_ok

    return matches


def next_fire(expression, now_local, horizon_days=400):
    """The next time this cron will fire, or None past the horizon.

    Used to say WHEN a job that has legitimately not run yet is due. A weekly job
    reloaded on a Monday has not failed by Wednesday; it has not been asked yet.
    """
    matches = cron_matcher(expression)
    cursor = now_local.replace(second=0, microsecond=0, tzinfo=None)
    for _ in range(horizon_days * 24 * 60):
        cursor += timedelta(minutes=1)
        if matches(cursor):
            return cursor
    return None


def previous_fires(expression, now_local, count, horizon_days=45):
    """The `count` most recent times this cron should have fired, newest first.

    Walks back a minute at a time. 45 days of minutes is 65k iterations, which is
    nothing, and it is exactly right for weekly and monthly crons where interval
    arithmetic starts guessing.

    Works in naive wall-clock time, because that is what cron itself schedules on.
    A DST shift inside the window can move a computed fire by an hour; against a
    threshold of two missed fires (a day at minimum) that is noise.
    """
    matches = cron_matcher(expression)
    cursor = now_local.replace(second=0, microsecond=0, tzinfo=None)
    found = []
    for _ in range(horizon_days * 24 * 60):
        cursor -= timedelta(minutes=1)
        if matches(cursor):
            found.append(cursor)
            if len(found) == count:
                break
    return found


# ------------------------------------------------------------------------ verdicts

OK, WARN, FAIL = "OK", "WARN", "FAIL"


ROUTINE_HEALTH_FILE = "scheduler/routine_health.md"
ROUTINE_HEALTH_MAX_AGE_HOURS = 26


def routine_health_fresh(now_utc, repo=REPO):
    """True when check_routine_health.py has written a block in the last 26h.

    That file is where moved-to-cloud tasks are now judged (by their run records).
    Only while it is fresh may this script stop warning about them -- otherwise a
    dead cloud watcher would make 32 tasks silently OK again, the 09-24..09-27
    failure in a new coat.
    """
    try:
        lines = open(os.path.join(repo, ROUTINE_HEALTH_FILE)).read().split("\n")
        stamp = [l for l in lines if l.strip()][-1].split()[0]
        written = datetime.strptime(stamp, "%Y-%m-%dT%H:%MZ").replace(tzinfo=timezone.utc)
    except (OSError, IndexError, ValueError):
        return False
    return (now_utc - written).total_seconds() <= ROUTINE_HEALTH_MAX_AGE_HOURS * 3600


def verdict_task(task, now_local, cloud_watched=False):
    """Did this registry task fire when its cron said it should?"""
    tid = task.get("id", "<no id>")

    # 2026-09-24 the desktop app moved 31 tasks to cloud scheduled tasks ("via
    # sweep"), leaving each a frozen, disabled local entry. For three days this
    # line called all 31 "OK: disabled", so none was watched. Moved is not off:
    # say so, and say where the truth now lives.
    mig = task.get("migratedToRemote")

    # Checked BEFORE the two `mig` branches below, which both return without ever
    # reading `enabled`. That ordering is why this condition was invisible to every
    # run of this script: a migrated task was reported as migrated and nothing more.
    #
    # The 09-24 sweep was supposed to leave each moved task a DISABLED local entry.
    # Nine did not get disabled, so both registrations are live and the task can be
    # dispatched twice -- which is how four lit-search result files were overwritten
    # by a concurrent pass on 2026-10-15.
    #
    # Deliberately does NOT advise disabling the local side on its own: the local
    # entry is the only one this script can see fire, so disabling it blind would
    # silence any task whose cloud twin is not actually running. Confirm the twin
    # first, in the Routines surface or by a second same-day pass in the output.
    if mig and task.get("enabled", False):
        return FAIL, (
            f"{tid}: DOUBLE-REGISTERED -- moved to cloud routine "
            f"{mig.get('triggerId', '?')} ({task.get('migratedToRemoteAt', '?')[:10]}) "
            f"but the local entry is STILL ENABLED on "
            f"{task.get('cronExpression') or 'no cron'}. Both sides can dispatch it, "
            f"and two concurrent passes overwrite each other's output. Confirm the "
            f"cloud trigger fires before disabling the local entry"
        )

    if mig and cloud_watched:
        return OK, (f"{tid}: runs as cloud routine {mig.get('triggerId', '?')}; judged from "
                    f"its run record in {ROUTINE_HEALTH_FILE}")
    if mig:
        return WARN, (f"{tid}: moved to a cloud scheduled task "
                      f"({mig.get('triggerId', '?')}, {task.get('migratedToRemoteAt', '?')[:10]}); "
                      f"the Mac registry can no longer tell whether it fires -- check it there, "
                      f"or by the artifact it produces")
    if not task.get("enabled", False):
        return OK, f"{tid}: disabled"

    cron = task.get("cronExpression")
    last = task.get("lastRunAt")

    if not cron:
        # One-time task. Enabled with no cron and already fired means it never
        # auto-disabled; enabled and never fired is a task waiting on a fireAt we
        # cannot see from here. Neither is broken enough to fail the run.
        if last:
            return WARN, f"{tid}: one-time task still enabled after running {last[:16]}Z"
        return WARN, f"{tid}: enabled, no cron, never run"

    try:
        fires = previous_fires(cron, now_local, MISSED_FIRES_ALLOWED)
    except ValueError as exc:
        return FAIL, f"{tid}: unparseable cron {cron!r} — {exc}"

    if not last:
        return FAIL, f"{tid}: enabled on {cron!r} and has never run"

    ran_local = parse_iso(last).astimezone(now_local.tzinfo)
    if not fires:
        return WARN, f"{tid}: {cron!r} has no fire in the last 45 days"

    oldest_allowed = fires[-1]
    if ran_local.replace(tzinfo=None) >= oldest_allowed:
        return OK, f"{tid}: ran {ran_local:%Y-%m-%d %H:%M}, on schedule for {cron!r}"

    missed = sum(1 for f in fires if ran_local.replace(tzinfo=None) < f)
    hours = (now_local.replace(tzinfo=None) - ran_local.replace(tzinfo=None)).total_seconds() / 3600
    return FAIL, (
        f"{tid}: last ran {ran_local:%Y-%m-%d %H:%M} ({hours:.0f}h ago), "
        f"missed {missed} scheduled fire(s) of {cron!r}"
    )


def plist_schedule(job):
    """A StartCalendarInterval dict (or list of them) as cron expressions.

    launchd's calendar fields are the same five cron fields under different names,
    with "absent" meaning "every". Anything else -- StartInterval, watch paths,
    KeepAlive-only -- returns [], which means "we cannot say when this is due".
    """
    entries = job.get("StartCalendarInterval")
    if entries is None:
        return []
    if isinstance(entries, dict):
        entries = [entries]
    crons = []
    for entry in entries:
        def field(name):
            value = entry.get(name)
            return "*" if value is None else str(value)
        crons.append(" ".join([field("Minute"), field("Hour"),
                               field("Day"), field("Month"), field("Weekday")]))
    return crons


def not_yet_due(context, now_local):
    """(True, next_fire) if no scheduled fire has come round since the job loaded.

    `runs = 0` on a weekly job reloaded four days ago is not the same fact as
    `runs = 0` on a job that has been sitting there for six Sundays, and calling
    both a failure trains the reader to ignore both. This is what tells them apart.

    `reloaded_at` is the plist's mtime, which is a PROXY: launchd does not report
    when a service was bootstrapped. Rewriting a plist is what forces the reload,
    so in practice the two coincide -- but a bootout/bootstrap with no file edit
    would not move it, and would make this say FAIL where WARN was right. The proxy
    errs toward reporting, which is the safe direction.
    """
    reloaded_at, crons = context.get("reloaded_at"), context.get("crons") or []
    if reloaded_at is None or not crons:
        return False, None
    upcoming = []
    for cron in crons:
        try:
            if previous_fires(cron, now_local, 1)[0] > reloaded_at:
                return False, None  # a fire HAS come round since load, and was missed
            upcoming.append(next_fire(cron, now_local))
        except (ValueError, IndexError):
            return False, None
    upcoming = [f for f in upcoming if f]
    return True, min(upcoming) if upcoming else None


def plist_logs(job):
    """The log paths a job declares in its own plist."""
    paths = []
    for key in ("StandardOutPath", "StandardErrorPath"):
        value = job.get(key)
        if value:
            paths.append(os.path.expanduser(value))
    return paths


def newest_log_write(context):
    """(path, mtime) of the most recent non-empty log this job owns, else (None, None).

    2026-09-03: `runs = 0` was reported for com.tloughran.summa-weekly-review,
    com.c2a2.metabolism-publish and com.tomloughran.openstory-version-check, and all
    three had logs showing clean fires on 08-16, 08-23, 08-30 and 08-31. launchd's
    counter is NOT a run record for a calendar job that completed and was unloaded
    from memory. Three of the six FAIL lines on that morning's panel were false, and
    the one real FAIL -- the H-Drive unmounted, stopping OpenStory ingest -- sat
    unactioned for seven days behind them.

    The lesson is narrower than "the counter is wrong": this function exists so the
    checker never again ASSERTS the absence of an artifact it did not try to open.
    An empty log is not evidence of a run -- launchd creates the file when it
    bootstraps the job, before anything writes to it -- so size 0 does not count.
    """
    newest = (None, None)
    for path in context.get("logs") or []:
        try:
            stat = os.stat(path)
        except OSError:
            continue
        if stat.st_size == 0:
            continue
        # Naive local, matching installed_plist's mtime and what previous_fires
        # returns -- this module compares those two directly (see not_yet_due).
        when = datetime.fromtimestamp(stat.st_mtime)
        if newest[1] is None or when > newest[1]:
            newest = (path, when)
    return newest


def parse_launchctl(label, returncode, text, context=None, now_local=None):
    """Turn `launchctl print` output into a verdict.

    Split out from the subprocess call so the failure paths -- never fired, died
    nonzero, not installed -- can be driven in a test without a real launchd.
    """
    context = context or {}
    if returncode != 0:
        return FAIL, f"{label}: not loaded in launchd (plist is in the repo but not installed)"

    def field(name):
        match = re.search(rf"^\s*{re.escape(name)} = (.*)$", text, re.M)
        return match.group(1).strip() if match else None

    runs = field("runs")
    state = field("state")
    exit_code = field("last exit code")

    if runs is None:
        return FAIL, f"{label}: loaded but `launchctl print` reported no `runs` field"

    if runs == "0":
        pending, due = not_yet_due(context, now_local or datetime.now().astimezone())
        if pending:
            when = f", first due {due:%Y-%m-%d %H:%M}" if due else ""
            return WARN, (
                f"{label}: runs = 0, but it was (re)loaded "
                f"{context['reloaded_at']:%Y-%m-%d} and no scheduled fire has come "
                f"round since{when} — not yet proven, not yet broken"
            )
        # Before calling it never-fired, open the log. See newest_log_write.
        log_path, log_at = newest_log_write(context)
        if log_at is not None:
            now = now_local or datetime.now().astimezone()
            missed = None
            for cron in context.get("crons") or []:
                try:
                    last_due = previous_fires(cron, now, 1)[0]
                except (ValueError, IndexError):
                    continue
                if last_due > log_at and (missed is None or last_due > missed):
                    missed = last_due
            if missed is not None:
                return WARN, (
                    f"{label}: runs = 0, but {os.path.basename(log_path)} was written "
                    f"{log_at:%Y-%m-%d %H:%M}, so it HAS fired — the fire due "
                    f"{missed:%Y-%m-%d %H:%M} left no write. Read the log, not the counter."
                )
            return OK, (
                f"{label}: runs = 0, but {os.path.basename(log_path)} was written "
                f"{log_at:%Y-%m-%d %H:%M} — it fired and finished; launchd's counter "
                f"does not survive the unload"
            )
        return FAIL, (
            f"{label}: loaded but has NEVER fired (runs = 0), at least one scheduled "
            f"fire has passed, and its log is absent or empty. It never started."
        )

    # A KeepAlive daemon that is up right now has usually exited nonzero at some
    # point on its way here; that is a restart, not a fault. Only a job that is
    # down AND exited nonzero is currently broken.
    if exit_code not in (None, "0", "(never exited)") and state != "running":
        if exit_code in VERDICT_EXITS.get(label, ()):
            return WARN, (
                f"{label}: exit {exit_code} — it fired and REPORTED A FINDING; "
                f"read its status file, not this line"
            )
        return FAIL, f"{label}: last exit code {exit_code} (runs = {runs}, state = {state})"

    return OK, f"{label}: runs = {runs}, state = {state}, last exit {exit_code}"


def verdict_artifact(spec, now_utc, repo=REPO):
    """Did the producer leave a dated artifact, and is that date recent?"""
    owner, rel = spec["owner"], spec["path"]
    path = rel if os.path.isabs(rel) else os.path.join(repo, rel)

    if not os.path.exists(path):
        return FAIL, f"{owner}: artifact {rel} does not exist"

    try:
        with open(path) as fh:
            data = json.load(fh)
    except (OSError, ValueError) as exc:
        return FAIL, f"{owner}: cannot read {rel}: {exc}"

    node = data
    for key in spec["field"].split("."):
        if not isinstance(node, dict) or key not in node:
            return FAIL, f"{owner}: {rel} has no {spec['field']} — it does not date itself"
        node = node[key]

    try:
        generated = parse_iso(str(node)).astimezone(timezone.utc)
    except ValueError:
        return FAIL, f"{owner}: {rel} {spec['field']} is not a timestamp: {node!r}"

    age_hours = (now_utc - generated).total_seconds() / 3600
    if age_hours > spec["max_age_hours"]:
        means = spec.get("failure_means", "the task may report a run and write nothing")
        return FAIL, (
            f"{owner}: {rel} {spec['field']} is {generated:%Y-%m-%d %H:%M}Z, "
            f"{age_hours / 24:.1f} days ago — {means}"
        )
    return OK, (f"{owner}: {rel} {spec['field']} = {generated:%Y-%m-%d %H:%M}Z "
                f"({age_hours:.0f}h ago)")


def verdict_db_assertion(spec, db_path=OPENSTORY_DB):
    """Ask the live OpenStory db a volume question, not a did-anything question.

    Split from main() so it can be driven in a test against a hand-built db with
    a known shape -- which is the only way to prove a threshold still separates a
    trickle from a healthy day.
    """
    owner = spec["owner"]
    if not os.path.exists(db_path):
        return FAIL, (f"{owner}: live db not found at {db_path} -- ingest cannot be "
                      f"measured at all, which is worse than a red row, not better")
    # Read-only, and a short timeout: this db has a live writer, and a health check
    # must never be the thing that blocks ingest it is supposed to be watching.
    uri = "file:" + urllib.parse.quote(db_path) + "?mode=ro"
    try:
        conn = sqlite3.connect(uri, uri=True, timeout=5)
        try:
            value = conn.execute(spec["sql"]).fetchone()[0]
        finally:
            conn.close()
    except sqlite3.Error as exc:
        return FAIL, f"{owner}: live db query failed -- {exc}"

    if value is None:
        return FAIL, (f"{owner}: {spec['question']} -- query returned no rows. "
                      f"{spec['failure_means']}")

    if "threshold" in spec:
        breached = value > spec["threshold"]
        shown = f"{value:.1f}{spec['unit']}"
        bound = f"limit {spec['threshold']:.0f}{spec['unit']}"
    else:
        breached = value < spec["floor"]
        shown = f"{value:,}{spec['unit']}"
        bound = f"floor {spec['floor']:,}{spec['unit']}"

    if breached:
        return FAIL, (f"{owner}: {spec['question']} = {shown}, past {bound} -- "
                      f"{spec['failure_means']}")
    return OK, f"{owner}: {spec['question']} = {shown}, within {bound}"


def verdict_artifact_lag(spec, now_utc, repo=REPO):
    """Is the artifact BEHIND ITS INPUTS? (Not: is the artifact old?)

    A producer that no-ops on a quiet source is working correctly, and an age
    limit cannot tell that apart from one that has died. Lag can.
    """
    owner, rel = spec["owner"], spec["path"]
    path = rel if os.path.isabs(rel) else os.path.join(repo, rel)

    if not os.path.exists(path):
        return FAIL, f"{owner}: artifact {rel} does not exist"

    try:
        with open(path, encoding="utf-8", errors="replace") as fh:
            text = fh.read()
    except OSError as exc:
        return FAIL, f"{owner}: cannot read {rel}: {exc}"

    match = re.search(spec["stamp_regex"], text)
    if not match:
        return FAIL, (f"{owner}: {rel} carries no build stamp matching "
                      f"{spec['stamp_regex']} -- it does not date itself")
    try:
        built = parse_iso(match.group(1)).astimezone(timezone.utc)
    except ValueError:
        return FAIL, (f"{owner}: {rel} build stamp is not a timestamp: "
                      f"{match.group(1)!r}")

    newest, newest_rel = None, None
    for pattern in spec["sources"]:
        for src in glob.glob(os.path.join(repo, pattern)):
            mtime = datetime.fromtimestamp(os.path.getmtime(src), timezone.utc)
            if newest is None or mtime > newest:
                newest, newest_rel = mtime, os.path.relpath(src, repo)

    # A source list that matches nothing would make this row pass forever while
    # asserting nothing at all -- the exact blindness this file exists to end.
    if newest is None:
        return FAIL, (f"{owner}: none of the {len(spec['sources'])} source pattern(s) "
                      f"for {rel} matched a file -- this row is asserting nothing")

    lag_hours = (newest - built).total_seconds() / 3600
    if lag_hours <= 0:
        return OK, (f"{owner}: {rel} built {built:%Y-%m-%d %H:%M}Z, current with its "
                    f"newest source ({newest_rel}, {newest:%Y-%m-%d %H:%M}Z)")
    if lag_hours > spec["grace_hours"]:
        means = spec.get("failure_means", "the artifact is behind its sources")
        return FAIL, (f"{owner}: {rel} was built {built:%Y-%m-%d %H:%M}Z but "
                      f"{newest_rel} changed {newest:%Y-%m-%d %H:%M}Z, "
                      f"{lag_hours / 24:.1f} days later -- {means}")
    return OK, (f"{owner}: {rel} is {lag_hours:.0f}h behind {newest_rel}, within the "
                f"{spec['grace_hours']}h publish cycle")


# -------------------------------------------------------------------------- inputs


def parse_iso(stamp):
    """Registry and artifact stamps are ISO-8601, with or without a trailing Z."""
    return datetime.fromisoformat(stamp.replace("Z", "+00:00"))


def verdict_unattended_permissions(spec, tasks):
    """Is this task still set to run without waiting on a permission prompt?

    Split from the registry loop so it can be driven in a test with a dict of
    tasks and no real registry on disk.
    """
    task = tasks.get(spec["id"])
    if task is None:
        return FAIL, (
            f"{spec['id']}: not in any registry — it cannot carry a permission mode "
            f"because the task is gone. {spec['note']}"
        )
    mode = task.get("permissionMode")
    if not mode:
        return FAIL, (
            f"{spec['id']}: permissionMode is absent, so an unattended run will HANG "
            f"on the first prompt for an unapproved tool. Re-apply it "
            f"(permissionMode + chromePermissionMode) with the Claude desktop app "
            f"quit, or the app will write the field back out from memory. "
            f"{spec['note']}"
        )
    return OK, f"{spec['id']}: permissionMode = {mode} — an unattended prompt cannot hang it"


def load_registry_tasks():
    """Every scheduled task across every account registry on this machine.

    Reads the JSON directly rather than asking the MCP tool, which only ever
    returns the calling session's own registry -- 1 task of 70. That gap is the
    whole reason the previous watchdog saw nothing.
    """
    paths = sorted(glob.glob(REGISTRY_GLOB))
    by_id = {}
    for path in paths:
        try:
            with open(path) as fh:
                tasks = json.load(fh).get("scheduledTasks", [])
        except (OSError, ValueError) as exc:
            print(f"FAIL  cannot read registry {path}: {exc}", file=sys.stderr)
            raise SystemExit(2)
        for task in tasks:
            tid = task.get("id")
            if not tid:
                continue
            prior = by_id.get(tid)
            if prior is None or (task.get("lastRunAt") or "") > (prior.get("lastRunAt") or ""):
                by_id[tid] = task
    return by_id, paths


def installed_plist(label):
    """mtime of the INSTALLED copy, as the reload proxy. See not_yet_due()."""
    path = os.path.expanduser(f"~/Library/LaunchAgents/{label}.plist")
    try:
        return datetime.fromtimestamp(os.stat(path).st_mtime)
    except OSError:
        return None


def launchd_labels():
    """(labels, problems) for every plist the repo ships, read from the plists.

    A plist we cannot parse becomes a FAIL verdict rather than an exception. Two
    of these were unparseable when this was written -- their XML comments contained
    a literal `--`, which the spec forbids. `plutil -lint` and launchd itself both
    accept it, so nothing had ever complained; any strict XML reader chokes. A
    watchdog that dies on the roster it is meant to check is worse than useless,
    so the unreadable file is reported and the rest of the roster still runs.
    """
    labels, problems = [], []
    for path in sorted(glob.glob(os.path.join(PLIST_DIR, "*.plist"))):
        try:
            with open(path, "rb") as fh:
                job = plistlib.load(fh)
        except Exception as exc:  # plistlib raises ExpatError, not ValueError
            problems.append((FAIL, f"{os.path.basename(path)}: unreadable plist: {exc}"))
            continue
        label = job.get("Label")
        if not label:
            problems.append((FAIL, f"{os.path.basename(path)}: plist has no Label key"))
            continue
        labels.append((label, {"crons": plist_schedule(job),
                               "reloaded_at": installed_plist(label),
                               "logs": plist_logs(job)}))
    return labels, problems


def launchctl_print(label):
    out = subprocess.run(
        ["launchctl", "print", f"gui/{os.getuid()}/{label}"],
        capture_output=True,
        text=True,
    )
    return out.returncode, out.stdout


# ---------------------------------------------------------------------------- main


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--quiet", action="store_true",
                    help="print only WARN and FAIL lines (for cron / morning-health)")
    ap.add_argument("--status-file", metavar="PATH",
                    help="append one timestamped line per non-OK verdict, plus a "
                         "summary; this is what the morning report reads")
    args = ap.parse_args()

    now_utc = datetime.now(timezone.utc)
    now_local = now_utc.astimezone()

    results = []

    tasks, registry_paths = load_registry_tasks()
    if not registry_paths:
        print(f"FAIL  no registry matched {REGISTRY_GLOB}", file=sys.stderr)
        return 2
    cloud_watched = routine_health_fresh(now_utc)
    for _, task in sorted(tasks.items()):
        results.append(verdict_task(task, now_local, cloud_watched))

    labels, plist_problems = launchd_labels()
    if not labels and not plist_problems:
        print(f"FAIL  no plists found in {PLIST_DIR}", file=sys.stderr)
        return 2
    results.extend(plist_problems)
    for label, context in labels:
        results.append(parse_launchctl(label, *launchctl_print(label),
                                       context=context, now_local=now_local))

    for spec in ARTIFACTS:
        results.append(verdict_artifact(spec, now_utc))

    # Asked of the live db, deliberately after the snapshot rows above: when the
    # snapshot is stale those rows go red and cannot say why, and these two are
    # what tell the reader whether the source or the snapshot stopped.
    # always_lines are the rows that must survive --quiet AND reach the status file
    # even when OK, because their value is the information. Identified by position
    # rather than by re-matching the text, so a reworded verdict cannot drop out.
    always_idx = set()
    for spec in DB_ASSERTIONS:
        results.append(verdict_db_assertion(spec))
        if spec.get("always_report"):
            always_idx.add(len(results) - 1)

    for spec in LAG_ARTIFACTS:
        results.append(verdict_artifact_lag(spec, now_utc))

    for spec in UNATTENDED_PERMISSION_TASKS:
        results.append(verdict_unattended_permissions(spec, tasks))

    results.append(verdict_git_debris(git_common_dir(REPO), now_local))

    for spec in FAILURE_MARKERS:
        results.append(verdict_failure_marker(spec))

    counts = {OK: 0, WARN: 0, FAIL: 0}
    for i, (level, line) in enumerate(results):
        counts[level] += 1
        if level != OK or not args.quiet or i in always_idx:
            print(f"{level:<5} {line}")

    summary = (
        f"{len(tasks)} registry task(s) across {len(registry_paths)} file(s), "
        f"{len(labels)} launchd agent(s), {len(ARTIFACTS)} artifact(s), "
        f"{len(DB_ASSERTIONS)} live-db assertion(s), "
        f"{len(LAG_ARTIFACTS)} lag assertion(s), "
        f"{len(UNATTENDED_PERMISSION_TASKS)} permission-mode check(s), "
        f"1 git-debris check, {len(FAILURE_MARKERS)} failure marker(s): "
        f"{counts[OK]} OK, {counts[WARN]} WARN, {counts[FAIL]} FAIL"
    )
    print(summary)

    if args.status_file:
        path = args.status_file
        if not os.path.isabs(path):
            path = os.path.join(REPO, path)
        os.makedirs(os.path.dirname(path), exist_ok=True)
        stamp = now_utc.strftime("%Y-%m-%dT%H:%MZ")
        with open(path, "a") as fh:
            fh.write(f"{stamp}  {summary}\n")
            for i, (level, line) in enumerate(results):
                # always_idx rows are written even when OK: a consumer that can only
                # see failures cannot tell green from "the check never ran", and
                # these two rows exist to hand it a NUMBER. See DB_ASSERTIONS.
                if level != OK or i in always_idx:
                    fh.write(f"{stamp}  {level:<5} {line}\n")

    return 1 if counts[FAIL] else 0


if __name__ == "__main__":
    sys.exit(main())
