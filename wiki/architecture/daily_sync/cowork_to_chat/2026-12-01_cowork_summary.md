# Cowork Progress Summary — 2026-12-01 (Tue)
*Generated ~23:45 UTC (18:45 EST) for daily walk Chat context*
*Caveat (cloud copy): session_info tools are not in this run's tool set, so no Cowork transcripts were read. Built from wiki files modified today, run logs, and claude.ai Recents (read via Claude in Chrome). Recents shows **no interactive Cowork task today** (latest task: "C2A2 explorer experiment design", yesterday). Today's interactive work was in **Chat**: "Dispatch retirement inventory", "Dispatch transition to projects", plus off-project chats (cloud chamber ×2, resume template).*
*Local-copy check (18:40 EST): session_info IS available here. The 15 most recent local sessions (today's cycle) are all scheduled tasks (morning walk handoff, chat scrape, project status, scheduler health, Supabase keep-warm, system health, Summa batch/verification, wiki agent daily, Hawkins/Hoffman agent, Agent 16, lit pipeline, self-awareness, evening sync). No interactive Cowork session, which confirms the caveat above. This local firing did not overwrite the file or re-send it to Chat, to avoid a duplicate message (yet another double-fire: cloud + local twins of this task).*
*Browser delivery: **SENT ~23:50 UTC** via Claude in Chrome to "Morning greeting" (https://claude.ai/chat/8cb379c4-fb7f-4187-99b3-efbc41d3b050), condensed (file list omitted). No walk chat today, so it went to the standing chat that holds prior syncs. Input checked by screenshot before sending; delivery confirmed by screenshot (Chat began responding). Built-in browser was not signed in to claude.ai, so Chrome was used.*

## What Was Accomplished Today
- **No interactive Cowork session.** All wiki changes trace to scheduled runs.
- **Local 14a/14b (ran ~04:45 UTC, dated 11-30) extracted yesterday's Codex session from the second-hand summary:** ASSUMPTION-2167..2169, PRESUMPTION-1264..1267, OPEN-308..310. First registrations since 11-23. Flagged: all second-hand; re-check against the transcript if it turns up (it sits outside the account folder session_info lists).
- **Cloud lit pipeline ran (first lock since 11-22):** PRESUMPTION-1264 → MONITOR-730 (Medium); PRESUMPTION-1266 → **REVISE-550 (Medium, AWAITING TOM)**. **SYSTEMIC-RISK flag (Medium):** outside-model review (Codex) only sees Claude-authored text, so "context gaps" (1264) and "shared framing" (1266) are one dependency. Recommendation: any outside-model review gets at least one non-Claude primary input and a named human judge; Claude+Codex agreement counts as one vote. All searches PRELIMINARY (titles only, no fetches).
- **Local lit pipeline skipped again at Step 0** (lock script unreachable; Desktop Commander `start_process` auto-declined).
- **Cloud 14a/14b:** run-status only, 22nd night without transcript access (changelog `2026-12-01_changes.md`).
- **Specialists:** 1 new card, Hawkins PROP-2026-12-01-001 (TBP's Scott Knudstrup on Monty's new attention system; presenter is TBP staff, not Hawkins; description/chapters only). **8 pending** now.
- **Orchestrator:** no decision email, 0 ingested; review page `review/2026-12-01_review.html` + Gmail draft. Second firing verification-only (double-fire persists).
- **Agent 16:** 0 resolved, 5 watching, 5 stale; double-fired again.
- **Chat (not Cowork) — Dispatch retirement inventory, done today:** Sheet "Dispatch retirement — scheduled task inventory" built. 48 recurring cloud tasks: 18 cloud-only, **24 cloud + still-enabled local twin**, 3 local-only (wiki janitor, Summa 2026 daily batch, Supabase keep-warm), 2 unknown (Metabolism regen daily, OpenStory telemetry refresh), 1 off on purpose. Mac 05:45 health check flags 27 tasks enabled both places (the double-fire source). Five prompts still route output through Dispatch: scheduler health check (convert first), connector health weekly, wiki janitor weekly, Summa daily batch, morning project status.
- Other refreshes: Summa vault batch, heartbeat digest, metabolism view, OpenStory telemetry, prs_3d.html.

## Key Decisions Made
- None in the registry (max DECISION-085, unchanged since 10-28).

## New Open Questions
- OPEN-308: canonical tradition roster (CLAUDE.md lists 14; elsewhere "fifteen"). Which file is authoritative?
- OPEN-309: track handoffs/, curriculum/, narration/, provenance/ in git, back them up off the Mini, or both?
- OPEN-310: Claude↔Codex interop folder: wanted? Fold into the handoff-log phase?

## Files Created or Modified
- `architecture/assumptions.md`, `presumptions.md`, `open_questions.md`, `for_lit_search.md`, `changelog/2026-11-30_changes.md` (local pass section), `changelog/2026-12-01_changes.md`, `metrics/2026-11-30_snapshot.md`
- `architecture/lit_search_returns.md`, `monitor_queue.md`, `revision_flags.md`, `lit_search_results/{for,against}/PRESUMPTION-1264,1266_*.md`, `review/lit_pipeline.lock`, `review/2026-12-01_lit-pipeline_lock-not-acquired_run-skipped.md`
- `inbox/proposals/pending/2026-12-01_hawkins_new-attention-system-in-monty.md`, `review/2026-12-01_review.html`, `inbox/PROCESSED_LOG.md`, `master/C2A2_master_wiki.md`, `deferred/watch_list.md`
- `daily_sync/chat_to_cowork/2026-12-01_chat_summary.md`; vault, heartbeat, metabolism, agents/openstory refreshes
- No agent definitions or specs touched.

## Pipeline Status
- Assumptions extracted: max ASSUMPTION-2169 (+3)
- Presumptions surfaced: max PRESUMPTION-1267 (+4)
- Lit search queue: 5 queued (2 literature, 3 [IN-HOUSE]) / 2 searched / 2 dispositioned (DISPOSITION-1158, -1159)
- Deferred items watching: 5 (WATCH-003..007), 5 stale flags
- Validated premises: unchanged (file untouched since 11-01)
- Proposals: 8 pending (Fredrickson, Carroll, Wright ×2, Levin ×2, Friston, Hawkins)

## What's Next
- **Dispatch shutdown starts Dec 7 (watch for the banner):** export both ways; convert the 5 Dispatch-dependent prompts (scheduler health check first); decide the 3 local-only and 2 unknown tasks; disable the 24 local twins to end double-firing.
- **12-03** WATCH-007 · **12-04** WATCH-003/-004 · **12-05** WATCH-005/-006 · **12-06** Sewing Agent run + 15d re-trigger checks.
- Local lit pipeline still blocked on the lock script.

## For Morning Discussion
A. **Dispatch inventory results (the one big piece of work today).** Approve disabling the 24 local twins? That one move should also end the orchestrator / Agent 16 / Chat-scrape double-fires. Keep or rebuild the 3 local-only tasks (wiki janitor, Summa daily batch, Supabase keep-warm) as cloud tasks? What are the 2 unknowns for? Which machine is Dispatch paired with, and has the banner appeared?
B. **REVISE-550 + systemic-risk flag on the Codex plan.** Literature says a second model reading Claude's handoffs isn't an independent check. If the Codex experiment-design task is still live: add one non-Claude primary input and a named human judge? This bears directly on what goes in the handoff bundle.
C. **OPEN-308..310 need you:** canonical roster (14 or 15?); git/backup for the four untracked folders (Chat thinks the Nov 25 backup covers them, unchecked); Claude↔Codex exchange folder (Chat: make it the same mechanism as the handoff log).
D. **Eight pending cards, all description-only**, no decision email since 11-25. New Hawkins card has a presenter caveat (TBP staff). Approve as Speculative, deny, or pull transcripts?
E. **Still undecided:** which phase of the ecosystem plan first (the inventory now exists, so the status page is next?); Film 4 / personhood film ladder; postdoc template vs demo-lab vault; Walk 4 registration.
