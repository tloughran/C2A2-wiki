SEARCH-FOR-PRESUMPTION-1275:
  Date searched: 2026-12-23
  Original item: PRESUMPTION-1275
  Original statement: [inferred] When a check passes, the result is taken to be about the theory; when it returns "unknown", the result is taken to be about the machine.
  Search scope: PRELIMINARY. 16 web searches (7 FOR, 9 AGAINST) and 12 page-fetch attempts (11 succeeded) shared across the five 12-22 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches, but all result files were composed after both, so independence is procedural only and weaker than the agent definitions ask (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-23.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15a
    Original item: PRESUMPTION-1275
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "Rohr-Wright pilot bridge verification" (primary transcript)
      15a: Searched for supporting literature (preliminary)
    Current status: PARTIALLY-SUPPORTED
  Supporting evidence found: Partial
  Sources:
    1. Silva et al., "The Effects of Computational Resources on Flaky Tests," arXiv 2310.12132 (fetched): 52 projects, each run 300 times per configuration; 46.5% of flaky tests were resource-affected, with CPU the main factor in Java and JavaScript.
    2. Blanchette, Nitpick user guide (fetched): "unknown" means Nitpick hit a problem, such as Kodkod running out of memory; the default time limit is 30 s; the manual's own examples were run single-threaded to reduce nondeterminism.
    3. Zhou et al., 2023, "Mariposa" (snippet): 2.6% of 17,043 solver queries were unstable under changes that do not alter meaning.
  Strength of support: Moderate
  Summary: Reading scattered "unknown" results on a starved machine as a resource effect is reasonable. The tool's own manual describes "unknown" as a failure to finish, and different checks failing each time fits that picture. Kernel-checked proofs that pass are also not made false by load.
  Caveats: This supports a hypothesis to be tested by a rerun, not a conclusion. The manual gives "potential" a different meaning from "unknown": a counterexample that may be spurious.
  NOVELTY: NO
  Recommendation: PARTIALLY-SUPPORTED
