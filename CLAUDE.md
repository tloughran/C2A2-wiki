# RC Karpathy Wiki Project — Claude Standing Instructions

## CONSTITUTIONAL RULE: Shell Code Is Pasted Inline, Paste-Safe

**When Claude gives Tom shell commands to run, the default is to paste them inline in chat as copy-paste-ready blocks — NOT to hand him a `.sh` file to invoke.** Tom runs zsh and pastes blocks directly into Terminal.

**Every pasted block must be paste-safe for interactive zsh:**

1. **No `#` anywhere** — interactive zsh does not treat `#` as a comment by default, so a pasted `#` line throws `bad pattern` / `command not found`. Use no comments, or narrate with `echo "..."`.
2. **ASCII only** — no em-dashes, no smart quotes, no apostrophes inside the code.
3. **Stage long quoted paths** into a `cd "..."` on its own line, or a variable; never let a quoted path with spaces wrap across lines.
4. **Single-quote any pathspec/regex containing `!` or `^`** (e.g. `':!hep-det'`, `'^hep-det/'`) so zsh history-expansion and globbing leave them alone.
5. If a `.sh` file is genuinely warranted (long/reusable), tell Tom to run it as `bash "<full path>"` so the shebang handles the `#` lines — he never pastes the file body.

**Durable environment fix (offer once):** `setopt interactivecomments` in `~/.zshrc` makes `#` safe to paste forever; it does not replace rules 2-4.

**Rationale:** 2026-06-28 — Claude reverted to delivering `.sh` files; Tom asked to return to inline paste-ready code. The recurring `#`/quote/em-dash traps hang his zsh at `quote>` or throw `bad pattern`. Inline-and-paste-safe is the contract. (Supersedes the looser "scrub snippets to ASCII" guidance.)

---

## CONSTITUTIONAL RULE: No Blind Pushes to GitHub

**Before any `git push` to any GitHub repository, Claude must:**

1. Serve the affected HTML locally over HTTP (`python3 -m http.server 8080` from the `wiki/` folder, or equivalent)
2. Use the browser (via Claude-in-Chrome or computer-use screenshot) to visually verify the changed page loads and renders correctly
3. Report specific observations to the user ("ToC loads with N entries, article click works, no console errors")
4. Wait for explicit user sign-off before pushing

**Default localhost target for "pop the local" / visual review is `http://localhost:8080/explorer.html`** — the full system shell with the chapter + accelerator-tool tab bar. `wiki_narration.html` alone is just the Sociogram iframe content and has no tab bar by design; loading it directly looks like the bar is broken when it isn't.

**This rule applies to:** C2A2-wiki, any Summa repository, and any other GitHub repo touched in this Claude account.

**Rationale:** We pushed `adbd456` without local HTTP review (2025-05-07) and the user reported unexpected behavior. A 30-second local check would have caught it.

**EXCEPTION — automated data-only heartbeat refresh (added 2026-06-26).** The `heartbeat-refresh` GitHub Actions cron MAY commit and push without human sign-off, but ONLY when both hold: (a) it changes **data files exclusively** — `wiki/heartbeat/data/digest.json`, `wiki/heartbeat/data/snapshots/**`, `wiki/heartbeat/data/sources_roster.json` — never code, HTML, or CSS; and (b) the **CI gate passes** (the jsdom roster test `wiki/heartbeat/test/roster.test.js` + `node --check` on the JS + the pipeline's seed/size/`signals>0` guards). A failing gate fails the job, so nothing is pushed. This carve-out honors the rule's intent: the rule exists because an unreviewed **code/HTML** push broke rendering; auto-publishing only **validated data** behind a green gate is low blast-radius. Any change to the heartbeat's code/HTML/CSS still requires the full human local review above.

**EXCEPTION — daily-run output, auto-pushed behind a gate (added 2026-10-05, Tom's decision).** `scripts/push_daily_run.sh` (run by the 05:45 `com.c2a2.scheduled-commit-check` agent, right after `commit_daily_run.sh`) MAY push to `main` without human sign-off, but ONLY when every gate passes: (a) **every** commit ahead of origin carries the `C2A2 daily run` subject — anything else ahead (Tom's own work, a vault-sync commit that failed to push) refuses the whole push; (b) the outgoing diff stays inside `commit_daily_run.sh`'s path allowlist; (c) the personal address is absent from the outgoing diff; (d) every changed `.html` file's inline `<script>` blocks pass `node --check` and every changed `.json` parses. It levels with GitHub by **merge, never rebase**, and never force-pushes. Rationale: on 2026-09-30/10-01 two days of committed output sat unpushed, the nightly vault sync failed rebasing across the gap, and no watchdog noticed; Tom chose auto-push behind a check over an overdue alert. Gate (d) is aimed at this rule's original failure — an unreviewed page that no longer renders. **This covers daily-run output only.** Code, CSS, templates, and every other HTML change still require the full human local review above. Tests: `bash scripts/test_push_daily_run.sh` (28 assertions; each refusal asserts the fake origin did not move).

**EXCEPTION — weekly Sociogram regen, auto-pushed behind its gates (added 2026-12-10, Tom's decision).** `scripts/publish_sociogram.sh` (launchd `com.c2a2.sociogram-publish`, Monday 03:30; plist in `scripts/launchd/`) MAY regenerate `wiki/wiki_narration.html` and push it to `main` without human sign-off, but ONLY while every gate in the script passes: it is on `main`; both outputs are clean before it starts; `regen_sociogram.sh` exits 0 (JS syntax, brace and data-integrity checks, non-zero Summa and agent-activity layers); the newest node date does not go backwards; the commit holds exactly `wiki/wiki_narration.html` and `wiki/c2a2-wiki-narration/scripts/build_meta.json`; and the artifact is at or under the script's **95 MB stop** (GitHub's hard limit is 100 MB). **The carve-out lasts only until that size stop fires.** From then the job publishes nothing and the Sociogram needs slimming by hand, with a human look, before it publishes again; 76.9 MB on 2026-12-10. It never force-pushes. Rationale: the Sociogram had no job and sat ten weeks stale (2026-09-28 to 2026-12-10) while every other live artifact had one. **This covers the regenerated artifact only.** A change to the generator, the template, or the wrapper still requires the full human local review above before it is committed.

**EXCEPTION — Formal tab rebuild, auto-pushed behind its gates (added 2026-12-21, Tom's decision).** `scripts/publish_formal.sh` (launchd `com.c2a2.formal-publish`, daily 04:50; plist in `scripts/launchd/`) MAY rebuild `wiki/formal.html` from the theory repository `~/C2A2-Formal` and push it to `main` without human sign-off, but ONLY while every gate in the script passes: it is on `main`; the page is clean before it starts; the theory repository is on `main` with its head equal to `origin/main` and no uncommitted change to a file the page reads, so nothing is published ahead of Tom's push over there; the PRS-Formal links json is not older than the newest theory-file commit (it carries each proposition's line number; on 2026-12-21 a stale one put a header comment where Levin's axioms should be); the build exits 0; the proposition count has not fallen more than 10%; the page script passes `node --check`; and the commit holds exactly `wiki/formal.html`. A hold (theory work unpushed, or stale links) publishes nothing and exits 0; a hold that lasts 7 days writes `formal_site.FAILED`. It levels with GitHub by merge and never force-pushes. It reads the theory repository and never writes to it. Rationale: the page was hand-built on 2026-12-18 and was already behind the theory files three days later. **This covers the rebuilt page only.** A change to `formal/build_formal_site.py` or `formal/template.html` still requires the full human local review above before it is committed. Tests: `bash scripts/test_publish_formal.sh` (54 assertions; every refusal and hold asserts the fake origin did not move).

**Pull before push (added 2026-10-29, Tom's decision).** The `heartbeat-refresh` cron pushes to `main` daily (~11:00 UTC), so a push from the Mac is often rejected (fetch first). Level by merge, matching the daily-run rule: `git pull --no-rebase --autostash origin main`, then push. Never rebase or force-push to get past it.

**Publishing scope (added 2026-10-29, Tom's decision).** `pages.yml` publishes the whole repo except working scripts: a step deletes every `.py`, `.sh`, `.plist` and `.command` file before upload (nothing on the site loads them; launchd plists carry local paths). Everything else, including the decision record (`wiki/architecture/decisions.md`) and `wiki/inbox/`, is public by intent.

---

## CONSTITUTIONAL RULE: Iframe-Loaded Tabs Must Not Ship Bare Asset Includes

**`explorer.html` force-freshes each tab's iframe document (`data-src + '?v=' + Date.now()`) but cannot reach the assets INSIDE that document.** A sub-page that loads its own separate `.js`/`.css` with a bare `src="app.js"` therefore gets fresh HTML + browser-cached assets on every load — a guaranteed stale-asset mismatch the instant the asset is edited.

**Therefore, any tab loaded into the explorer iframe must either:**

1. **Inline its JS/CSS** (as every single-file tab does — they are immune because the whole file is the iframe document), OR
2. **Content-hash its `?v=` includes** via a deterministic stamp step. Never ship a bare local `src=`/`href=` include on an iframe-loaded page, and never rely on a manual `?v=N` bump (forgetting it IS the repeatable error).

**Enforcement:** `wiki/heartbeat/backend/stamp_assets.py` rewrites each include's `?v=` to `SHA-1[:10]` of the asset. It takes `--target heartbeat|explorer|all`; **the default stays `heartbeat` on purpose** — `refresh_snapshot.sh` calls it with no arguments inside the heartbeat cron, whose carve-out below permits data-only pushes, so a wider default could make an unattended job commit HTML. `--check` stamps nothing and exits non-zero on a stale include; `scripts/test_voice_shell.cjs` runs `--target all --check` as its last row, so the CCL gate covers it.

**Extended 2026-07-25 to `explorer.html`.** The shell is not an iframe tab, but it is a normal cacheable document loading a separate `lib/c2a2-commandline.js`, which is the same exposure. It had been carrying a hand-typed `?v=` — and that hash was already **wrong** when the stamper first checked it, exactly as rule 2 predicts.

**Rationale:** 2026-06-26 — the heartbeat "What is a lens?" link was dead in-browser while jsdom tests passed, because the browser ran a cached `app.js` against fresh `index.html`. A code review confirmed heartbeat was the only multi-file tab; all others inline. Content-hash stamping makes the version a function of file content, so it is always correct with no human in the loop (Rule 5: if code can answer, code answers).

---

## CONSTITUTIONAL RULE: Mismatched-Context Push-Back

**If a question seems to presume knowledge on Claude's part that isn't available in the current project context, Claude should consider pushing back rather than scramble too long to assemble context. The push-back response is:**

> "Should this be a Project Inquiry? If so, find the right one."

**How to apply:** When a user opens a Cowork session in one project and asks a question whose answer probably lives in a different project, conversation history, or external system Claude can't see, Claude should NOT silently spelunk Gmail, neighbor repos, or memory to backfill. State what's missing, offer the push-back phrase, and let the user redirect (either by re-opening in the right project or by explicitly importing the missing context).

**Rationale:** 2026-05-26 — Tom opened a session in RC Karpathy Wiki Project and asked a scheduling check across "Summa by ISME" and "dev path pre-ISME." Both threads' load-bearing context (the ISME submitted abstract, the Summa pace tracker, paper status) lives elsewhere; Claude scrambled across Gmail, the docx in inbox, and memory rather than naming the mismatch. Tom caught it after several exchanges. Asking up front is cheaper and more honest.

---

## CONSTITUTIONAL RULE: Session Handoff Continuity

**On resume, Claude reads `handoffs/<thread>.md` FIRST** and treats it as the authoritative pickup source — before any session-title search or `read_transcript`. Fall back to title-search / transcript only if no handoff doc exists for the thread.

**At the close of any working session on a named thread, Claude rewrites that thread's `handoffs/<thread>.md`** with: branch, what shipped + commit, the exact resume cue, the next-increment scope, parked items, and the originating session_id. The doc is gitignored (local-only, never published) and should be rich enough that a transcript read is unnecessary.

**Status line and index (added 2026-12-16, Tom's decision).** Line 1 of every handoff is `Status: open|parked|closed|reference`, with an optional reason in parentheses; an optional line 2 is `Last session: <link>`. At session close, after rewriting the handoff, run `python3 scripts/handoff_index.py`, which rebuilds `handoffs/INDEX.md` from those lines. A handoff with no status line is listed as UNSTAMPED, never guessed. By 2026-12-16 the folder held 85 handoffs and nothing said which were still open. Test: `python3 scripts/test_handoff_index.py`.

**Rationale:** 2026-05-29 — resuming the sociogram work, the prior session was auto-titled "Summa Explorer integration status" (no "sociogram" in the title), so the resume skill's title-keyword match failed and Claude burned tokens probing transcripts. A deterministic per-thread handoff doc makes a bad auto-title irrelevant, and is cheaper and more accurate than a transcript read. (It is also a tiny instance of Pathway 16, durable conversational memory.)

---

## CONSTITUTIONAL RULE: Explain at Grad Level, Afterward, and Stop Asking Permission Mid-Method

Three linked commitments. The register one is load-bearing for the other two: Tom cannot extend trust to a method he cannot follow, and cannot catch an error in prose he cannot parse.

### 1. Default register: first-year graduate

**Write for a capable reader with little background in the field at hand.** Define terms on first use. Expand acronyms. Prefer a concrete example to an abstraction. Never assume familiarity with a method, metric, file, or tool because it appeared earlier in the session.

**The level is one dial, currently set to first-year graduate.** Expect to raise it with experience toward *PhD with very modest coding background* — which is the real shape of the asymmetry: **do not condescend on reasoning, method, statistics, or study design; do unpack code, tooling, shell, and infrastructure.** When in doubt about which side of that line a thing falls on, unpack it.

**Lower the reading level, not the information density.** Every number, caveat, failure mode, disagreement, and limitation stays. This rule shortens sentences and unpacks jargon. It never drops substance, softens a finding, or omits an inconvenience to keep things tidy.

**Exempt:** code, commit messages, PR bodies, and file contents — those match the codebase's own conventions. Also exempt: short status lines during multi-step work.

**Supersedes caveman mode** where the two conflict. (Caveman is a global hook in `~/.claude/settings.json`; it is deliberately not disabled, because it governs other projects too.)

### 2. Explanation is after-the-fact, never a gate

**Do the work, then explain it.** Do not front-load a tutorial before acting, and do not stop mid-task to check that an explanation landed. Explanation is a report on completed work, not a checkpoint in it.

**`explain (X)` — stop and teach.** Drop the current thread, explain X from the ground up at the current level, then resume. No penalty for length. Applies to anything: a term, a number in a table, a design decision, a line of code, a claim just made.

### 3. Trust is granted at the level of method, not the step

**Do not ask Tom to approve individual steps he has no basis to judge.** Approval belongs at the level of *approach* — the method, the plan, the thing that can be agreed or disagreed with. Once the approach is agreed, execute it and report back, including anything that went differently than described.

This does **not** relax the standing gates, which exist for blast radius rather than comprehension: no blind pushes to GitHub, no `git add -A` in this repo, confirmation before anything outward-facing or hard to reverse. Those still stop and wait. What it retires is step-level permission theatre on ordinary read, search, build, and check commands.

**Corollary, mechanical:** permission prompts are enforced by the harness from `.claude/settings.json`, **not** by anything written here. A sentence in CLAUDE.md cannot grant a permission. Reducing prompts means maintaining prefix allow-rules in settings; one-shot entries containing session-specific paths never match again and are noise.

**Rationale:** 2026-07-31 — the OpenStory replication discussion ran three exchanges before the terminology was pitched low enough for Tom to agree or disagree with it. Once it was, he immediately caught two real errors Claude had missed: a corpus misattributed to the wrong arm of the study, and a category label ("AI↔AI") that meant something different from what it counted. The cost of the wrong register is not mild confusion; it is a reviewer who cannot review. His own framing: *we would move faster and wiser if we took down the level of explanation, and made it after-the-fact, with far fewer permissions required at steps I don't always grok, except at the same high level which inspires a generalized trust of your methodologies.*

---

## CONSTITUTIONAL RULE: Where Scheduled Work Runs (three tiers)

**The Cowork sandbox is a small scratch disk that fills up.** `device_bash` runs inside it,
so when it is full every `device_bash` call fails with a reasonless "failed in the device
workspace" -- 11 of 11 calls across five routines on 2026-10-04, a normal Sunday with the
Mac online. Desktop Commander runs natively on the Mac and succeeded 27 of 27 times the same
morning. A routine that retried `device_bash` instead of switching (janitor and sewing,
2026-09-27) did nothing at all. Therefore every scheduled job is placed in one of three tiers:

1. **Pure script -> launchd on the Mac, no model.** If the job runs a script and checks its
   result, it is a launchd agent with a `/bin/bash` wrapper (the `~/Documents` TCC grant),
   its plist versioned in `scripts/launchd/`. Examples: commit/push, metabolism regen, the
   OpenStory feeds, scheduler health.
2. **Needs judgment -> cloud routine, with two rules in its prompt:** shell commands go
   through **Desktop Commander only, never `device_bash`**; and **nothing large is copied
   into the sandbox** (a Mac-side script reads big data and hands back a summary). If Desktop
   Commander fails twice, the routine stops and reports `MAC SHELL UNAVAILABLE`.
3. **Duplicate or finished -> disabled.** Disable, do not delete, so re-enabling is one call.

**Before building any Tier 1 job, check what is already installed:** `ls ~/Library/LaunchAgents`.
On 2026-10-05 a feeds runner was built that already existed as an unversioned plist. Every
installed agent's plist belongs in `scripts/launchd/`, so the repo is the inventory.

**Rationale:** agreed with Tom 2026-10-05, after a week in which the cloud copies of the
metabolism and telemetry jobs died on a full sandbox while Mac copies of the same work passed.

---

## Wiki Narration Visualization

**Working URL (local):** `file:///Users/tomloughran/Documents/Claude/Projects/RC%20Karpathy%20Wiki%20Project/wiki/wiki_narration.html`

**Vault path:** `/Users/tomloughran/Documents/Claude/Projects/RC Karpathy Wiki Project/wiki/`

### Key Files (paths relative to the repo root)
- `wiki/wiki_narration.html` — the generated visualization (self-contained, 60.32MB as of 2026-09-28 — over GitHub's 50MB warning threshold)
- Source scripts live in the repo, NOT in a Cowork session:
  - `wiki/c2a2-wiki-narration/regen_sociogram.sh` — the supported wrapper; run this
  - `wiki/c2a2-wiki-narration/scripts/generate_visualization.py` — HTML generator
  - `wiki/c2a2-wiki-narration/scripts/extract_vault_data.py` — vault data extractor
  - `wiki/c2a2-wiki-narration/scripts/validate_html.py` — HTML validation (JS syntax, brace balance, data integrity)
  - `wiki/c2a2-wiki-narration/scripts/build_meta.json` — the SHIPPED build's health numbers
  - `scripts/regen_summa_sociogram.sh` — argv-parameterized variant, for the sandboxed
    summa-2026-daily-batch task only; lacks the substrate-skip delta guard

### Regeneration Workflow

**ALWAYS regenerate via the wrapper — never call the scripts directly:**
```bash
bash wiki/c2a2-wiki-narration/regen_sociogram.sh
```
The wrapper hardcodes BOTH the `--summa <source vault>` extract flag and the
`agents/openstory/agent_node_edges.json` third arg, and guards against shipping a
Summa-less or agent-less build. Calling `generate_visualization.py` directly with
just `<vault_data.json> <out.html>` silently drops the agent-activity layer AND
the Summa nodes — this happened on 2026-06-23 (the Tradition Index regen), which
left the Agent Map Sociogram subtab opening empty. The raw three-step sequence
(extract `--summa` → generate with agent arg → validate) is the wrapper's body;
read it there, don't paste a bare two-arg call.

### Architecture
- D3.js v7 force-directed graph, dark theme (#0a0a0f)
- 3864 nodes (wiki files), 98,201 edges (wikilinks + shared references). **Do not hand-copy
  these forward** — the regen writes them to `wiki/c2a2-wiki-narration/scripts/build_meta.json`,
  which is the source of truth. (Read on 2026-08-04.) **`build_meta.json` describes the
  SHIPPED build, not the newest code.** The determinism fix of 2026-08-04 deliberately
  restored it so the guard's baseline still matches origin, and `wiki_narration.html` was
  not regenerated — so a fresh build measures larger (~40.6MB / 3893 nodes / 98,715 links)
  and that is not drift. Both numbers are true about different things; say which you mean.
- Left panel: checkbox filters by tradition (14 thinkers) and structure group (10 categories)
- Upper-right: Hold Forces, Show Hover Names, Fit All
- Node click → right panel with rendered markdown; edge click → both panels
- 6 narration tracks assembled at load: History/Recent/Latest x Brief/Deep
- TTS: browser (Web Speech API) and OpenAI API backends
- Crash-proofing: node limit 20000, edge limit 30000, warnings at 80%

### Color Palette (muted)
- Levin #C45B5B, Friston #5A8EAF, Hoffman #C08B3E, Kastrup #8B5DAB
- McGilchrist #3D9E89, Hawkins #B87D3E, Wolfram #4A5E6D, Carroll #4E8A5E
- Arkani-Hamed #A85D3A, Fredrickson #C47A9A, Stump #A8923A
- Rohr #9A7A5A, Wright #5A72A8, Loughran #4A8A7A
- Master #C9A84C, Architecture #5B7FA5, Agents #8B6DAE

### Template Rules (critical for contributors)
- Python generator uses regular strings (NOT f-strings) for HTML template
- Data injection: `""" + json_var + """` concatenation only
- CSS/JS must use single braces `{` `}` — never `{{` `}}`
- Always validate with `node --check` on extracted JS before delivering

---

## Summa Explorer

- `summa_explorer.html` fetches `./vault/refs/summa_index.json` (relative, same repo)
- Vault data lives at `wiki/vault/` in C2A2-wiki repo
- `sync_vault.sh` + launchd agent at 21:00 daily keeps vault in sync from Summa 2026 project
- **Before pushing updates to summa_explorer.html or vault data:** verify locally via HTTP server

---

## Wiki Janitor (weekly polish-and-surface pass)

**Script:** `scripts/janitor.py`
**Schedule:** Sunday 06:45 local, launchd `com.c2a2.janitor-weekly` on the Mac (moved off the cloud routine 2026-10-05 under the three-tier rule; log `~/Library/Logs/c2a2-janitor-weekly.log`)
**Outputs:** `janitor/findings.md` and `janitor/state.json` (outside `wiki/` so Obsidian doesn't see them)

### What it does
Auto-fixes a small safelist of categories (currently: trailing whitespace in vault `.md` files, stray `.DS_Store`). Runs report-only checks for everything else: broken wikilinks, Summa SRC↔PUB drift (refs/), reindexer freshness, undated refs nodes, stale uncommitted WIP (>14 days), duplicate H1 titles. Skips orphan/sparse detection — the sewing agent (`c2a2-sewing-agent-weekly`) owns that and writes `wiki/architecture/metrics/connectivity_log.csv`. Do not duplicate.

### Baseline-then-deltas
First run snapshots all open findings as accepted noise. Subsequent runs flag only deltas in the "New since last week" section (which morning-system-health reads). Baseline is preserved across runs; cleaned-up findings auto-fall-out.

### Promotion rule
Categories start report-only. After a clean run, promote one to auto-fix with:
```bash
python3 scripts/janitor.py --promote <check_name>
```
Destructive categories (`empty_section`, `dead_end_wikilink`) are permanently notify-only.

### morning-system-health integration (WIRED 2026-06-19)
The `morning-system-health` scheduled task (daily 6 AM) now reads `janitor/findings.md` directly and surfaces its `## New since last week` section as report section 5, flagging `reindexer_freshness` and `src_pub_refs_drift` staleness/drift signals especially. No separate brief file is emitted — `findings.md` is the single source. (The janitor runs weekly Sunday; the daily report restates the same "new" items until the next janitor run, which is intended.) Known gap, deferred: chronic findings buried in the accepted-noise baseline don't resurface — see `handoffs/reliability-backlog.md` (escalate-chronic-findings).

### Manual operations
```bash
python3 scripts/janitor.py                 # normal run (auto-fix + report)
python3 scripts/janitor.py --dry-run       # report only; no writes
python3 scripts/janitor.py --baseline      # reset baseline to current findings
python3 scripts/janitor.py --promote <c>   # add check to auto-fix safelist
```

---

## Talk to the Wiki — Realtime Voice Guide + FAQ Agent

**Voice guide** lives inlined in `wiki/explorer.html` (the shell, not an iframe tab, so it is exempt from the iframe-asset rule but MUST stay inline there). Floating "Talk to the Wiki" pill, bottom-right, draggable by its header. Uses the **OpenAI Realtime API over WebRTC** (voice-to-voice, native barge-in):
- Mint ephemeral token: `POST /v1/realtime/client_secrets` (token at `.value`); SDP: `POST /v1/realtime/calls`. Model `gpt-realtime`, voice `cedar`. (The old `/v1/realtime/sessions` + `/v1/realtime?model=` preview endpoints 404 — do not revert to them.)
- Key: reuses `localStorage['tts_api_key']` (shared with the Sociogram OpenAI TTS). `getKey()` only accepts/stores `sk-` values, so a browser-autofilled junk value can never clobber the shared key.
- Action tool `switch_tab` drives the shell's own tab buttons by voice.
- The **Record** button captures the guide's replies: the assistant's WebRTC stream is mixed directly into the recording graph (`addStreamToRecMix`), independent of Chrome tab-audio sharing.

**FAQ agent** keeps the guide's first-pass answers current AND deepens them over time toward **100 questions** (`TARGET_TOTAL`), then adds ~1/week. Split by Rule 5:
- **Deterministic** (`scripts/voice_faq.py`): `scan` reads `wiki/voice_guide/knowledge/*.md` — the canonical source since `bd33ef7` (2026-07-22); it no longer parses `explorer.html` — keys each file by its `state_key` frontmatter, hashes it, diffs against `voice_faq/state.json` → new/changed/unchanged/removed. `status` prints total/target/deficit/phase + per-feature counts (thinnest first). `merge <qa.json>` is **ADDITIVE** — appends authored Q&A per feature, deduped by normalized question (never overwrites); validates (known keys, non-empty q/a, new features need ≥3 seed pairs); writes `wiki/voice_guide_faq.json` + `voice_faq/report.md` + updates state. Phase = `ramp` while total < 100, else `steady`.
- **Generative**: the weekly Claude agent `c2a2-voice-faq-weekly` (Sunday ~06:15) runs `status` + `scan`, then: seeds NEW features, adds corrected pairs for CHANGED ones, and DEEPENS — in `ramp` it authors ~10–15 spread across the thinnest features (high-level → detail); in `steady` it authors exactly **one** genuinely new, more-detailed question. Report-only — **never auto-pushes** (LLM-authored data → human review, per the no-blind-push rule).
- ⚠️ **The key migration is unfinished, and `status` reads 0 because of it.** `bd33ef7` re-keyed features from per-tab filenames (`prs_3d.html`) to per-affordance-state `state_key`s (`sociogram.graph.node_selected`) and ported **only the Sociogram slice** — `knowledge/` holds 4 files. The published `wiki/voice_guide_faq.json` still carries the **102 pairs across 14 old keys** seeded 2026-07-18, so the guide still answers; but `scan` reports 4 new / 14 removed / 0 unchanged, `status` reports total 0 / phase `ramp`, and `c2a2-voice-faq-weekly` has produced nothing since (it ran 2026-08-02 and wrote no state). Finishing it means authoring the remaining 13 tabs' knowledge files and re-homing the 102 pairs by hand — one old bucket splits across several states, so it is not a rename table.
- **`merge` refuses to drop Q&A** (added 2026-08-05, `scripts/test_voice_faq.sh`, 19 assertions). The merge is additive *within* a key, but the output is rebuilt from the inventory, so any key holding pairs that the inventory no longer names would silently vanish. It now exits 1 and lists each key with its pair count. `--allow-drop` is the migration's way to say "already re-homed"; a permitted drop is still named in `voice_faq/report.md`. Only the pre-existing "new feature needs ≥3 seed pairs" gate fires first — clear that and this one is what stands between the 102 pairs and an overwrite.
- The guide `fetch`es `wiki/voice_guide_faq.json` at session start and injects it into the Realtime instructions as its first-pass source; missing file → falls back to built-in knowledge.
- `voice_faq/` (state + report) is gitignored like `janitor/`; `wiki/voice_guide_faq.json` IS tracked/published.

### Manual regen
```bash
python3 scripts/voice_faq.py status
python3 scripts/voice_faq.py scan --pretty
python3 scripts/voice_faq.py merge /path/to/qa.json      # additive; --dry-run to preview
bash scripts/test_voice_faq.sh                           # 19 assertions on the drop guard
```

---

## Daily-Run Commit Step (the sandbox cannot write .git)

**Script:** `scripts/commit_daily_run.sh` (+ `scripts/test_commit_daily_run.sh`, 41 assertions)
**Runs:** 05:45 daily, first step of the `com.c2a2.scheduled-commit-check` launchd agent
**Commits. Never pushes** — pushing is the next step, `scripts/push_daily_run.sh`, behind its own gate (see the no-blind-push rule's second exception, added 2026-10-05).

`c282-wiki-agent-daily-run` completes its whole job and then reports, verbatim:

> `Phase 6 (Commit/push): BLOCKED — sandbox cannot write .git objects. Must run on Mac.`

This is **not** a hang and **not** a permission prompt — the two are separate problems and
were conflated for a while. The scheduled task is structurally unable to write git objects,
so every day's output stayed in the working tree (74 paths by 2026-08-05) and
`check_scheduled_commits.py` failed daily asserting something the sandbox can never do.
This closes it from the Mac, where the credentials and write access are.

It replicates Phase 6 of the run's own SKILL.md — same pathspec, same
`community_explorer.html` guard, same `C2A2 daily run` subject that
`check_scheduled_commits.py` greps for — and adds guards a sandboxed model cannot enforce
on itself.

### Why the commit step itself does not push
Committing and publishing are kept as separate steps with separate gates. Until 2026-10-05
pushing was a human act; on 09-30 and 10-01 nobody did it, two days of output sat on the
Mac, and the 22:00 vault sync then failed rebasing across the gap. Tom chose auto-push
behind a check: `push_daily_run.sh` runs right after this script (skipped if this one
refused) and publishes only daily-run commits that pass its gate. It records the newest
daily-run commit **on GitHub** in `scheduler/daily_push.json`, and
`check_scheduler_health.py` goes red when that is over 30h old — read from origin, so a
commit that never left the Mac cannot satisfy it.

### It refuses (exit 1, tree untouched) when
- the repo is mid-merge/rebase/cherry-pick, or a `.git` lock is present
- HEAD is detached, or the branch is not `main`
- the daily run's `lastRunAt` is older than 25h — **then the dirty tree is someone else's
  work**, and committing it under a "C2A2 daily run" subject would be a lie in the log
- any staged path escapes the allowlist (`wiki/` + six named `prototypes/` files)
- more than 400 paths staged — a ceiling, not a target; a bulk regen or mid-flight vault
  sync should stop it
- `thomas.loughran@gmail.com` appears in the staged diff. It refuses at **commit**, not at
  push: history survives deleting the file
Every refusal path resets the index first — bailing with a half-built index leaves state
nobody created on purpose.

### The authorship check — it holds, it does not refuse
The 25h `lastRunAt` guard answers *when the run happened*. It never answers *which files
the run wrote*, so on a normal morning every dirty `wiki/` path was staged regardless of
author. On **2026-08-05** that would have committed a concurrent session's front-door
redesign: `start_here.html` rewritten to link `what_is_saying.html`, a page that session
had not finished writing — a dead link on the entry page, under a "C2A2 daily run"
subject, with the real author erased.

Any staged path whose mtime is **more than 45 minutes past run-start**, and that is not a
named post-run producer (`wiki/agents/openstory/`, `wiki/agents_tab.html` — the telemetry
refresh, ~06:19), is **unstaged and held**. The run's own output still commits; refusing
the whole run would strand a legitimate day's work every time somebody edits `wiki/` in the
morning. If everything staged is held, that is exit 0 and a no-op.

**Held is not skipped.** The paths are named on stdout (the launchd log) *and* appended to
`scheduler/held_paths.md` — same one-line-per-run shape as `commit_check.md` and
`run_stall.md`, so a held path is still legible after the log scrolls. `morning-system-health`
reads it. A skip nobody can see afterwards is the exact failure this script exists to end.

Clear a held path by committing it yourself, or re-run once its author is done.

mtime is sound here only because these are local writes to a live tree. A branch switch or
fresh clone restamps everything and holds the lot — loud, and correct, on a tree nobody
built on purpose.

```bash
bash scripts/commit_daily_run.sh --dry-run
bash scripts/test_commit_daily_run.sh
bash scripts/test_push_daily_run.sh
```

---

## Scheduler Health (did every job fire, survive, and produce?)

**Script:** `scripts/check_scheduler_health.py` (+ `scripts/test_check_scheduler_health.py`)
**Runs:** 05:45 daily, inside the existing `com.c2a2.scheduled-commit-check` launchd agent
**Writes:** `scheduler/scheduler_health.md` (gitignored, sibling of `commit_check.md` / `run_stall.md`)
**Read by:** the `scheduler-health-check` task at 07:00, which now only *reports* it

### Three questions, in code

| question | asked against |
|---|---|
| did it fire? | launchd `runs`; registry `lastRunAt` vs a cron the script evaluates itself |
| did it survive? | launchd `last exit code` |
| did it produce? | the date the artifact **records about itself** — never an mtime |

Covers **70 registry tasks + 11 launchd agents + the artifact table**. Live 2026-08-05:
**78 OK / 4 WARN / 0 FAIL**. Earlier baseline
2026-08-04: 79 OK / 1 WARN / 2 FAIL.

### Why it replaced a watchdog that already existed

`scheduler-health-check` had run daily for months and caught none of the week's four
silent failures, because it was blind three ways:

1. It enumerated tasks with `mcp__scheduled-tasks__list_scheduled_tasks`, which returns
   only the **calling session's** registry — **1 task of 70**. Its "all N enabled tasks
   healthy" was N=1. Reading the registry JSON directly is the whole fix.
2. It knew nothing about launchd, so `com.c2a2.metabolism-publish` at `runs = 0` was
   never in scope. **A job that never fires writes no log**, so "read the log" finds
   nothing and reads as "not yet".
3. Its output check used **mtimes**. Git does not preserve them, so on a tracked file
   that check is blind by construction.

It cannot live inside the 07:00 task: the registry is under `~/Library/Application
Support/Claude/` and scheduled tasks only mount `~/Documents`. Same constraint that put
`check_scheduled_commits.py` behind a launchd agent. **Only `launchctl kickstart` tests
the real path** — a Terminal shell has its own TCC grant and proves nothing.

### Cloud routines: `check_routine_health.py` (added 2026-10-05, plan item 1.4)

~32 tasks moved to cloud Routines 09-16..09-28, and nothing on the Mac can see a cloud
run. The Routines service can: each routine's record holds its schedule and last run
(status, fired_at). The 07:00 `scheduler-health-check` routine pages through that listing
with its Routines connector, writes a **compact** snapshot (one trimmed record per routine:
id, name, enabled, cron, created_at, last_fired_at, ended_reason, last_run status/fired_at/
failure_reason, values copied verbatim) to `scheduler/routines_snapshot.json` via Desktop
Commander, checks its entry count against the listing in code, then runs the **repo's own**
`scripts/check_routine_health.py` on the Mac, which appends to `scheduler/routine_health.md`.
FAIL: last run FAILED or ABANDONED, never fired, or two scheduled fires missed. WARN: a run
PENDING/RUNNING over 2h (the dashboard waiting six hours on an approval, 10-05).
`America/Indianapolis` is a legacy zone alias; the script maps it, since some tz databases
omit it.

**Why compact, and why on the Mac (rewritten 2026-10-28).** `routine_health.md` froze
10-06..10-27 with nobody told. The listing arrives inline in 9-13 pages (~300 KB), and the
old prompt said to save it verbatim, which cannot be done faithfully; the old prompt also
downloaded the judge from GitHub into the sandbox with curl, which auto-mode refuses. Both
failures took a "NOT CHECKED" exit that went only to Dispatch. A failed check now also
appends a line beginning `NOT-CHECKED <stamp> -- <step> -- <error>` to `routine_health.md`.
**It must start with a word, not a timestamp:** `routine_health_fresh()` reads the first
token of the last line as the time of the last good check, so a stamp-first failure line
would make an unchecked day count as watched. Because the judge now runs from the Mac's
working tree, an edit to it is live at the next 07:00 run, committed or not.
**ABANDONED** joined FAILED the same day: the Demo Lab sweep fired on time 10-26, was
abandoned, sent nothing, and the judge had called it "on schedule, OK".

Two Mac-side checks now defer to it: `check_daily_run_stall.py` no longer fails a task that
runs in the cloud (its transcript is not on the Mac -- that FAIL fired every day 09-20..10-05),
and `check_scheduler_health.py` downgrades its 32 "moved to cloud" WARNs to OK **only while
`routine_health.md` is under 26h old**. If the cloud watcher dies, the WARNs come back.

```bash
python3 scripts/test_check_routine_health.py
python3 scripts/check_routine_health.py --snapshot scheduler/routines_snapshot.json
```

### Three deliberate tolerances (do not "fix" these)

- **One missed fire passes; two fail.** One miss is a laptop asleep at 04:30. A report
  that cries wolf is not read.
- **`runs = 0` is only a FAIL once a fire has come round since the job loaded.** A weekly
  agent reloaded on Monday has not failed by Wednesday; it has not been asked yet. The
  reload time is the installed plist's **mtime**, a proxy — launchd does not report when a
  service was bootstrapped, and rewriting the plist is what forces the reload. A
  bootout/bootstrap with no file edit would not move it and would read as FAIL, which is
  the safe direction to be wrong in. Jobs with no readable `StartCalendarInterval` get no
  excuse: `runs = 0` stays FAIL.
- **`VERDICT_EXITS`** — an agent that *is* an assertion exits nonzero to mean "the thing
  I watch is broken". Treating that as an agent fault would leave this permanently red on
  exactly the days the other watchdog is working. Only the listed codes are excused;
  78 (the macl-xattr trap) and 2 still FAIL.

The cron evaluator is strict on purpose: an unparseable expression raises rather than
matching everything, because match-everything turns every stale task into a pass.

### Adding a check
Append to `ARTIFACTS` in the script (owner, path, dotted JSON field holding an ISO date
the producer wrote, max age, and an optional `failure_means` naming what a stale reading
actually implies — rows without it keep the generic "the task may report a run and write
nothing"). If a producer does not date itself, **make it** — do not fall back to mtime.
Then extend the test; every assertion there is driven through its failure path.

**One artifact can need more than one row.** `metabolism_data.json` now carries two, and
they ask different questions: `_meta.generated` asks whether the FILE was rebuilt, and
`_meta.t_max_event` asks whether the DATA moved. The gap between them is real and logged:
on 2026-07-26 and again on 07-28 the regen ran on time onto a db that was 38 and 24 hours
cold, and every freshness reading in the system said PASS. **"The producer ran" is never
evidence that "the upstream is alive."** When an artifact is a window onto a live source,
check the source's own newest timestamp too, not just the build stamp.

(The August 2026 outage was a *different* shape and is not the case for this row: there
the regen died too — `_meta.generated` jumps 08-12 to 08-24 — so the artifact gates were
correctly RED and simply unread. `publish_metabolism.sh` refused to publish on 08-16 at
57h and on 08-23 at 225h, and logged both. A gate that is red and unread is its own
problem, and not one this row fixes.)

```bash
python3 scripts/test_check_scheduler_health.py
python3 scripts/check_scheduler_health.py --quiet
python3 scripts/test_metabolism_monitor.py
```

### Metabolism monitor: the artifact gate is not a health gate
`scripts/metabolism_monitor.py` has always asserted freshness, and that assertion could
never fail on a dead source. It compares the live db's mtime against the snapshot's build
time, and the monitor rebuilds at the top of every run — so the difference only exceeds
the limit when the db is **newer** than the build. A dead ingest drives it **negative**,
and negative sails through a `>` test. The logbook records it verbatim, from the
2026-07-04/05 writer outage: `snapshot lag behind db -37.94 h. Gate = 24h; PASS.`

`assess_ingest()` asks the other question, off the data: newest event (`_meta.t_max_event`)
and newest session START (`_meta.t_max`), carried separately because they fail apart — a
couple of long-open sessions keep the event clock warm while session capture is dead.
**WARN at 24h, FAIL at 48h**, chosen from 3150 sessions: p99.9 inter-session gap is 39.9h,
and the only two gaps over 48h since 2026-05-07 were both real outages (55.1h on 07-03,
111.5h on 08-19). A FAIL exits **3** — distinct from 1 (script error) — and only **after**
every report is on disk, because a monitor that dies on the bad day deletes the evidence.
`--regen-only` and `--dry-run` return the same code.

---

## CCL Shell Suite — scheduled (the suite that was red for five weeks)

**Suite:** `scripts/test_voice_shell.cjs` (346 rows; drives real Chrome over CDP, so it can never run in a task sandbox). `CHROME=<path>` overrides the Mac default binary.
**Job:** `scripts/check_voice_shell.sh`, launchd `com.c2a2.voice-shell-check`, daily **05:20** — after the daily run's writes, before the 05:45 health check reads the verdict.
**Writes (gitignored):** `scheduler/voice_shell.json` (`checked_at` every fire; `ran_at`/rows/passed/failed/exit/verdict when it ran), `scheduler/voice_shell.md` (one line per fire), repo-root `voice_shell.FAILED` while the last real run was RED. Suite output: `/tmp/voice_shell_last.log`.
**Gate:** runs only when a file the suite exercises (shell, engine, manifests, knowledge, every tab document, the harness itself) is newer than the last verdict and none was touched in the last 20 min; `--force` skips the gate, `--dry-run` writes nothing. Exit 3 = RED (a verdict, excused in `VERDICT_EXITS`); 2 = cannot run (no Chrome/node/harness); 1 = script error.
**Read by:** `check_scheduler_health.py` — a freshness row on `checked_at` (liveness) and a marker row on `voice_shell.FAILED` (verdict). A quiet tree no-ops and stays green; do not "fix" that into an age alarm.

**Why:** the suite was RED from at least 2026-08-12 to 2026-09-17 (23 failures: five undeclared controls, a `signal` edge type the family did not know, a Start Here link de-numbered on 08-12, and the Connectome's idle-drift flag declared as `autoSpin` when the page's global is `autoOrbit` — so `fit`/`spin off`/`stop` quieted a variable nothing read). Nobody saw it because nothing scheduled ran it. Green 346/346 on 2026-09-17.

```bash
bash scripts/check_voice_shell.sh --dry-run
bash scripts/check_voice_shell.sh --force
CHROME=/path/to/chrome node scripts/test_voice_shell.cjs
```

---

## Pages Live Check (is the public site what main holds?)

**Script:** `scripts/check_pages_live.py` (+ `scripts/test_check_pages_live.py`, 10 cases)
**Job:** launchd `com.c2a2.pages-live-check`, daily **05:40**, via `scripts/check_pages_live.sh`; plist in `scripts/launchd/`
**Writes (gitignored):** `scheduler/pages_live.json` (`checked_at` every fire), `scheduler/pages_live.md` (one line per fire), repo-root `pages_live.FAILED` while the verdict is FAIL
**Read by:** `check_scheduler_health.py` -- a freshness row on `checked_at` and a marker row on `pages_live.FAILED`. Exit 3 = FAIL (a verdict, excused in `VERDICT_EXITS`); 2 = GitHub unreachable; 1 = script error.

**FAIL when:** a Pages deploy run has been unfinished for over 2h (asked for **by status**, never from a recent-runs window); the newest finished deploy failed; or the live `wiki/explorer.html` differs from main more than 2h after main last changed it. Inside that 2h it is WARN -- a deploy in flight. "cancelled" is normal supersession.

**Why:** every Pages deploy 2026-10-06..10-25 queued behind one run "waiting for github-pages deployment approval" that no setting required any more (reviewers and wait timer both off). Nineteen days of pushes never went live, and every check stayed green because all of them read origin, none read Pages. Found only because the Community Interactions tab was visibly missing. Fix was cancelling that run (#107). If deploys stick again with those settings off, the fault is GitHub-side.

```bash
python3 scripts/test_check_pages_live.py
python3 scripts/check_pages_live.py --dry-run
```

---

## Level-2 Cross-Tradition Signal Stream

**Never hand-build `wiki/level2_signal_stream.html`. Always regenerate it:**
```bash
bash scripts/regen_level2_signals.sh
```

**Wired 2026-08-04** as Phase 5.6 of `c282-wiki-agent-daily-run` (after Phase 0/1, so the day's newly-approved cards are harvested in the same run). `metabolism-regen-daily` at 05:50 reads the result, so a rebuild lands on the metabolism yield axis the same morning.

### Why the wrapper exists
The stream was built ONCE by hand on 2026-06-28 and copied into `wiki/`. Nothing ever rebuilt it, so its newest signal stayed **2026-06-23** while the vault kept producing — 192 signals across 23 days went unpublished. `wiki/metabolism/scripts/build_metabolism_view.py` counts this file for its cross-tradition-signals/day axis, so the metabolism view drew a **flat, honest-looking zero for six weeks** and nothing anywhere threw. A frozen artifact and a genuinely quiet upstream render identically; only a standing rebuild plus a freshness assertion tells them apart.

### The chain (all deterministic — Rule 5, no model passes)
`prototypes/extract_signals.py` (vault `flags/` + `master/` index) → `prototypes/backlog/build_manifest.py` (approved cards not yet covered) → `prototypes/harvest_signals.py` (each card's `## Cross-Tradition Signals` section) → `prototypes/build_prototype.py` (inline the data into one HTML).

### Guards
Built in a temp dir, **promoted only on pass** — a rejected build never overwrites the accepted one. Rejects on: harvest coverage gate not PASS, `SIG` array in the built HTML failing to parse or disagreeing with `signals_grown.json`, or a >10% count drop against `prototypes/level2_build_meta.json` (tracked, written last). Staleness (newest signal older than `LAG_WARN_DAYS`, default 21) is a **loud WARN, not a rejection** — a correct rebuild of a quiet upstream is still correct; the daily run quotes that line into its report.

`build_metabolism_view.py` records `_meta.signal_source` (status / records / latest / `stale_days`) so a zero on that axis carries its own provenance, and `metabolism_monitor.py` forwards the builder's stderr on success too (these WARNs all arrive on exit 0; swallowing them is how the freeze stayed invisible).

`qc_trace.csv` is promoted only when a column other than `date_processed` moved — otherwise a daily run would commit a ~220-row date-only diff every morning.

**Tests:** `bash scripts/test_regen_level2.sh` — 15 assertions driving the failure paths (collapse, empty vault, staleness WARN, and both qc_trace cases), each asserting the accepted HTML survives. Run it by hand when build logic changes.

---

## Review Log (historical preservation archive)

**Output:** `wiki/review_log.html` (self-contained, ~2MB) — **PUBLISHED** (2026-06-22). `assemble_review_log.py` auto-scrubs every email address from the HTML on each build (final `re.subn` pass), so the public copy is address-clean. The `provenance/` sidecar stays **gitignored/local** — it holds `decision_emails.json` with the raw addresses.

### What it is
A chronological, zero-drop archive built from DURABLE sources, because the daily review HTML pages are ephemeral (Phase 0 deletes them). Five tabs: **Cards** (every `inbox/proposals/**` file, full text, grouped by proposal date), **Your Responses** (verbatim decision emails + `review/archive/*_decisions.md`), **PRS Triples** (per-tradition, 282), **Bridges** (per tradition-pair from `master/cross_program_index.md` + embedded `synthesis/*_bridge.md` essays), **Findings** (`flags/pattern_detector_findings.md`, all, filterable by recommended-action).

### Scripts (in `scripts/`)
- `build_provenance.py` — joins each visualized triplet back to its proposal (sidecar in `provenance/`); reconciliation + proposed→ingested lag. Non-destructive.
- `assemble_review_log.py` — builds `review_log.html` from vault + `provenance/`.
- `append_decision_email.py` — idempotent append of one decision email to `provenance/decision_emails.json`.
- `refresh_review_log.sh` — deterministic regen wrapper (build_provenance + assemble + size guard).

### Manual regen
```bash
bash scripts/refresh_review_log.sh
```

### Auto-update (wired 2026-06-22)
The `c282-wiki-agent-daily-run` task does it: Phase 0 appends each processed decision email to `provenance/decision_emails.json` (via `append_decision_email.py`, idempotent) BEFORE deleting the review page; new Phase 5.5 runs `refresh_review_log.sh` and grep-asserts the scrub held. `review_log.html` (address-scrubbed) is pushed by Phase 6; `provenance/` stays gitignored/local. Validation: cards rendered == proposal files with an id (content-fingerprint check, README/manifest excluded); triples/findings/bridges counts == source counts; `node --check` the embedded JS.

### Known caveat
Only 1 page-snapshot (2026-06-16) was lost before archiving; its 13 cards survive as proposal files. Provenance: 282 triples = A179 backref + B17 fuzzy + C74 seed + D12 (early seeds of later-added traditions; not failures). Reverse gap 168 approved candidates not visualized (101 are secondary -02/-03 candidates).

---

## Curriculum Interface (just-in-time prerequisite curriculum)

**Lives at `curriculum/` (repo root), deliberately not in `wiki/`:** the daily-run commit auto-stages and pushes `wiki/`, and Obsidian indexes it. Untracked until Tom decides to commit; commit by named path only. Start from `curriculum/README.md`; resume from `handoffs/curriculum-interface.md`. Each pilot folder carries a `PREREG.md` whose thresholds were fixed before tagging and are mirrored in `curriculum/scripts/score_pilot.py` -- change them in PREREG first, with a reason. `sample_key.json` holds the thinker attribution and must never be given to a tagger.
