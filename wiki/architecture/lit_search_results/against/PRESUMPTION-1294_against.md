SEARCH-AGAINST-PRESUMPTION-1294:
  Date searched: 2026-12-30
  Original item: PRESUMPTION-1294
  Original statement: [inferred] Matching the old page is presumed to show that the new script is right. If the old page carried other mistakes, would a faithful copy not carry them too?
  Search scope: PRELIMINARY. 15b stage: 8 web searches, 7 pages fetched, shared across the four 12-29 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-30.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1294
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session code/session_017aNtf5 ("Rohr-Wright bridge Isabelle checks"), messages of 2026-12-29, read 2026-12-29 ~23:40 EST in Claude in Chrome (PRIMARY transcript; collapsed tool steps not read)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Barr et al. 2015, IEEE TSE 41(5) (fetched in the 15a stage): trust in the previous version is an assumption, and a pseudo-oracle is useful because it was produced independently.
    2. arXiv:2607.11342 (snippet; preprint): suites that take current behaviour as the reference "cannot reveal faults already present in the version under measurement".
    3. Ron, Baudry and Monperrus 2026, "N-Version Programming with Coding Agents", arXiv:2606.20158 (fetched; preprint): 48 versions written by coding agents failed together in 429 cases, against 115 expected if they were independent. Changing the model or the language did not remove the overlap. Majority voting still cut failures.
    4. Knight and Leveson 1986, IEEE TSE 12(1) (snippet): separately written human versions also failed together more often than independence predicts.
  Strength of challenge: Strong
  Summary: Agreement with the old page cannot show a mistake that both share. Independent rewriting helps, but versions of one specification share mistakes, and versions written by coding agents have been measured doing so.
  Specific risks: Any error in the old page that the new script repeats now has two pages behind it and looks confirmed.
  Mitigations available: Check a random sample against the theory files, not against the old page; plant a known error and confirm that the check catches it (PREMISE-137).
  STEELMAN:
    Item: PRESUMPTION-1294
    Strongest counterargument: The comparison found a mistake only where the two methods happened to differ. Where they agree, it says nothing about whether both are right, and both were probably written with the same model from the same files.
    What would need to be true for C2A2 to be safe: The two scripts share no method or misreading, or a sample has been checked against the source itself.
    How to test: In-house: take 20 random statements and 20 connections from the new page and compare each with its .thy file by eye.
  Recommendation: CHALLENGED
