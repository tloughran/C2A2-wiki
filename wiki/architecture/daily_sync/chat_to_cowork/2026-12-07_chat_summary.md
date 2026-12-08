# Chat Summary — 2026-12-07
*Scraped at 08:56 EST Mon Dec 7. Replaces an earlier failed attempt this morning (Chrome browser not selected).*

**Source:** no walk conversation was dated today. The most recent Chat was from yesterday evening: "C2A2explorer live site diagnosis" (4 messages, last at 6:13 PM Dec 6). The only other Dec 6 chat, "Resume ancestry film work" (~20 h ago), is genealogy-film work and was not read. Only that one C2A2 conversation was read, and long lines came back cut off, so some details are partial.

## Key Discussion Points
- Tom asked for a diagnosis of the live C2A2explorer site. The two symptoms turned out to be unrelated:
  - **"Since" slider stops at Sept 28.** The Sociogram data was last rebuilt on 2026-09-28. No scheduled job runs `regen_sociogram.sh` (connectome, metabolism, heartbeat and janitor all have launchd jobs). About 700 vault files from Oct–Dec are missing from the graph. Live Pages matches the repo, so this is not a deploy or cache issue.
  - **Vintage (signals) chart draws no bars.** One card (PROP-2026-10-15-001) has a source date of Oct 1995. That stretched the month axis to 374 months, so each bar works out to a negative width and isn't drawn. Separately, 93 signals with year-only dates ("2025") were being dropped without warning.
- Everything else was healthy: the daily run, heartbeat, metabolism publish and connectome regen all committed Dec 6, and the signal stream is current through Dec 1.

## Planning Notes & Priorities
- Tom said Dispatch was down and he'd **pick this up today (Dec 7) from the Project Mini**.
- He approved: the chart fix, the source_date audit, and scheduling the Sociogram weekly.

## Open Questions
- Whether to add a Sociogram freshness line to the morning health report (the item was cut off; it also asked whether to chase something further).
- The new weekly job has no alarm: if a run fails, only its log shows it.
- File size: the Sociogram is 63 MB, and the first regen adds about ten weeks of files. Watch GitHub's 100 MB limit (the job has a guard for this).

## C2A2-Specific Items
- **Branch pushed to the public repo** (not merged, deploys nothing): `claude/vintage-chart-and-sociogram-schedule`. Compare: https://github.com/tloughran/C2A2-wiki/compare/main...claude/vintage-chart-and-sociogram-schedule
  - Vintage chart: bins by year once the span passes about 10 years, by month otherwise. Year-only dates are now accepted (`prototypes/build_prototype.py`).
  - Weekly Sociogram launchd job: Mondays 03:30, runs `regen_sociogram.sh`, then commits and pushes. Stops and restores the last good page if the regen rejects the build, the newest node date goes backwards, or the file nears 100 MB. Refuses to start if it's switched off or the page has uncommitted changes. Its gates were tested only against a throwaway repo with a stubbed regen, **not on macOS or the real repo**. The plist exists on the branch only and is not installed.
- **source_date audit:** judged trustworthy (real publication dates, not capture-date defaults). The chart will still be dominated by 2026 material.
- Handoff doc in the Chat project: `claude/handoff-live-site-diagnosis-2026-12-06.md`.

## Action Items Mentioned
On the Mini, today:
1. Merge the branch into `main`, run the chart test, push.
2. Run `regen_level2_signals.sh` (or let the daily run do it) and check the vintage chart live.
3. Run `publish_sociogram.sh --dry-run`. Check the log for node count, newest date and size, then run it for real and confirm "Since" now reaches past Sept 28.
4. Install the plist and test it with `launchctl kickstart`.
5. Decide on the Sociogram freshness check in the morning health report.

## Context for Cowork
- Today's Cowork work most likely starts from the handoff above. The wiki folder must be connected, and Desktop Commander is needed to run the shell scripts on the Mini.
- The Chat session ran well past the 30k-token advisory.
- Dispatch was reported down on Dec 6. Its current status was not checked.
