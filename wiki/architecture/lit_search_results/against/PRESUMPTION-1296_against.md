SEARCH-AGAINST-PRESUMPTION-1296:
  Date searched: 2026-12-30
  Original item: PRESUMPTION-1296
  Original statement: [inferred] A second copy on the same drive is presumed to be a real second copy. What single event would take the original, the kept zip and the new full backup together?
  Search scope: PRELIMINARY. 15b stage: 8 web searches, 7 pages fetched, shared across the four 12-29 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-30.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1296
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session code/session_017aNtf6 ("C2A2 Formal ROOT and ledger resume"), messages of 2026-12-29, read 2026-12-29 ~23:40 EST in Claude in Chrome (PRIMARY transcript; collapsed tool steps not read)
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. Ruggiero and Heckathorn 2012, "Data Backup Options", US-CERT (fetched): the 3-2-1 rule is three copies, two media types, one offsite. Of backups on the same internal drive it warns that if the drive is damaged, stolen or corrupted, both copies can be lost.
    2. Baker et al. 2006, "A Fresh Look at the Reliability of Long-term Digital Storage", EuroSys (fetched as the 2005 arXiv version, first 100,000 characters): extra copies add little without independence. In their model, correlated faults raise the 50-year chance of loss from 0.8% to 7.8%.
    3. Schroeder, Damouras and Gill 2010 (fetched in the 15a stage): redundancy inside one disk is for bad sectors; whole-disk failure is left to other disks.
  Strength of challenge: Strong
  Summary: Two copies on one drive are one copy as far as loss of that drive is concerned. The single events 14b asks about are drive failure, theft, fire, a power surge or malware that reaches the drive.
  Specific risks: Until the upload is made, loss of H-Drive would remove the new full backup and both copies of the Oct 25 zip together. The nightly offsite job is reported to have failed on Dec 26 to 29, so it does not cover the gap.
  Mitigations available: Upload the new full backup, and place the kept Oct 25 zip on a different device or in Drive.
  STEELMAN:
    Item: PRESUMPTION-1296
    Strongest counterargument: The number of copies is not what protects the data; the number of separate ways to lose them is. Copying a file to the folder next door adds one to the count and nothing to survival of the drive.
    What would need to be true for C2A2 to be safe: At least one verified copy sits on another device and one is offsite.
    How to test: In-house: list each copy of the full backup and of the Oct 25 zip with its device and its site, and mark any row where all copies share a device.
  Recommendation: CHALLENGED
