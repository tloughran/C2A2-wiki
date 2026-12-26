SEARCH-FOR-ASSUMPTION-2192:
  Date searched: 2026-12-26
  Original item: ASSUMPTION-2192
  Original statement: [stated, user turn, paraphrased] Under the narrow Drive permission in use, a new key cannot see files made with the old key, so the backup must start again in a new folder with a new repository. This corrected the session's plan, which had not mentioned it.
  Search scope: PRELIMINARY. 15a stage: 6 web searches, 7 pages fetched, shared across the three 12-25 literature-lane items. Some of these queries were neutral and also returned challenging material. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. These FOR files were written before the 15b searches were run, but one orchestrator ran both roles, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14a
    Chain: 14a -> 15a
    Original item: ASSUMPTION-2192
    Item type: ASSUMPTION (stated)
    Transform at each step:
      14a: Extracted from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15a: Searched for supporting literature (preliminary)
    Current status: SUPPORTED
  Supporting evidence found: Yes
  Sources:
    1. rclone, "Google drive" documentation, rclone.org/drive (fetched, stored copy of 2026-12-25): under drive.file, access "is tied to the client_id used to create the files, not to your account". After a change of client_id, rclone will not see the earlier files, though they stay visible in the Drive website.
    2. rclone forum thread 6693, "changing client_id and scope drive.file write access" (fetched): a user met exactly this. Files and folders made under one client_id were hidden from the other, giving duplicate folders of the same name, and moves failed with a 403 "appNotAuthorizedToChild" error.
    3. Google, "Choose Google Drive API scopes" (fetched): drive.file covers files the app creates and files the user opens or shares with the app. The page does not say whether the grant is recorded per client ID or per Cloud project.
    4. rclone forum thread 54005 (fetched): a user reports that a fresh drive.file token "sees zero existing files" until the app creates some or the user picks them.
  Strength of support: Strong
  Summary: The first half of the claim is confirmed by the tool's own documentation, almost word for word, and by a user's report. The new key will not see the old folder. Seeing an empty Drive after the switch is therefore the expected result, not a fault.
  Caveats: The second half, that the backup "must" start again, is one consequence and not the only possible one; it was not tested in this stage. The record does not name the scope setting itself; "narrow Drive permission" is read here as drive.file.
  NOVELTY: NO
  Recommendation: SUPPORTED
