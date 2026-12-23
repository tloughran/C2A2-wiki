SEARCH-AGAINST-PRESUMPTION-1277:
  Date searched: 2026-12-23
  Original item: PRESUMPTION-1277
  Original statement: [inferred] A short go-ahead is presumed to cover every item that was open when it was given.
  Search scope: PRELIMINARY. 16 web searches (7 FOR, 9 AGAINST) and 12 page-fetch attempts (11 succeeded) shared across the five 12-22 literature-lane items. Evidence marks: "fetched" = page opened and summarised by a fetch tool (not read line by line; long pages read only in part); "snippet" = search-result text only; "recall" = background knowledge, not re-read. One orchestrator ran 15a and 15b: FOR searches ran before AGAINST searches, but all result files were composed after both, so independence is procedural only and weaker than the agent definitions ask (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-23.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1277
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "Chat walk film v0.3 draft" and claude.ai session "Morning greeting to Claude" (primary transcripts)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Nouwens et al., 2020, consent pop-ups after the GDPR, CHI 2020 (fetched; title and lead author from recall): in an experiment with 40 people, 55.2% of answers were "accept all" and 1.3% were item-by-item; showing the items first cut acceptance by 8 to 20 points; most said their answers did not match their ideal settings.
    2. arXiv 2610.06047, 2026 (fetched; preprint; authors not recorded): 18 interviews and 115 survey responses from software practitioners. 20.6% approve by default and 33.6% had grown less careful; the authors separate what an agent is allowed to do from what the user intended.
    3. Secondary reports of an Anthropic figure that users approve about 93% of permission prompts (snippet; original not opened).
  Strength of challenge: Moderate
  Summary: Bundled yeses are weak evidence about individual items, and showing the items changes the answers. Permission to proceed and a decision on each open question are different things.
  Specific risks: An item is recorded as approved that Tom never considered, or stays open because he thinks he closed it.
  Mitigations available: After a short go-ahead, state in one line what is being treated as settled and what is still open. Ask separately only about what will be public or hard to undo.
  STEELMAN:
    Item: PRESUMPTION-1277
    Strongest counterargument: "Good to go" answers the question in the speaker's mind, which may be "can this version go out?" and not "are the three narrator lines right?". Only the assistant holds the full list, so only the assistant knows there was a gap between the two.
    What would need to be true for C2A2 to be safe: The scope applied is written back at once, and leftovers stay visibly open.
    How to test: In-house: take the last ten short go-aheads, list the items open at the time, and ask Tom which he meant to settle.
  Recommendation: CHALLENGED
