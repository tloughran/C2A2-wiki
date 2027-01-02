SEARCH-AGAINST-ASSUMPTION-2208:
  Date searched: 2027-01-01
  Original item: ASSUMPTION-2208
  Original statement: [stated, Claude, corrected the same day] Aloud: "Isabelle shows it's consistent." In the write-up: "I oversold Isabelle. It can show that a formalization is consistent, not that the tradition is." The doc adds that it does not show the formalization is faithful to the thinker either.
  Search scope: PRELIMINARY. 15b stage: 9 web searches, 6 pages fetched, shared across the nine 12-31 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2027-01-01.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15b
    Original item: ASSUMPTION-2208
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai session "AI-human relationships and natural law" (chat/9f2f2507), messages of 2026-12-31, read 2027-01-01 ~21:20 EST in Claude in Chrome (PRIMARY transcript; collapsed tool steps not read)
      15b: Searched for challenging literature (preliminary)
    Current status: PARTIALLY-CHALLENGED
  Challenging evidence found: Partial
  Sources:
    1. Benzmueller and Woltzenlogel Paleo 2016, "The Inconsistency in Goedel's Ontological Argument", IJCAI (snippet of abstract): a prover found an inconsistency in the axioms of a philosophical argument that had gone unnoticed since the early 1970s. So formal checking can teach something about the informal argument.
    2. "Computational-Hermeneutic Approach for Conceptual Explicitation", arXiv:1906.06582 (snippet): consistency of the axioms was shown by asking the Nitpick tool for a model, a step beyond checking proofs.
    3. Putti and Stekelenburg, "Consistency Proofs for Axiomatic Extensions" (snippet of abstract; year not checked): a verifier assumed that added axioms were consistent; separate proofs in Isabelle found a real consistency bug.
  Strength of challenge: Weak
  Summary: Nothing found disputes the corrected form. Two refinements. First, formalization does tell us something about the theory, above all when it turns up a contradiction. Second, the corrected form is still a little generous: proofs that pass do not show that added axioms are consistent. That takes a model or a proof of consistency.
  Specific risks: "Passing Isabelle" may be read as "consistent". DECISION-095 records that the full check with all 200 axioms had not yet been run.
  Mitigations available: Report three separate results: proofs pass; a model of the axioms was found (or not); the wording was checked against the thinker (or not).
  STEELMAN:
    Item: ASSUMPTION-2208
    Strongest counterargument: A prover will prove anything from contradictory axioms, and every proof will pass. So a clean build can sit on top of an inconsistent theory. Only a model of all the axioms together rules that out.
    What would need to be true for C2A2 to be safe: Consistency is claimed only where a model of the whole axiom set has been found, and only for the formal version.
    How to test: In-house: ask for a model of all the axioms together, and report "found", "none found" or "timed out". The theory files were not available to this run.
  Recommendation: PARTIALLY-CHALLENGED
