SEARCH-AGAINST-PRESUMPTION-1303:
  Date searched: 2027-01-01
  Original item: PRESUMPTION-1303
  Original statement: [inferred] Planted distortions are presumed to resemble the misunderstandings that arise in real exchanges. Would a judge that rejects the planted ones also catch the natural ones?
  Search scope: PRELIMINARY. 15b stage: 9 web searches, 6 pages fetched, shared across the nine 12-31 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2027-01-01.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1303
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from an unsent draft doc dated 2026-12-31 ("C2A2 funding asks"), read 2027-01-01 ~21:25 EST (DOCUMENT ONLY: the session that wrote it was not found, so what Tom said there is not known)
      15b: Searched for challenging literature (preliminary)
    Current status: PARTIALLY-CHALLENGED
  Challenging evidence found: Partial
  Sources:
    1. Papadakis et al. 2018, "Are Mutation Scores Correlated with Real Fault Detection?", ICSE (snippet of abstract): once test-suite size is controlled, the link between planted and real faults is weak.
    2. AUDIT, NeurIPS 2026 (abstract fetched): planting worked for factual errors (about 2% unusable) and failed for relevance and completeness (all unusable). Misunderstanding is closer to the second kind.
    3. Cuts the other way: "HalluPeer", arXiv:2609.03580 (fetched, first 120,000 characters): a detector trained only on planted errors caught all 20 real ones in 1,161 reviews, with 22% false alarms.
  Strength of challenge: Moderate
  Summary: Planted errors predict detection of real ones in some settings and not in others. The weak spots are errors of meaning and omission, which is what a misunderstanding usually is.
  Specific risks: Real misreadings could pass a judge that rejects every planted one. With only four natural failures in the pilot, the draft could not tell.
  Mitigations available: Collect natural misreadings from real exchanges, have people label them, and test the judge on those.
  STEELMAN:
    Item: PRESUMPTION-1303
    Strongest counterargument: Whoever plants an error decides what an error looks like. Real misunderstandings are often faithful in wording and wrong in weight: a point made central that was marginal. Those are the ones a planter does not think of.
    What would need to be true for C2A2 to be safe: The planted set is built from the kinds of misreading seen in real exchanges, and the judge is tested on some natural ones too.
    How to test: In-house: take the four natural failures from the pilot, and see whether the judge flags them when they are mixed blind with faithful restatements.
  Recommendation: PARTIALLY-CHALLENGED
