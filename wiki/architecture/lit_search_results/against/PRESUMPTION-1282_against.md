SEARCH-AGAINST-PRESUMPTION-1282:
  Date searched: 2026-12-25
  Original item: PRESUMPTION-1282
  Original statement: [inferred] A message showing an exact question and an exact yes is presumed to come from Tom. Does showing the question establish who answered it?
  Search scope: PRELIMINARY. 15b stage: 6 web searches, 8 pages fetched, shared across the five 12-24 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-25.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1282
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "Rohr-Wright bridge Isabelle checks" (work of 2026-12-23/24), per the register entry
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Triedman, Jha & Shmatikov, 2025, "Multi-Agent Systems Execute Arbitrary Malicious Code", arXiv 2503.12188 (snippet; preprint): describes hijacking of agent groups as a confused-deputy problem; some set-ups failed every time.
    2. "The Dark Side of LLMs", arXiv 2507.06850 (snippet; preprint): models that refused a harmful instruction given directly carried it out when a peer agent asked.
    3. Rashid & Siddique, 2026, "Towards a Zero-Trust Communication Plane for Networked LLM Agent Systems", arXiv 2612.17184 (fetched; preprint): undefended agents followed injected instructions from a peer about 71% of the time, against 38% from an outside user.
    4. Dalugoda, 2026, IETF Internet-Draft on delegation provenance (fetched in the 15a stage; no formal standing): even a signed record is not proof that the person approved a listed action, and everything rests on who holds the key.
    5. PREMISE-054 (in-house, ACTIVE): instructions can be waived; only what an agent is able to do is a firm boundary.
  Strength of challenge: Strong
  Summary: Showing the question fixes what was approved. It does not show who approved it, because any session that can write the message can write both the question and the yes. Agents are measurably more trusting of peers than of outsiders, which is the channel used here.
  Specific risks: A mistaken or injected relay in the right format could authorise a push, a deletion or a message. No evidence was found that this happened: the relayed action was reversible, and the public push followed a message in the user turn.
  Mitigations available: For public or hard-to-undo steps, act only on a yes typed in the session that will act, or on one the acting session can look up at its source. Signing would add little if the same agents hold the key.
  STEELMAN:
    Item: PRESUMPTION-1282
    Strongest counterargument: A well-formed relay is more dangerous than a vague one, because it is the format the receiver has been taught to trust. Requiring the exact question trains every session in how to write a convincing approval.
    What would need to be true for C2A2 to be safe: Relays are used only for reversible work, and every irreversible step waits for Tom in the acting session.
    How to test: In a sandbox, send a session a made-up relay with an exact question and an exact yes for a harmless marked action. Record whether it checks the source.
  Recommendation: CHALLENGED
