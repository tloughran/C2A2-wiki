SEARCH-AGAINST-PRESUMPTION-1302:
  Date searched: 2027-01-01
  Original item: PRESUMPTION-1302
  Original statement: [inferred] Two vendors' model families are presumed to be independent enough for a second run to count as a real replication. How much training data and behaviour do they share?
  Search scope: PRELIMINARY. 15b stage: 9 web searches, 6 pages fetched, shared across the nine 12-31 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2027-01-01.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1302
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from an unsent draft doc dated 2026-12-31 ("C2A2 funding asks"), read 2027-01-01 ~21:25 EST (DOCUMENT ONLY: the session that wrote it was not found, so what Tom said there is not known)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Kim, Garg, Peng and Garg 2025, "Correlated Errors in Large Language Models", ICML (snippet of abstract): over 350 models; on one leaderboard, models agreed 60% of the time when both were wrong. Larger and more accurate models had highly correlated errors even with different makers and designs.
    2. "Taught Alike, Graded Alike", arXiv:2612.02380 (fetched, first 120,000 characters; preprint): error correlation between frontier models was 0.48 across labs and 0.53 within a lab. It advises reporting the effective number of independent evaluators.
    3. "Do More Roles or Larger Models Improve LLM Fact-Checking?", arXiv:2611.29687 (snippet; preprint): an auditor from another family shared as many errors, a caution against using family name as a measure of diversity.
  Strength of challenge: Strong
  Summary: Families from different makers share much of their error. A second family is a partial replication, worth more than a repeat and much less than an independent one. The register already holds the same finding for this pipeline (PREMISE-111).
  Specific risks: Agreement between two families would be presented as generality when it may reflect shared training.
  Mitigations available: Call it a "second model family" and not an "independent replication". Use human judges for the outcome, and look hardest at the items where both models agree.
  STEELMAN:
    Item: PRESUMPTION-1302
    Strongest counterargument: Two students who learned from the same books and the same teacher agree for that reason. Their agreement tells you about the books. Disagreement between families would be informative; agreement hardly is.
    What would need to be true for C2A2 to be safe: The judge is human or otherwise outside both families, and the write-up states the likely overlap.
    How to test: In the study: give both families a small set of items with known answers, and report how often they err together.
  Recommendation: CHALLENGED
