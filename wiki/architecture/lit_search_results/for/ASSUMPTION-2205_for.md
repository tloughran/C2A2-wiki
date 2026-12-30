SEARCH-FOR-ASSUMPTION-2205:
  Date searched: 2026-12-30
  Original item: ASSUMPTION-2205
  Original statement: [stated, user turn, paraphrased] A backup counts as good when every archive reports its exit code and passes its check, the database check passes, and a few files unpacked from one archive match the originals; if any check fails, stop and say so.
  Search scope: PRELIMINARY. 15a stage: 7 web searches, 5 pages fetched, shared across the four 12-29 literature-lane items. Some queries were neutral and also returned challenging material. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. These FOR files were written before the 15b searches were run, but one orchestrator ran both roles, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-30.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15a
    Original item: ASSUMPTION-2205
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai Code session code/session_017aNtf6 ("C2A2 Formal ROOT and ledger resume"), messages of 2026-12-29, read 2026-12-29 ~23:40 EST in Claude in Chrome (PRIMARY transcript; collapsed tool steps not read)
      15a: Searched for supporting literature (preliminary)
    Current status: PARTIALLY-SUPPORTED
  Supporting evidence found: Partial
  Sources:
    1. NIST SP 800-53 Rev. 5, control CP-9(2), "Test Restoration Using Sampling" (fetched from a third-party copy, myctrl.tools; not checked at NIST): asks for a sample of the backup to be used in restoring selected system functions, with the sample size set by the assurance needed. It belongs to the HIGH baseline.
    2. NIST SP 800-53, control CP-9(1) (snippet): backup information is tested for media reliability and integrity.
    3. TechTarget, "Verify backup data integrity to reduce recovery risks" (snippet; trade press): checksum validation confirms that returned data matches what was written.
  Strength of support: Moderate
  Summary: Recognised guidance uses the same two kinds of check: test the integrity of the stored copy, and restore a sample. The rule to stop and say so on any failure fits the same guidance. The rule is stricter than trusting a completed job.
  Caveats: NIST samples in order to restore working system functions; four matching files show that files can be unpacked, not that anything runs. The size of the sample is left to a judgement that was not recorded here. No study was found that measures how well such a sample predicts a full restore.
  NOVELTY: NO
  Recommendation: PARTIALLY-SUPPORTED
