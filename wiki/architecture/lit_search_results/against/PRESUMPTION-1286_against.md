SEARCH-AGAINST-PRESUMPTION-1286:
  Date searched: 2026-12-26
  Original item: PRESUMPTION-1286
  Original statement: [inferred] A recent run that exits 0 is presumed to mean the backup can be restored. Does a green row say anything about restorability?
  Search scope: PRELIMINARY. 15b stage: 6 web searches, 6 pages fetched, shared across the three 12-25 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1286
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Google, Site Reliability Engineering, "Data Integrity" (fetched): "you only know that you can recover your recent state if you actually do so". Recovery steps can be broken for a long time without anyone knowing, so it advises testing them continuously.
    2. restic-check manual (fetched): the ordinary check tests the structure of the repository. The stored data itself is read only with --read-data or --read-data-subset. A backup exit code covers neither. The tool is INFERRED to be restic.
    3. CIS Control 11, safeguard 11.5 (fetched): test recovery at least quarterly on a sample. It is asked of Implementation Groups 2 and 3, not of the smallest organisations (Group 1).
    4. CERT NZ, "Implement and test backups" (snippet): for example, restore a single file at least quarterly and do a full restore at least yearly.
    5. Apricorn survey, reported by Help Net Security 2026-12-23 (fetched): of the US respondents who had needed a restore, 41% recovered everything, 54% part and 6% nothing. The sponsor sells backup drives, and the report does not say whether the failed backups had shown success.
  Strength of challenge: Strong
  Summary: Official and engineering sources agree that a successful run is not evidence of a restorable backup, and that only a restore is. How OFTEN green backups fail to restore was not found: the surveys are vendor-sponsored and do not measure it.
  Specific risks: A folder left out of the backup by mistake, a lost password or damage after upload would all leave the row green.
  Mitigations available: Keep the planned test restore as a repeating step. Show "last restore tested on" beside the backup row, with its own age limit.
  STEELMAN:
    Item: PRESUMPTION-1286
    Strongest counterargument: Exit 0 says that the program did what it was told. It cannot say that it was told the right folders, that the copy is still intact, or that anyone can open it. Those three are what a restore needs.
    What would need to be true for C2A2 to be safe: A sample restore is repeated on a schedule, and its date is shown.
    How to test: In-house: after the first saved snapshot, restore one small folder and compare it with the original; repeat every quarter.
  Recommendation: CHALLENGED
