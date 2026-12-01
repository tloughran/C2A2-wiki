SEARCH-AGAINST-PRESUMPTION-1264:
  Date searched: 2026-12-01
  Original item: PRESUMPTION-1264
  Original statement: [inferred] Codex given repo zip + handoffs bundle presumed able to design a valid C2A2 experiment without Tom's tacit context.
  Search scope: PRELIMINARY. 6 web searches shared across the two 11-30 items (result titles seen, none opened). "title seen" = not opened; "recall" = searcher background knowledge, not re-read this run. One orchestrator ran 15a and 15b; both FOR files were composed before either AGAINST file, so independence is procedural only (cf. REVISE-545, PREMISE-234). Item registered second-hand by 14b (no primary transcript). Run: cloud-lit-2026-12-01.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1264
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from local pass 2026-11-30 (second-hand: 2026-11-30 cowork summary + 2026-12-01 changelog; Codex handoff framed as a packaging problem)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Polanyi, 1966, The Tacit Dimension (recall); Collins, 2010, Tacit and Explicit Knowledge (recall). Some project knowledge (what matters, what has been tried, what the community will tolerate) is carried in practice and judgment and resists full articulation.
    2. Szulanski, 1996, "Exploring internal stickiness," Strategic Management Journal 17 (recall). Causal ambiguity and the recipient's lack of absorptive capacity are the main barriers to transferring practice, even inside one firm with full documentation.
    3. "Ambig-SWE: Interactive Agents to Overcome Underspecificity in Software Engineering," arXiv 2502.13069 / ICLR 2026 (title seen); QuestBench, arXiv 2503.22674 (title seen); "How Specific Do I Need to Be? Effects of User Query Underspecification on Deep Research Agents," arXiv 2610.39413 (title seen). Underspecified tasks are a recognized failure mode for agents, and whether agents ask for missing information is studied as a separate, weak capability.
  Strength of challenge: Moderate
  Summary: The knowledge-transfer literature says documentation moves explicit knowledge well and practice poorly, and the agent literature treats missing context as a main cause of agent failure. A C2A2 experiment design depends on things the bundle mostly lacks: the participant communities, what Tom will accept as evidence, and the untracked corpus. The likely failure is not an obviously bad design but a plausible one that tests the documented system instead of the one in use.
  Specific risks: Codex proposes an experiment on the repo-visible architecture; Tom spends review time correcting framing; the untracked handoffs/provenance folders (PRESUMPTION-1265) are absent from what Codex sees.
  Mitigations available: Ask Codex to return its questions and stated assumptions before any design; log what it asks that the bundle lacked (ASSUMPTION-2167's in-house check); include a one-page "what is not in this bundle" note.
  STEELMAN:
    Item: PRESUMPTION-1264
    Strongest counterargument: A design is only valid relative to the questions the owner cares about and the people it will involve, and that is the knowledge least likely to survive compression into files. Agents given underspecified tasks tend to fill gaps with confident defaults rather than ask. So the expected output is a well-formed design for a slightly different project.
    What would need to be true for C2A2 to be safe: Codex's output is treated as a draft whose assumptions are listed and checked by Tom, and the bundle states its own gaps.
    How to test: In-house (pairs with ASSUMPTION-2167): count how many of Codex's design premises Tom marks wrong or missing-context; record what Codex asked for.
  Recommendation: CHALLENGED
