SEARCH-AGAINST-PRESUMPTION-1275:
  Date searched: 2026-12-23
  Original item: PRESUMPTION-1275
  Original statement: [inferred] When a check passes, the result is taken to be about the theory; when it returns "unknown", the result is taken to be about the machine.
  Search scope: PRELIMINARY. 16 web searches (7 FOR, 9 AGAINST) and 12 page-fetch attempts (11 succeeded) shared across the five 12-22 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches, but all result files were composed after both, so independence is procedural only and weaker than the agent definitions ask (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-23.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1275
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "Rohr-Wright pilot bridge verification" (primary transcript)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Haben, Habchi, Papadakis, Cordy & Le Traon, 2023, Chromium CI case study, arXiv 2302.10594 (fetched): more than a third of regression faults were caught by tests that had been flaky at some point, and a flakiness predictor with 99.2% precision labelled 76.2% of fault-triggering failures as flaky.
    2. "SMT instability conjecture" workshop paper, EPFL DSLab, CEUR 4008 paper 21 (fetched; authors not shown in the text read): 11 of 11 unstable solver queries had a specific cause: six solver bugs, two misconfigurations, three mismatched expectations.
    3. TU Munich UI-test study, mediatum 1734426 (snippet): flaky tests spend more time at the CPU limit, but their failing runs spent less time there than their passing runs.
    4. Blanchette, Nitpick user guide (fetched): "none" covers only the finite scopes checked in the time allowed, so a pass is bounded as well.
    5. PREMISE-110 (in-house, ACTIVE): a monitor whose failure looks normal grows more reassuring as things get worse.
  Strength of challenge: Moderate-to-Strong
  Summary: Failures waved off as noise often hide real faults, and instability usually has a findable cause. The asymmetry is the problem: "unknown" is discounted while "none" is counted, although both depend on time and scope. Two outcomes were also pooled: "unknown" is a failure to finish, but "potential" is a candidate counterexample that needs a look.
  Specific risks: A real regression passes as starvation, and the 04:50 publish job rests on builds from the same machine.
  Mitigations available: Rerun when quiet; log load with each result; treat "unknown" as "not checked" rather than as pass or fault; inspect each "potential".
  STEELMAN:
    Item: PRESUMPTION-1275
    Strongest counterargument: The load explanation is plausible, which is why it is risky: it fits any scattered failure and costs nothing to assert. Two full builds failed and none is recorded as passing since. Until one does, the honest status of the project is "not known to build", whatever the cause.
    What would need to be true for C2A2 to be safe: A full build passes on a quiet machine, and the "potential" results return to their expected outcome.
    How to test: ASSUMPTION-2178: rerun with the Mini quiet, same files, single-threaded Nitpick; compare the failing checks across the three runs.
  Recommendation: CHALLENGED
