#!/usr/bin/env python3
"""Drive every FAIL path of check_scheduler_health, plus the cron arithmetic.

A guard nobody has watched fail is not a guard. This detector exists because a
previous watchdog returned a clean verdict every morning while three jobs were
broken, so the cases that matter are the ones that must NOT come back OK:

  - a launchd agent with `runs = 0` (the metabolism-publish failure, verbatim)
  - a launchd agent that is in the repo but was never installed
  - an agent that is down after a nonzero exit
  - a task whose cron says it should have fired twice since it last did
  - an artifact whose own recorded generation date is days old while its owning
    task reports a run every morning (the metabolism-regen-daily failure)
  - an artifact that does not date itself at all, or has vanished
  - a cron expression we cannot parse (must fail loud, never match-everything)
  - a failure marker present in the repo (the sync_vault.FAILED that sat
    unread from 2026-08-23 21:01), including a malformed one, which must
    never read as healthy just because its first line did not parse

The cron cases are separate: previous_fires is the arithmetic the whole
did-it-fire verdict rests on, and a matcher that silently matched nothing would
turn every task into a pass.

    python3 scripts/test_check_scheduler_health.py
"""

import json
import os
import sqlite3
import sys
import tempfile
from datetime import datetime, timedelta, timezone
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_scheduler_health as mod  # noqa: E402

FAILURES = []


def expect(name, got, want):
    if got != want:
        FAILURES.append(f"{name}: expected {want!r}, got {got!r}")
        print(f"  FAIL {name}\n         expected {want!r}\n         got      {got!r}")
    else:
        print(f"  ok   {name}")


def iso(dt):
    return dt.astimezone(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S.000Z")


# A fixed "now" so the cron cases cannot drift with the wall clock.
# 2026-08-04 is a Tuesday; 15:00 local. The Sunday before it is 08-02.
NOW_LOCAL = datetime(2026, 8, 4, 15, 0, tzinfo=timezone(timedelta(hours=-4)))
NOW_UTC = NOW_LOCAL.astimezone(timezone.utc)
# The Sunday-20:00 fire immediately before NOW_LOCAL. Used as the mtime of a log
# that proves a runs = 0 job did fire.
LOGGED = datetime(2026, 8, 2, 20, 0, tzinfo=timezone(timedelta(hours=-4)))


RUNS_ZERO = ("\tstate = not running\n\truns = 0\n"
             "\tlast exit code = (never exited)\n")


def task(**kw):
    base = {"id": "t", "enabled": True, "cronExpression": "30 4 * * *"}
    base.update(kw)
    return base


def artifact_file(tmp, payload):
    path = Path(tmp) / "data.json"
    path.write_text(json.dumps(payload))
    return {"owner": "owner", "path": str(path), "field": "_meta.generated",
            "max_age_hours": 25}


def openstory_db(tmp, name, sessions_ago_hours, events):
    """Build a minimal open-story.db with a known session/event shape.

    Only the two columns the assertions actually read are modelled: sessions
    .first_event and events.timestamp. A fuller schema would make the fixture
    look authoritative about things it is not.

    `events` is a list of (hours_ago, count) so a test can state a day's volume
    and a frontier independently -- which is the whole distinction the 10-11
    collapse turned on.
    """
    # Deliberately the REAL clock, not this file's frozen NOW_UTC: both queries
    # ask SQLite for 'now', so a fixture pinned to 2026-08-04 would read as
    # months stale and every row would be red for the wrong reason.
    now = datetime.now(timezone.utc)
    path = Path(tmp) / name
    conn = sqlite3.connect(path)
    conn.execute("CREATE TABLE sessions (session_id TEXT, first_event TEXT)")
    conn.execute("CREATE TABLE events (session_id TEXT, timestamp TEXT)")
    for i, ago in enumerate(sessions_ago_hours):
        stamp = (now - timedelta(hours=ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        conn.execute("INSERT INTO sessions VALUES (?, ?)", (f"s{i}", stamp))
    for ago, count in events:
        stamp = (now - timedelta(hours=ago)).strftime("%Y-%m-%dT%H:%M:%S.000Z")
        conn.executemany("INSERT INTO events VALUES (?, ?)",
                         [("s0", stamp)] * count)
    conn.commit()
    conn.close()
    return str(path)


def spec_named(fragment):
    for spec in mod.DB_ASSERTIONS:
        if fragment in spec["owner"]:
            return spec
    raise AssertionError(f"no DB_ASSERTIONS entry matching {fragment!r} -- the "
                         f"assertion this test exists to protect has been removed")


def db_assertion_cases(tmp):
    """The trickle cases. These are the point of the two live-db assertions.

    Why this matters, and what regression it catches
    ------------------------------------------------
    From 2026-10-11 to 10-17 OpenStory ingest was totally dead -- zero new
    sessions for six days -- while 37-166 events/day kept arriving from two
    already-open session IDs. Every ingest signal in this repo asked "did any
    event arrive?", and the trickle answered yes to all of them simultaneously.
    The outage went unnoticed for twelve days.

    So the trickle fixture below is not an edge case, it is the exact shape of
    the failure. A test that only checked the SQL parses would have passed
    throughout the outage and is worthless. These assert that:

      - both new rows go RED on the trickle, and
      - the old any-event question is still GREEN on that same database.

    That second assertion is the one with teeth. It is what fails if anyone
    moves these back to an any-event frontier (which is what `_meta.t_max_event`
    was, and why that row stayed green through the collapse). If the trickle db
    ever stops being green by the old measure, this fixture no longer reproduces
    the failure and the thresholds are being validated against nothing.
    """
    stale = spec_named("new sessions")
    floor = spec_named("daily volume")

    # The collapse, to scale: newest session 144h old, 166 events in the last day
    # spread over the window, all from one surviving session.
    trickle = openstory_db(tmp, "trickle.db",
                           sessions_ago_hours=[144, 150],
                           events=[(0.5, 80), (6, 50), (18, 36)])

    print("the 2026-10-11 trickle (a total outage that every old signal called "
          "healthy):")
    expect("trickle: new-session staleness is RED",
           mod.verdict_db_assertion(stale, trickle)[0], mod.FAIL)
    expect("trickle: daily volume floor is RED",
           mod.verdict_db_assertion(floor, trickle)[0], mod.FAIL)

    # The teeth. Same db, the question the old signals asked.
    conn = sqlite3.connect(trickle)
    newest_event, event_count = conn.execute(
        "SELECT MAX(timestamp), COUNT(*) FROM events").fetchone()
    conn.close()
    age_h = (datetime.now(timezone.utc) - datetime.strptime(
        newest_event, "%Y-%m-%dT%H:%M:%S.000Z").replace(tzinfo=timezone.utc)
    ).total_seconds() / 3600
    expect("trickle: the OLD any-event question still reads healthy on this same "
           "db (if this breaks, the fixture no longer reproduces the outage)",
           age_h < 25 and event_count > 0, True)

    print("\na healthy day must not be called red (a row that cries wolf stops "
          "being read):")
    healthy = openstory_db(tmp, "healthy.db",
                           sessions_ago_hours=[0.5, 3, 11, 20],
                           events=[(1, 4000), (9, 3000), (20, 1829)])
    expect("healthy: new-session staleness is OK",
           mod.verdict_db_assertion(stale, healthy)[0], mod.OK)
    expect("healthy: daily volume floor is OK",
           mod.verdict_db_assertion(floor, healthy)[0], mod.OK)

    print("\nthe 36h threshold is calibrated, not arbitrary (p99.9 of 4,379 "
          "measured gaps is 21.8h; the smallest real outage was 55.1h):")
    # A long quiet night plus a late start is normal here and must stay green --
    # that is why the limit is not 24h.
    quiet = openstory_db(tmp, "quiet.db", sessions_ago_hours=[30],
                         events=[(1, 5000)])
    expect("a 30h quiet gap is still OK", mod.verdict_db_assertion(stale, quiet)[0],
           mod.OK)
    # Past p99.9 by a wide margin. Anything this old has never been normal.
    gap = openstory_db(tmp, "gap.db", sessions_ago_hours=[40],
                       events=[(1, 5000)])
    expect("a 40h gap is RED", mod.verdict_db_assertion(stale, gap)[0], mod.FAIL)

    print("\nan unmeasurable source must not read as a healthy one:")
    # The failure that started all of this was silence being read as health. A
    # missing db is less information than a red row, not more.
    expect("a missing db is RED, not OK",
           mod.verdict_db_assertion(stale, str(Path(tmp) / "nope.db"))[0], mod.FAIL)
    # An unreadable/garbage db must fail loud rather than throw or pass.
    junk = Path(tmp) / "junk.db"
    junk.write_text("this is not a database")
    expect("a corrupt db is RED, not a traceback",
           mod.verdict_db_assertion(stale, str(junk))[0], mod.FAIL)

    print("\na healthy measurement must still be REPORTED (found in production "
          "2026-10-24):")
    # morning-project-status ran and had to say: "its two live-database checks ran
    # and weren't flagged as warnings or failures, but OK rows aren't written out",
    # so it had no verdict and no volume to give. The status file writes only non-OK
    # lines, so these two were invisible exactly when they were working -- which
    # makes GREEN indistinguishable from THE CHECK DID NOT RUN, the same shape as
    # the bug they were written to kill.
    #
    # These assert the CONTRACT the consumer depends on, not the mechanism: both
    # rows must be marked always_report, and the OK line must still carry its
    # number. Dropping the flag, or shortening the OK line to a bare "OK", fails
    # here.
    for frag in ("new sessions", "daily volume"):
        spec = spec_named(frag)
        expect(f"{frag}: marked always_report", spec.get("always_report"), True)
    healthy2 = openstory_db(tmp, "healthy_report.db",
                            sessions_ago_hours=[1.0],
                            events=[(2, 8829)])
    lvl, line = mod.verdict_db_assertion(spec_named("daily volume"), healthy2)
    expect("a healthy volume row is OK", lvl, mod.OK)
    # The whole point: the number survives into the OK line.
    expect("the OK line carries the measured value", "8,829 events" in line, True)
    expect("the OK line names its bound", "floor 1,000" in line, True)
    lvl, line = mod.verdict_db_assertion(spec_named("new sessions"), healthy2)
    expect("a healthy staleness row is OK", lvl, mod.OK)
    expect("the OK line carries the measured hours", "= 1.0h" in line, True)

    print("\nthe snapshot frontier must be the LANE frontier, not any-event:")
    # _meta.t_max_event advanced all through the collapse; _meta.t_max stopped at
    # it. If this reverts, the snapshot row goes trickle-blind again.
    fields = [s["field"] for s in mod.ARTIFACTS
              if s["owner"].startswith("openstory-ingest")]
    expect("the snapshot ingest row reads _meta.t_max", fields, ["_meta.t_max"])


def main():
    print("cron arithmetic (the did-it-fire verdict rests on this):")
    # Daily 04:30 -- the two most recent fires before Monday 15:00 are today and
    # yesterday. If this drifted, every daily task would look overdue or immortal.
    expect("daily 04:30 previous two",
           mod.previous_fires("30 4 * * *", NOW_LOCAL, 2),
           [datetime(2026, 8, 4, 4, 30), datetime(2026, 8, 3, 4, 30)])
    # Weekly Sunday 03:00 -- yesterday and the Sunday before. Interval arithmetic
    # ("168h") gets this right by luck; a matcher gets it right by construction.
    expect("weekly Sunday 03:00 previous two",
           mod.previous_fires("30 3 * * 0", NOW_LOCAL, 2),
           [datetime(2026, 8, 2, 3, 30), datetime(2026, 7, 26, 3, 30)])
    # Step and list forms both appear in the live registry.
    expect("every 4h step form",
           mod.previous_fires("15 */4 * * *", NOW_LOCAL, 2),
           [datetime(2026, 8, 4, 12, 15), datetime(2026, 8, 4, 8, 15)])
    expect("comma list form",
           mod.previous_fires("15 2,6,10,14,18,22 * * *", NOW_LOCAL, 2),
           [datetime(2026, 8, 4, 14, 15), datetime(2026, 8, 4, 10, 15)])
    # Cron numbers Sunday 0 and 7; Python numbers it 6. Getting this wrong shifts
    # every weekly task by a day.
    expect("dow 7 is the same Sunday as dow 0",
           mod.previous_fires("0 3 * * 7", NOW_LOCAL, 1),
           mod.previous_fires("0 3 * * 0", NOW_LOCAL, 1))
    # Tue, Mon, then back over the weekend to Fri -- 08-01 and 08-02 must not match.
    expect("weekday range 1-5 skips the weekend",
           mod.previous_fires("0 9 * * 1-5", NOW_LOCAL, 3),
           [datetime(2026, 8, 4, 9, 0), datetime(2026, 8, 3, 9, 0),
            datetime(2026, 7, 31, 9, 0)])

    expect("next fire looks forward, not back",
           mod.next_fire("30 6 * * 0", NOW_LOCAL),
           datetime(2026, 8, 9, 6, 30))

    print("\nlaunchd calendar fields -> cron (absent field means every):")
    # com.c2a2.metabolism-publish's actual StartCalendarInterval.
    expect("Weekday/Hour/Minute",
           mod.plist_schedule({"StartCalendarInterval": {
               "Weekday": 0, "Hour": 6, "Minute": 30}}),
           ["30 6 * * 0"])
    expect("a list of intervals becomes a list of crons",
           mod.plist_schedule({"StartCalendarInterval": [
               {"Hour": 6, "Minute": 30}, {"Hour": 18, "Minute": 0}]}),
           ["30 6 * * *", "0 18 * * *"])
    # StartInterval / watch paths / KeepAlive-only: we cannot say when it is due,
    # and saying nothing is what keeps runs = 0 a failure rather than an excuse.
    expect("no calendar interval yields no cron",
           mod.plist_schedule({"StartInterval": 3600}), [])

    print("\nunparseable cron must fail loud, never match everything:")
    for bad in ["30 4 * *", "99 4 * * *", "30 4 * * MON", "*/0 4 * * *"]:
        try:
            mod.cron_matcher(bad)
            expect(f"rejects {bad!r}", "accepted", "ValueError")
        except ValueError:
            expect(f"rejects {bad!r}", "ValueError", "ValueError")
    expect("unparseable cron fails the task, not the run",
           mod.verdict_task(task(cronExpression="30 4 * *"), NOW_LOCAL)[0],
           mod.FAIL)

    print("\nregistry tasks that MUST fail:")
    # The shape we are watching for: fired daily, then stopped.
    expect("missed two daily fires",
           mod.verdict_task(task(lastRunAt=iso(NOW_UTC - timedelta(days=3))),
                            NOW_LOCAL)[0],
           mod.FAIL)
    expect("enabled on a cron but never ran",
           mod.verdict_task(task(lastRunAt=None), NOW_LOCAL)[0],
           mod.FAIL)
    expect("weekly task silent for three weeks",
           mod.verdict_task(task(cronExpression="30 3 * * 0",
                                 lastRunAt=iso(NOW_UTC - timedelta(days=21))),
                            NOW_LOCAL)[0],
           mod.FAIL)

    print("\nregistry tasks that MUST pass (or the report becomes noise):")
    expect("ran this morning",
           mod.verdict_task(task(lastRunAt=iso(NOW_UTC - timedelta(hours=11))),
                            NOW_LOCAL)[0],
           mod.OK)
    # One miss is a sleeping laptop at 04:30. Failing on it would make the daily
    # report cry wolf, and a report that always shows red is not read.
    expect("one missed fire is tolerated",
           mod.verdict_task(task(lastRunAt=iso(NOW_UTC - timedelta(hours=26))),
                            NOW_LOCAL)[0],
           mod.OK)
    expect("disabled task is not overdue",
           mod.verdict_task(task(enabled=False, lastRunAt=iso(
               NOW_UTC - timedelta(days=900))), NOW_LOCAL)[0],
           mod.OK)
    # 2026-09-27: 31 tasks moved to the cloud read as "OK: disabled" for three days.
    expect("a task moved to the cloud is not silently OK",
           mod.verdict_task(task(enabled=False, lastRunAt=iso(NOW_UTC - timedelta(days=3)),
                                 migratedToRemote={"triggerId": "trig_x"},
                                 migratedToRemoteAt="2026-09-24T18:35:05Z"), NOW_LOCAL)[0],
           mod.WARN)
    # Once check_routine_health.py is writing routine_health.md, a moved task IS
    # watched -- 32 standing WARNs a morning would bury the real ones. Only then.
    expect("a moved task is OK while the cloud watcher is fresh",
           mod.verdict_task(task(enabled=False, migratedToRemote={"triggerId": "trig_x"}),
                            NOW_LOCAL, cloud_watched=True)[0],
           mod.OK)
    with tempfile.TemporaryDirectory() as rh:
        os.makedirs(os.path.join(rh, "scheduler"))
        rh_file = os.path.join(rh, mod.ROUTINE_HEALTH_FILE)
        expect("no routine_health.md: cloud watcher NOT fresh",
               mod.routine_health_fresh(NOW_UTC, repo=rh), False)
        for hours, want in ((5, True), (30, False)):
            open(rh_file, "w").write(
                (NOW_UTC - timedelta(hours=hours)).strftime("%Y-%m-%dT%H:%MZ")
                + "  cloud routines: 43 checked\n")
            expect(f"routine_health.md {hours}h old: fresh={want}",
                   mod.routine_health_fresh(NOW_UTC, repo=rh), want)
    expect("one-time task that already fired warns, does not fail",
           mod.verdict_task({"id": "t", "enabled": True,
                             "lastRunAt": iso(NOW_UTC - timedelta(days=90))},
                            NOW_LOCAL)[0],
           mod.WARN)

    print("\nlaunchd agents that MUST fail:")
    expect("runs = 0 (never fired), no context to excuse it",
           mod.parse_launchctl("a", 0, RUNS_ZERO)[0],
           mod.FAIL)
    expect("plist in the repo but not installed",
           mod.parse_launchctl("a", 113, "Could not find service")[0],
           mod.FAIL)
    expect("down after a nonzero exit",
           mod.parse_launchctl("a", 0, "\tstate = not running\n\truns = 4\n"
                                       "\tlast exit code = 1\n")[0],
           mod.FAIL)
    expect("loaded but reports no runs field",
           mod.parse_launchctl("a", 0, "\tstate = not running\n")[0],
           mod.FAIL)
    # A job that HAS had a fire come round since it loaded and still shows runs = 0
    # is the real thing. Sunday 06:30, loaded three weeks ago.
    expect("runs = 0 with fires missed since load",
           mod.parse_launchctl("a", 0, RUNS_ZERO,
                               context={"crons": ["30 6 * * 0"],
                                        "reloaded_at": datetime(2026, 7, 13)},
                               now_local=NOW_LOCAL)[0],
           mod.FAIL)
    # No schedule we can read (StartInterval, watch paths, KeepAlive-only) means we
    # cannot say it is early, so runs = 0 stays a failure rather than an excuse.
    expect("runs = 0 with no readable schedule",
           mod.parse_launchctl("a", 0, RUNS_ZERO,
                               context={"crons": [], "reloaded_at": datetime(2026, 8, 3)},
                               now_local=NOW_LOCAL)[0],
           mod.FAIL)
    # The 2026-09-03 defect, and its falsifier. Three agents carried a never-fired
    # FAIL while their logs held clean fires; the checker asserted "no log exists"
    # without opening one. These four cases pin the fix in BOTH directions -- a
    # patch that simply stopped failing on runs = 0 would pass the first two and
    # fail these last two.
    with tempfile.TemporaryDirectory() as tmp:
        wrote = os.path.join(tmp, "ran.log")
        with open(wrote, "w") as fh:
            fh.write("2026-08-30 20:00:01 generate_weekly_review exit=0\n")
        os.utime(wrote, (LOGGED.timestamp(), LOGGED.timestamp()))
        empty = os.path.join(tmp, "empty.log")
        open(empty, "w").close()
        os.utime(empty, (LOGGED.timestamp(), LOGGED.timestamp()))

        # MUST FAIL: log path declared, but launchd only ever created the file.
        # An empty log is not evidence of a run.
        expect("runs = 0 with an EMPTY log is still never-fired",
               mod.parse_launchctl("a", 0, RUNS_ZERO,
                                   context={"crons": ["0 20 * * 0"],
                                            "reloaded_at": datetime(2026, 7, 13),
                                            "logs": [empty]},
                                   now_local=NOW_LOCAL)[0],
               mod.FAIL)
        # MUST FAIL: the declared log is not on disk at all.
        expect("runs = 0 with a missing log is still never-fired",
               mod.parse_launchctl("a", 0, RUNS_ZERO,
                                   context={"crons": ["0 20 * * 0"],
                                            "reloaded_at": datetime(2026, 7, 13),
                                            "logs": [os.path.join(tmp, "nope.log")]},
                                   now_local=NOW_LOCAL)[0],
               mod.FAIL)

        print("\nthe runs = 0 log evidence (2026-09-03 false-FAIL fix):")
        # MUST PASS: com.tloughran.summa-weekly-review's shape. Sunday 20:00,
        # loaded 07-13, log written on the 08-02 fire -- the most recent one before
        # NOW_LOCAL. The counter says 0; the log says it ran.
        expect("runs = 0 but the log was written on the last fire is OK",
               mod.parse_launchctl("a", 0, RUNS_ZERO,
                                   context={"crons": ["0 20 * * 0"],
                                            "reloaded_at": datetime(2026, 7, 13),
                                            "logs": [wrote]},
                                   now_local=NOW_LOCAL)[0],
               mod.OK)
        # MUST WARN, not pass: same log, but on a DAILY schedule the 08-03 20:00
        # fire came round after that write and left nothing. Proof of life is not
        # proof of the latest run.
        expect("runs = 0, log present but a later fire left no write, warns",
               mod.parse_launchctl("a", 0, RUNS_ZERO,
                                   context={"crons": ["0 20 * * *"],
                                            "reloaded_at": datetime(2026, 7, 13),
                                            "logs": [wrote]},
                                   now_local=NOW_LOCAL)[0],
               mod.WARN)

    print("\nlaunchd agents that MUST fail (continued):")
    # An assertion-agent's UNLISTED exit codes are still faults: 78 is the
    # macl-xattr trap, 2 is the check itself failing to run.
    label = next(iter(mod.VERDICT_EXITS))
    expect("verdict-agent exiting 78 is still a fault",
           mod.parse_launchctl(label, 0, "\tstate = not running\n\truns = 3\n"
                                         "\tlast exit code = 78\n")[0],
           mod.FAIL)

    print("\nlaunchd agents that MUST pass:")
    expect("ran and exited clean",
           mod.parse_launchctl("a", 0, "\tstate = not running\n\truns = 9\n"
                                       "\tlast exit code = 0\n")[0],
           mod.OK)
    # A KeepAlive daemon that is up now has usually exited nonzero on its way
    # here. Failing on that would put openstory permanently in the red.
    expect("running daemon with a nonzero last exit is a restart, not a fault",
           mod.parse_launchctl("a", 0, "\tstate = running\n\truns = 31\n"
                                       "\tlast exit code = 2\n")[0],
           mod.OK)
    # An agent that IS an assertion exits 1 to mean "the thing I check is broken".
    # Calling that an agent fault would leave this permanently red on exactly the
    # days the other watchdog is working.
    # com.c2a2.metabolism-publish, verbatim, on 2026-08-05: Sunday 06:30, reloaded
    # Monday 08-03 when the macl-xattr log fix landed. The last fire (08-02) predates
    # the reload, so runs = 0 is what a healthy job looks like here. Calling it broken
    # would report a fixed job as failing for six more days and teach the reader to
    # skip the line.
    expect("weekly job reloaded after its last fire is early, not broken",
           mod.parse_launchctl("a", 0, RUNS_ZERO,
                               context={"crons": ["30 6 * * 0"],
                                        "reloaded_at": datetime(2026, 8, 3, 13, 37)},
                               now_local=NOW_LOCAL)[0],
           mod.WARN)
    expect("assertion-agent exit 1 is a finding, not a fault",
           mod.parse_launchctl(next(iter(mod.VERDICT_EXITS)), 0,
                               "\tstate = not running\n\truns = 1\n"
                               "\tlast exit code = 1\n")[0],
           mod.WARN)

    print("\nartifacts that MUST fail:")
    with tempfile.TemporaryDirectory() as tmp:
        # metabolism-regen-daily, verbatim: task reported a run every morning,
        # the file said it was generated five days earlier.
        spec = artifact_file(tmp, {"_meta": {"generated": iso(
            NOW_UTC - timedelta(days=5))}})
        expect("artifact five days stale",
               mod.verdict_artifact(spec, NOW_UTC)[0], mod.FAIL)

        # 2026-09-30/10-01, verbatim: the daily run committed on the Mac both days
        # and every local check said OK, while GitHub sat two days behind. The
        # daily_push row reads the newest daily-run commit ON ORIGIN, so that state
        # must go red -- and a fresh push must not.
        push_row = next(a for a in mod.ARTIFACTS
                        if a["path"] == "scheduler/daily_push.json")
        push_file = Path(tmp) / "daily_push.json"
        for label, origin_at, want in (
                ("GitHub two days behind a fresh local commit",
                 iso(NOW_UTC - timedelta(days=2)), mod.FAIL),
                ("no daily-run commit on GitHub at all", None, mod.FAIL),
                ("daily-run commit pushed this morning",
                 iso(NOW_UTC - timedelta(hours=5)), mod.OK)):
            push_file.write_text(json.dumps({
                "checked_at": iso(NOW_UTC), "verdict": "REFUSED",
                "origin_daily_run_at": origin_at}))
            expect(f"daily_push: {label}",
                   mod.verdict_artifact(dict(push_row, path=str(push_file)),
                                        NOW_UTC)[0], want)

        # An artifact with no self-recorded date cannot be checked at all, and
        # must say so rather than falling back to an mtime that git does not keep.
        spec = artifact_file(tmp, {"_meta": {"lanes": 33}})
        expect("artifact does not date itself",
               mod.verdict_artifact(spec, NOW_UTC)[0], mod.FAIL)

        spec = artifact_file(tmp, {"_meta": {"generated": "last Tuesday"}})
        expect("self-recorded date is not a timestamp",
               mod.verdict_artifact(spec, NOW_UTC)[0], mod.FAIL)

        (Path(tmp) / "broken.json").write_text("{not json")
        expect("artifact is unreadable",
               mod.verdict_artifact({"owner": "o", "path": str(Path(tmp) / "broken.json"),
                                     "field": "_meta.generated",
                                     "max_age_hours": 25}, NOW_UTC)[0],
               mod.FAIL)

        expect("artifact is missing",
               mod.verdict_artifact({"owner": "o", "path": str(Path(tmp) / "gone.json"),
                                     "field": "_meta.generated",
                                     "max_age_hours": 25}, NOW_UTC)[0],
               mod.FAIL)

        # A row may carry its own failure_means; the generic wording must still
        # apply to rows that do not, or adding one row rewrites another's message.
        spec = artifact_file(tmp, {"_meta": {"generated": iso(
            NOW_UTC - timedelta(days=5))}})
        spec["failure_means"] = "the source has stopped producing"
        code, line = mod.verdict_artifact(spec, NOW_UTC)
        expect("failure_means reaches the reported line",
               code == mod.FAIL and "the source has stopped producing" in line, True)
        spec.pop("failure_means")
        code, line = mod.verdict_artifact(spec, NOW_UTC)
        expect("rows without failure_means keep the generic wording",
               "may report a run and write nothing" in line, True)

        print("\nartifacts that MUST pass:")
        spec = artifact_file(tmp, {"_meta": {"generated": iso(
            NOW_UTC - timedelta(hours=8))}})
        expect("artifact generated this morning",
               mod.verdict_artifact(spec, NOW_UTC)[0], mod.OK)

    # ---------------------------------------------------------------- lag rows
    # The lag row exists because an AGE row asks the wrong question of a
    # publisher that deliberately no-ops on a quiet source. The case that
    # matters most below is "quiet vault": a six-day-old artifact that is
    # CORRECT, which a max_age_hours row would have called FAIL for six
    # consecutive days. If that case ever goes red, the row has regressed into
    # the age check it was written to replace.
    print("\nlag rows:")
    with tempfile.TemporaryDirectory() as tmp:
        repo = Path(tmp)
        (repo / "wiki" / "traditions" / "levin").mkdir(parents=True)
        art = repo / "wiki" / "prs_3d.html"
        src = repo / "wiki" / "traditions" / "levin" / "prs_triplets.md"

        def local_stamp(dt):
            """The generator writes a naive LOCAL timestamp; mirror that."""
            return dt.astimezone().replace(tzinfo=None).isoformat(timespec="seconds")

        def build(built_at, source_at, body=None):
            stamp = local_stamp(built_at)
            art.write_text(body if body is not None
                           else 'const PRS_BUILD_TS = "%s";' % stamp)
            src.write_text("PRS-01: ...")
            os.utime(src, (source_at.timestamp(), source_at.timestamp()))
            return {"owner": "pub", "path": "wiki/prs_3d.html",
                    "stamp_regex": r'PRS_BUILD_TS\s*=\s*"([^"]+)"',
                    "sources": ["wiki/traditions/*/prs_triplets.md"],
                    "grace_hours": 48}

        spec = build(NOW_UTC - timedelta(days=5), NOW_UTC - timedelta(days=2))
        code, line = mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))
        expect("source 3 days newer than the build is a FAIL", code, mod.FAIL)
        expect("the FAIL names the source that moved",
               "prs_triplets.md" in line, True)

        spec = build(NOW_UTC - timedelta(hours=30), NOW_UTC - timedelta(hours=10))
        expect("20h behind is inside one publish cycle",
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[0], mod.OK)

        # THE case: quiet vault. Artifact six days old, sources older still.
        spec = build(NOW_UTC - timedelta(days=6), NOW_UTC - timedelta(days=10))
        code, line = mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))
        expect("a six-day-old artifact on a QUIET vault is OK", code, mod.OK)
        expect("the OK line says it is current, not that it is fresh",
               "current with its newest source" in line, True)

        spec = build(NOW_UTC - timedelta(days=5), NOW_UTC - timedelta(days=2))
        spec["failure_means"] = "not on the live page"
        expect("failure_means reaches the lag line",
               "not on the live page" in
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[1], True)

        spec = build(NOW_UTC - timedelta(days=1), NOW_UTC - timedelta(days=2),
                     body="<html>no stamp here</html>")
        expect("an artifact with no build stamp cannot be checked",
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[0], mod.FAIL)

        spec = build(NOW_UTC - timedelta(days=1), NOW_UTC - timedelta(days=2),
                     body='const PRS_BUILD_TS = "last Tuesday";')
        expect("a build stamp that is not a timestamp",
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[0], mod.FAIL)

        # A source list matching nothing would pass forever while asserting
        # nothing -- the blindness the whole file exists to end.
        spec = build(NOW_UTC - timedelta(days=1), NOW_UTC - timedelta(days=2))
        spec["sources"] = ["wiki/nothing/*/matches.md"]
        expect("source patterns matching no file must FAIL, not pass",
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[0], mod.FAIL)

        art.unlink()
        spec = {"owner": "pub", "path": "wiki/prs_3d.html",
                "stamp_regex": r'PRS_BUILD_TS\s*=\s*"([^"]+)"',
                "sources": ["wiki/traditions/*/prs_triplets.md"],
                "grace_hours": 48}
        expect("a missing artifact is a FAIL",
               mod.verdict_artifact_lag(spec, NOW_UTC, repo=str(repo))[0], mod.FAIL)

    # Every shipped LAG_ARTIFACTS row must name real source patterns in the real
    # repo. A typo in a glob is silent otherwise: the row goes green forever.
    for row in mod.LAG_ARTIFACTS:
        code, line = mod.verdict_artifact_lag(row, NOW_UTC)
        expect(f"LIVE: {row['path']} lag row is asserting something",
               "asserting nothing" in line, False)

    # Git debris. The previous accumulation (535 stranded tmp_obj files, 07-31..08-13)
    # could not be pinned on any job because nothing reported it and the evidence was
    # deleted before its mtimes were read. Every case below is therefore about what
    # must NOT come back OK -- and about the age floor, which is the only thing
    # separating abandoned debris from a healthy `git add` that is mid-flight.
    print("\ngit debris that must NOT come back OK:")
    with tempfile.TemporaryDirectory() as tmp:
        git_dir = Path(tmp) / ".git"
        (git_dir / "objects" / "ab").mkdir(parents=True)
        (git_dir / "refs" / "heads").mkdir(parents=True)

        def stamp(path, hours_old):
            path.write_text("x")
            when = (NOW_LOCAL - timedelta(hours=hours_old)).timestamp()
            os.utime(path, (when, when))
            return path

        old_obj = stamp(git_dir / "objects" / "ab" / "tmp_obj_aaaa", 30)
        expect("a stranded tmp_obj warns",
               mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[0], mod.WARN)
        # The line is the whole deliverable: without the timestamps this check
        # reports a number nobody can act on.
        expect("the warning carries the debris timestamps",
               "2026-08-03 09:00" in mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[1],
               True)

        stamp(git_dir / "objects" / "tmp_obj_bbbb", 2)
        expect("tmp_obj directly under objects/ is counted too",
               "2 stranded" in mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[1], True)

        lock = stamp(git_dir / "index.lock", 9)
        expect("a stale index.lock fails, outranking the objects",
               mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[0], mod.FAIL)
        expect("the failure still names the stranded objects",
               "stranded tmp_obj" in mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[1],
               True)
        lock.unlink()

        stamp(git_dir / "refs" / "heads" / "main.lock", 9)
        expect("a stale ref lock under refs/ fails",
               mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[0], mod.FAIL)
        (git_dir / "refs" / "heads" / "main.lock").unlink()

        expect("a git directory that is not there fails loudly, never passes",
               mod.verdict_git_debris(str(Path(tmp) / "absent"), NOW_LOCAL)[0], mod.FAIL)

        print("\ngit debris that MUST pass:")
        # A healthy `git add` writes tmp_obj files and renames them in milliseconds.
        # Without this floor the check fires on every concurrent run and stops
        # being read -- the exact fate of the watchdog this script replaced.
        old_obj.unlink()
        (git_dir / "objects" / "tmp_obj_bbbb").unlink()
        stamp(git_dir / "objects" / "ab" / "tmp_obj_live", 0)
        expect("a tmp_obj younger than the age floor is a live write, not debris",
               mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[0], mod.OK)
        stamp(git_dir / "index.lock", 0)
        expect("a lock younger than the age floor is a live git, not a stale lock",
               mod.verdict_git_debris(str(git_dir), NOW_LOCAL)[0], mod.OK)

    expect("git_common_dir resolves this repo to a real directory",
           Path(mod.git_common_dir(mod.REPO) or "/nonexistent").is_dir(), True)
    # A worktree's .git is a FILE pointing elsewhere, and worktrees share one object
    # store -- so debris stranded by a run in any worktree lands in the primary
    # repo's .git. Assuming `repo/.git` were a directory would check the wrong path.
    expect("git_common_dir on a non-repo returns None, rather than a bad guess",
           mod.git_common_dir(tempfile.gettempdir()) in (None,)
           or not Path(mod.git_common_dir(tempfile.gettempdir())).is_dir(), True)

    # -- failure markers ---------------------------------------------------
    # The marker's whole job is to survive being ignored, so every path that
    # could quietly return OK is driven here. A marker that exists but cannot
    # be parsed is still a job saying it died.
    spec = {"owner": "sync", "path": "sync_vault.FAILED"}

    with tempfile.TemporaryDirectory() as tmp:
        level, line = mod.verdict_failure_marker(spec, repo=tmp)
        expect("no marker reads OK", level, mod.OK)
        expect("no-marker line says the run did not fail",
               "did not fail" in line, True)

    with tempfile.TemporaryDirectory() as tmp:
        marker = os.path.join(tmp, "sync_vault.FAILED")
        with open(marker, "w") as fh:
            fh.write("[2026-08-23 21:01:34] git lock still present after 90s\n")
        level, line = mod.verdict_failure_marker(spec, repo=tmp)
        expect("marker present is a FAIL", level, mod.FAIL)
        expect("marker line carries its own stamp, not an mtime",
               "2026-08-23 21:01:34" in line, True)
        expect("marker line carries the writer's message",
               "git lock still present" in line, True)

    with tempfile.TemporaryDirectory() as tmp:
        marker = os.path.join(tmp, "sync_vault.FAILED")
        with open(marker, "w") as fh:
            fh.write("something changed the format\n")
        level, line = mod.verdict_failure_marker(spec, repo=tmp)
        expect("unparsed marker still FAILs", level, mod.FAIL)
        expect("unparsed marker says so", "unparsed" in line, True)

    with tempfile.TemporaryDirectory() as tmp:
        open(os.path.join(tmp, "sync_vault.FAILED"), "w").close()
        level, _ = mod.verdict_failure_marker(spec, repo=tmp)
        expect("empty marker still FAILs", level, mod.FAIL)

    # The shipped roster must actually point at something a producer writes.
    expect("sync_vault.FAILED is on the shipped marker roster",
           any(s["path"] == "sync_vault.FAILED" for s in mod.FAILURE_MARKERS), True)
    # The Formal tab's publisher: a job with a verdict nobody reads is the failure
    # this script exists to end, so both of its rows must be on the shipped rosters.
    expect("formal_site.FAILED is on the shipped marker roster",
           any(s["path"] == "formal_site.FAILED" for s in mod.FAILURE_MARKERS), True)
    expect("scheduler/formal_site.json has a liveness row on checked_at",
           any(s["path"] == "scheduler/formal_site.json" and s["field"] == "checked_at"
               for s in mod.ARTIFACTS), True)

    # The unattended permission mode. Nothing else in this script notices a task
    # that hangs on a prompt: the run commits its work BEFORE it blocks, so
    # lastRunAt looks healthy and the artifact checks stay green while the agent
    # holds its slot for hours. The absent field is the only symptom.
    print("\nunattended permission mode:")
    SPEC = {"id": "t", "note": "n"}
    expect("permissionMode set reads OK",
           mod.verdict_unattended_permissions(
               SPEC, {"t": {"id": "t", "permissionMode": "bypassPermissions"}})[0],
           mod.OK)
    expect("permissionMode absent FAILs",
           mod.verdict_unattended_permissions(SPEC, {"t": {"id": "t"}})[0],
           mod.FAIL)
    expect("permissionMode present but empty FAILs",
           mod.verdict_unattended_permissions(
               SPEC, {"t": {"id": "t", "permissionMode": ""}})[0],
           mod.FAIL)
    # approvedPermissions is NOT a substitute. c282 carried five of them (all Gmail)
    # and still hung on eight other tools. A check that accepted the list would have
    # read green through every one of those stalls.
    expect("approvedPermissions alone does NOT satisfy it",
           mod.verdict_unattended_permissions(
               SPEC, {"t": {"id": "t", "approvedPermissions": [
                   {"toolName": "mcp__x__create_draft"}]}})[0],
           mod.FAIL)
    expect("task missing from the registry FAILs",
           mod.verdict_unattended_permissions(SPEC, {})[0],
           mod.FAIL)
    # And the one that actually protects the machine: run the real specs against the
    # real registry. This is what turns red if the desktop app rewrites the file from
    # a state predating the 2026-09-03 hand edit.
    live_tasks, _ = mod.load_registry_tasks()
    for spec in mod.UNATTENDED_PERMISSION_TASKS:
        expect(f"LIVE: {spec['id']} still carries a permission mode",
               mod.verdict_unattended_permissions(spec, live_tasks)[0],
               mod.OK)

    print()
    with tempfile.TemporaryDirectory() as tmp:
        db_assertion_cases(tmp)

    print("\nEND TO END: what the consumer actually finds in the status file")
    # The unit rows above prove the OK line carries its number. They do NOT prove
    # the WRITER emits it -- and that gap is exactly the production defect: the
    # verdict was computed correctly and then filtered out on the way to disk.
    # This runs the real main() with --quiet (as the 05:45 agent does) and reads the
    # file back the way morning-project-status reads it.
    with tempfile.TemporaryDirectory() as tmp2:
        sf = os.path.join(tmp2, "scheduler_health.md")
        # main() reads sys.argv directly (this file's convention), so drive it the
        # way launchd does rather than changing the production signature for a test.
        saved_argv = sys.argv
        try:
            sys.argv = ["check_scheduler_health.py", "--quiet", "--status-file", sf]
            mod.main()
        finally:
            sys.argv = saved_argv
        written = open(sf).read().splitlines()
        stamp = written[0].split()[0]
        block = [l for l in written if l.startswith(stamp)]
        db_rows = [l for l in block if "live db" in l]
        expect("both live-db rows reach the status file", len(db_rows), 2)
        # The production symptom, asserted directly: an OK row must be present.
        # Under the old filter this list was empty and the consumer had nothing.
        ok_db_rows = [l for l in db_rows if " OK " in l]
        expect("live-db rows appear even when OK", len(ok_db_rows) > 0, True)
        # And they must still carry a number, or the consumer can report a verdict
        # but not a volume -- which was half the complaint.
        import re as _re
        expect("every live-db row written carries a digit",
               all(_re.search(r"\d", l) for l in db_rows), True)
        # --quiet must still suppress the other ~70 OK rows, or the findings drown.
        other_ok = [l for l in block if " OK " in l and "live db" not in l]
        expect("--quiet still hides OTHER OK rows", other_ok, [])
        # The summary line must still be first, since both consumers quote it.
        expect("summary line is still the first line of the block",
               "OK," in written[0] and "FAIL" in written[0], True)

    print("\nthe live roster must be reachable (a check that sees nothing passes "
          "everything):")
    tasks, paths = mod.load_registry_tasks()
    expect("registry sees more than the calling session's one task",
           len(tasks) > 1, True)
    labels, plist_problems = mod.launchd_labels()
    expect("at least one launchd plist in the repo", len(labels) > 0, True)
    # Every calendar-scheduled agent must yield a cron, or not_yet_due() silently
    # loses its ability to tell "early" from "broken" for that job.
    expect("every roster entry carries a context",
           all(isinstance(e, tuple) and "crons" in e[1] for e in labels), True)
    # Every shipped plist must parse. Two did not when this was written, and the
    # roster silently shrinking is exactly how a job stops being watched.
    expect("every shipped plist parses", plist_problems, [])

    print()
    if FAILURES:
        print(f"{len(FAILURES)} FAILED")
        for line in FAILURES:
            print(f"  - {line}")
        return 1
    print("all assertions passed")
    return 0


if __name__ == "__main__":
    sys.exit(main())
