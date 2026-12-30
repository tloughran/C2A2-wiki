SEARCH-AGAINST-ASSUMPTION-2205:
  Date searched: 2026-12-30
  Original item: ASSUMPTION-2205
  Original statement: [stated, user turn, paraphrased] A backup counts as good when every archive reports its exit code and passes its check, the database check passes, and a few files unpacked from one archive match the originals; if any check fails, stop and say so.
  Search scope: PRELIMINARY. 15b stage: 8 web searches, 7 pages fetched, shared across the four 12-29 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-30.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15b
    Original item: ASSUMPTION-2205
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai Code session code/session_017aNtf6 ("C2A2 Formal ROOT and ledger resume"), messages of 2026-12-29, read 2026-12-29 ~23:40 EST in Claude in Chrome (PRIMARY transcript; collapsed tool steps not read)
      15b: Searched for challenging literature (preliminary)
    Current status: PARTIALLY-CHALLENGED
  Challenging evidence found: Partial
  Sources:
    1. GitLab, "Postmortem of database outage of January 31", 2017 (fetched): the database dumps had been failing because of a version mismatch, the failure e-mails were rejected, and the procedure "was not tested on a regular basis" because nobody owned it. The gap was found only when the backup was needed.
    2. SQLite documentation for PRAGMA quick_check (snippet, from the documentation source): quick_check does not verify that index content matches table content; integrity_check does. SQLite also says that integrity_check does not find foreign-key errors (snippet).
    3. NIST SP 800-53 CP-9(2) (fetched in the 15a stage, third-party copy): the sample is meant to exercise system functions, and its size follows from the assurance needed.
    4. Vinchin, "What is Backup Verification" (snippet; vendor): sample by type of backup and not at random, because failures cluster where configurations differ.
  Strength of challenge: Moderate
  Summary: The checks show that the archives can be read and that four files match. They do not show that anything was left out, that the database can be used after a restore, or that the other seven archives unpack to working folders. No study was found that gives a number for how well a small sample predicts a full restore.
  Specific risks: A folder missing from the copy would pass every check in the rule. The four sampled files came from one archive, and the database had only the lighter check.
  Mitigations available: Sample one file from each archive, compare file counts with the source, restore the database once to an empty folder, and run the full integrity_check there.
  STEELMAN:
    Item: ASSUMPTION-2205
    Strongest counterargument: Every check in the rule looks at what is in the backup. None asks what is missing, and none runs the thing that would be hardest to rebuild. An archive can pass all of them and still fail on the day.
    What would need to be true for C2A2 to be safe: File lists or counts match the source for every archive, and the database has been opened from a restored copy.
    How to test: In-house: the test already set for PRESUMPTION-1295, plus one file from each of the eight archives and a file count against the source.
  Recommendation: PARTIALLY-CHALLENGED
