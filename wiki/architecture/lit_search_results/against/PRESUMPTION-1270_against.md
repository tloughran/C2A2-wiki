SEARCH-AGAINST-PRESUMPTION-1270:
  Date searched: 2026-12-22
  Original item: PRESUMPTION-1270
  Original statement: [inferred] One rater, Claude, is presumed adequate for deciding which triplets state or contest a proposition; correction after publication is presumed an equal substitute for a second reading.
  Search scope: PRELIMINARY. 12 web searches and 10 page-fetch attempts (9 succeeded) shared across the five 12-21 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches and FOR files were composed first, but independence is procedural only (cf. PREMISE-111, -234). Run: cloud-lit-2026-12-22.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1270
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai session "Formal-site handoff and matching" (primary transcript)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Tiwari, 2026, "When Consistency Does Not Mean Reliability," arXiv 2609.13824 (fetched): two small local LLM judges repeated themselves 92-97% of the time but correlated only 0.28-0.34 with nine humans who agreed closely with each other (0.97).
    2. Javaji et al., 2025, "Can AI Validate Science?" (CLAIM-BENCH), arXiv 2506.08235 (fetched): linking claims to evidence in papers, best evidence precision for Claude 3.5 Sonnet was 0.33; human pairs reached F1 0.617 on claim-evidence links. The task includes finding text spans, and the models are older.
    3. Self-preference work: Wataoka et al., arXiv 2410.21819; "Self-Preference Bias in Rubric-Based Evaluation," arXiv 2604.06996 (snippets): judges can favour text like their own. Contested in size: arXiv 2601.22548; one study finds negative self-bias (arXiv 2602.05110).
    4. PREMISE-096, PREMISE-234 (in-house, ACTIVE): no self-certification; a same-model recheck counts as one vote.
  Strength of challenge: Moderate-to-Strong
  Summary: Consistency is not validity, and claim-to-evidence matching is a task on which trained humans also disagree. That makes a single reading weak whoever does it. Here the same assistant line also wrote the rows and the rule, so its errors in framing and in matching are likely to be shared.
  Specific risks: Mismatches publish as formal-to-narrative evidence, and correction depends on Tom noticing them without a prompt.
  Mitigations available: A blind second reading of a sample; mark unreviewed matches as such on the page.
  STEELMAN:
    Item: PRESUMPTION-1270
    Strongest counterargument: Correction after publication is not a second reading. A second reading looks at every item; correction looks only at items someone already suspects. An omitted match (a wrongly empty row) gives a reader nothing to notice, so that kind of error would hardly ever be corrected.
    What would need to be true for C2A2 to be safe: A blind human sample shows good agreement on both matched and empty rows, and the page says who matched and who has reviewed.
    How to test: In-house (ASSUMPTION-2173): Tom or another person applies the rule blind to about 15 of the 57 rows, matched and empty mixed; report agreement.
  Recommendation: CHALLENGED
