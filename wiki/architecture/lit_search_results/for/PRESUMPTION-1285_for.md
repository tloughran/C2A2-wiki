SEARCH-FOR-PRESUMPTION-1285:
  Date searched: 2026-12-26
  Original item: PRESUMPTION-1285
  Original statement: [inferred] A new scheduled job was presumed to be working once it had been set up and had started. Should a job count as live only after its first confirmed success?
  Search scope: PRELIMINARY. 15a stage: 6 web searches, 7 pages fetched, shared across the three 12-25 literature-lane items. Some of these queries were neutral and also returned challenging material. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. These FOR files were written before the 15b searches were run, but one orchestrator ran both roles, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15a
    Original item: PRESUMPTION-1285
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15a: Searched for supporting literature (preliminary)
    Current status: NO-SUPPORT-FOUND
  Supporting evidence found: No (one weak analogue)
  Sources:
    1. "I built a cron job monitor", dev.to/jpbroeders (snippet): argues that a new monitor with no first ping should not alert at once, because that is annoying. This supports a short grace period, not treating the job as working.
    2. Prometheus, "Instrumentation" (fetched): the key metric of a batch job is the last time it succeeded. Nothing there treats having started as evidence of working.
  Strength of support: Weak
  Summary: No source found says that a job which has been set up and has started may be counted as working. The nearest thing is the practice of not raising an alarm before the first run is due.
  Caveats: Practitioner sources only; no study was found that measures how often new jobs fail before their first success.
  NOVELTY: NO
  Recommendation: NO-SUPPORT-FOUND
