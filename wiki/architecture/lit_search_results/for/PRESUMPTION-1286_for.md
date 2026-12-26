SEARCH-FOR-PRESUMPTION-1286:
  Date searched: 2026-12-26
  Original item: PRESUMPTION-1286
  Original statement: [inferred] A recent run that exits 0 is presumed to mean the backup can be restored. Does a green row say anything about restorability?
  Search scope: PRELIMINARY. 15a stage: 6 web searches, 7 pages fetched, shared across the three 12-25 literature-lane items. Some of these queries were neutral and also returned challenging material. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. These FOR files were written before the 15b searches were run, but one orchestrator ran both roles, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15a
    Original item: PRESUMPTION-1286
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15a: Searched for supporting literature (preliminary)
    Current status: PARTIALLY-SUPPORTED
  Supporting evidence found: Partial
  Sources:
    1. restic manual (fetched): exit 0 means the command succeeded; 1 means a fatal error and no snapshot; 3 means some source data could not be read and the snapshot is incomplete. So exit 0 does carry information: a snapshot exists and every source file was read.
    2. restic changelog 0.16.4, enhancement 4529 (snippet): since that version restic checks the files it is about to upload, to catch corruption from hardware faults or software bugs.
    3. restic design document (snippet): stored files are named by the SHA-256 of their content, so later damage can be detected when someone looks.
  Strength of support: Weak-to-Moderate
  Summary: With a tool of this kind a green row is better than nothing. It says that a snapshot was written, that all the listed files were read, and that what was sent had been checked first.
  Caveats: Every point concerns the moment of upload. Detectable damage is not detected damage. The tool is INFERRED to be restic from the words "repository" and "snapshot" and from the exit code 3; the registers do not name it.
  NOVELTY: NO
  Recommendation: PARTIALLY-SUPPORTED
