SEARCH-AGAINST-PRESUMPTION-1271:
  Date searched: 2026-12-22
  Original item: PRESUMPTION-1271
  Original statement: [inferred] Passing form checks (builds, parses, proposition count within 10%) is presumed to mean the page is right.
  Search scope: PRELIMINARY. 12 web searches and 10 page-fetch attempts (9 succeeded) shared across the five 12-21 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches and FOR files were composed first, but independence is procedural only (cf. PREMISE-111, -234). Run: cloud-lit-2026-12-22.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1271
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai session "C2A2 Formal GitHub links" (primary transcript)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Rovai, 2026, "Independent Verification Paths Are Not Independent," arXiv 2609.37603 (fetched; single-author preprint, one pipeline): validation and a dual-computation gate both passed while three of seven counts were wrong, one more than fourfold, because both paths shared the same misread constants.
    2. Ojedapo, 2026 (fetched; synthetic, nine scenarios): the schema comparison caught 1 of 4 changes of meaning; no single detector caught all nine.
    3. VentureBeat practitioner report (snippet): a pipeline ran 11 days with every check green while audience counts were 40% wrong.
    4. Parasuraman & Manzey, 2010, automation complacency (recall): people check less when automation is usually reliable.
    5. PREMISE-231 (existence is not freshness, freshness is not correctness), PREMISE-091 (visual check still needed after programmatic green), in-house, ACTIVE; REVISE-493 from PRESUMPTION-1088 (same family).
  Strength of challenge: Strong
  Summary: Form checks and meaning checks detect different faults, and the evidence for faults of meaning passing form checks is consistent across a case study, an experiment and practitioner reports. C2A2 has its own instance: 14b records an attribution bug, found the same day, that put two files on the wrong thinker pairs, and none of the gates listed in the session tests attribution.
  Specific risks: A complete but wrong page publishes every day at 04:50 with green checks and nobody in the loop.
  Mitigations available: One attribution check against a small hand-made list of known file-to-pair assignments; a short human look on days when content changed.
  STEELMAN:
    Item: PRESUMPTION-1271
    Strongest counterargument: The gates were offered as the answer to "can we publish safely?" but they answer "is the page intact?". The one fault known from that day is of the kind they cannot see. A green result therefore says nothing about a failure that has already happened once, while lowering the chance that anyone looks.
    What would need to be true for C2A2 to be safe: At least one gate compares content with a hand-made reference, and the status line says what was checked rather than "safe".
    How to test: In-house (ASSUMPTION-2172): seed a wrong pair, a wrong triplet and a shifted source line in a scratch copy; record which gates catch them.
  Recommendation: CHALLENGED
