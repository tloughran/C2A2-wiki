SEARCH-AGAINST-ASSUMPTION-2177:
  Date searched: 2026-12-23
  Original item: ASSUMPTION-2177
  Original statement: A bridge is tested by breaking it: each of eight one-change copies must fail exactly the results listed beforehand, and a control build with those results skipped must pass, "so nothing else fails".
  Search scope: PRELIMINARY. 16 web searches (7 FOR, 9 AGAINST) and 12 page-fetch attempts (11 succeeded) shared across the five 12-22 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches, but all result files were composed after both, so independence is procedural only and weaker than the agent definitions ask (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-23.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15b
    Original item: ASSUMPTION-2177
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai Code session "Rohr-Wright pilot bridge verification" (primary transcript)
      15b: Searched for challenging literature (preliminary)
    Current status: PARTIALLY-CHALLENGED
  Challenging evidence found: Partial
  Sources:
    1. Just, Jalali, Inozemtseva, Ernst, Holmes & Fraser, 2014, "Are Mutants a Valid Substitute for Real Faults in Software Testing?" FSE 2014 (fetched): 73% of 357 real faults were coupled to common mutants; 63 faults (17%) were coupled to none, 37 of them algorithm changes or simplifications, i.e. the wrong idea rather than a slip.
    2. Celik et al., 2019 (fetched, found in the 15a search): most of the information was in the mutants that survived; per-project scores ranged from 77% to 99%.
    3. PREMISE-113 and PREMISE-096 (in-house, ACTIVE): a detector needs known-good and known-bad cases, and no self-produced artifact certifies itself.
  Strength of challenge: Moderate
  Summary: Mutation shows that the listed results depend on the changed clauses. It does not show that the clauses are the right ones, and it says little about changes nobody thought to make. The same brief supplied the definitions, the eight changes and the expected failures. A failed proof script also need not mean a false theorem; the transcript record does not say which was shown for each copy.
  Specific risks: "All eight as predicted" is read as a coverage score, when no score was computed and no change was left to chance.
  Mitigations available: Generate a few mutants mechanically (drop, negate or swap one conjunct in each of RW1-RW7) and report survivors. For each failed result, say whether Nitpick found a countermodel or only the proof script broke.
  STEELMAN:
    Item: ASSUMPTION-2177
    Strongest counterargument: Eight for eight is what one expects when one author writes the definitions, chooses the cuts and predicts the wounds. The method becomes informative when something unexpected survives, and this design makes that unlikely.
    What would need to be true for C2A2 to be safe: The claim is limited to "each of these eight clauses is doing work", and the two g copies are noted as run with dependent theorems removed.
    How to test: In-house: about 20 mechanical one-token mutants of RW1-RW7; count survivors and classify them as idle, equivalent or underspecified.
  Recommendation: PARTIALLY-CHALLENGED
