SEARCH-AGAINST-ASSUMPTION-2192:
  Date searched: 2026-12-26
  Original item: ASSUMPTION-2192
  Original statement: [stated, user turn, paraphrased] Under the narrow Drive permission in use, a new key cannot see files made with the old key, so the backup must start again in a new folder with a new repository. This corrected the session's plan, which had not mentioned it.
  Search scope: PRELIMINARY. 15b stage: 6 web searches, 6 pages fetched, shared across the three 12-25 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15b
    Original item: ASSUMPTION-2192
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15b: Searched for challenging literature (preliminary)
    Current status: PARTIALLY-CHALLENGED
  Challenging evidence found: Partial
  Sources:
    1. Google, "Cross-client Identity" (fetched): consent given to one client ID counts as trust in the whole Cloud project. The page does not mention drive.file, so it is only a hint that two keys in ONE project might share files. The old key belongs to rclone's project and the new one would belong to Tom's, so this exception should not apply to the coming switch.
    2. Google, "Choose Google Drive API scopes" (15a stage, fetched): a user can grant an app a file it did not create, through a file picker. An rclone forum post (snippet) says rclone does not support this.
    3. rclone Drive documentation (15a stage, fetched): with the wider `drive` scope, rclone sees all files whichever key made them. So the limit comes from the narrow scope, not from the new key alone.
    4. restic-copy manual (snippet): snapshots can be copied from one repository to another. Starting in a new place need not mean losing history, provided both places can be reached. The tool is INFERRED to be restic.
    5. rclone Drive documentation (15a stage, fetched) and Google's consent-screen help (snippet): if the new Google app is left in "Testing", its grants expire after seven days.
  Strength of challenge: Weak
  Summary: Nothing found contradicts the main point. The word "must" is a little strong: a wider scope, or a copy made while the old key still works, would also do. The register records no completed run since 12-16, so there may be little history to lose. That was not checked.
  Specific risks: (a) The preflight reads "still sees the old folder" as "old key in use". That inference is sound only while the scope stays drive.file. The reverse does not hold: NOT seeing the folder can also mean a refused request, an expired grant or a wrong path. (b) A new key left in "Testing" would work for a week and then stop.
  Mitigations available: Make the preflight compare the configured client ID with the expected one directly (without printing it), and treat a listing error as "unknown", not as "new key". Publish the Google app before the switch.
  STEELMAN:
    Item: ASSUMPTION-2192
    Strongest counterargument: The new start follows from a choice of scope, not from Google's rules as such. A plan that presents it as forced hides the alternatives, and the check built on it uses an indirect sign where a direct one is available.
    What would need to be true for C2A2 to be safe: The scope stays drive.file, the new key is in a different Cloud project, and a failed listing is not read as success.
    How to test: In-house: run the preflight with (i) the old key, (ii) a deliberately wrong path and (iii) no network; only (i) should report "old key".
  Recommendation: PARTIALLY-CHALLENGED
