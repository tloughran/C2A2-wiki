SEARCH-AGAINST-PRESUMPTION-1285:
  Date searched: 2026-12-26
  Original item: PRESUMPTION-1285
  Original statement: [inferred] A new scheduled job was presumed to be working once it had been set up and had started. Should a job count as live only after its first confirmed success?
  Search scope: PRELIMINARY. 15b stage: 6 web searches, 6 pages fetched, shared across the three 12-25 literature-lane items; some 15a-stage sources are read again here from the other side, and marked. Evidence marks: "fetched" = page opened and summarised by a fetch tool, not read line by line; "snippet" = search-result text only; "recall" = background knowledge, not re-read. The FOR files were already on disk when these searches ran, and the same orchestrator had written them, so independence is procedural only (cf. PREMISE-111, -234). Tradition wikis were not searched. Run: cloud-lit-2026-12-26.
  PROVENANCE:
    Origin: 14b
    Chain: 14b -> 15b
    Original item: PRESUMPTION-1285
    Item type: PRESUMPTION (unstated - surfaced by inference)
    Transform at each step:
      14b: Inferred from claude.ai Code session "C2A2 Formal ROOT and ledger resume" (backup messages of 2026-12-25), per the register entry
      15b: Searched for challenging literature (preliminary)
    Current status: CHALLENGED
  Challenging evidence found: Yes
  Sources:
    1. OneUptime, "How to Monitor Batch Jobs with Deadlines, Last Success, and Heartbeats", 2026 (fetched, 15a stage): a newly configured job may have no success time at all, and the usual "last success is too old" rule then returns nothing. It advises a separate check against the list of jobs that are expected.
    2. Prometheus, "Instrumentation" (fetched, 15a stage): the key metric is the last success; a series that is absent until something happens is hard to handle, so export a default such as 0.
    3. GitLab runbook, "Job Completion" (snippet): sets the success time to 0 at job start, so a job that never succeeds looks very old, not missing.
    4. Google, Site Reliability Engineering, "Data Integrity" (fetched): parts that are not exercised fail when most needed.
    5. Gilbert et al. 2022, "Outsourcing Memory to External Tools", doi 10.3758/s13423-022-02139-4 (fetched in part): in one laboratory study people forgot about 45% of delayed intentions unaided and about 5% with external reminders.
    6. In-house, from the register entry: the job was reported as running on the evening it had already failed, and nine more runs failed unnoticed.
  Strength of challenge: Strong
  Summary: "Never succeeded" is a known blind spot, separate from "stopped succeeding", and the standard repair is cheap: list the job as expected and treat a missing success as red. A request that somebody look tomorrow is the unaided case in source 5. The incident itself is the clearest evidence.
  Caveats: Sources 1 to 3 are practitioner guidance, not measured failure rates. The study in source 5 is a laboratory task.
  Specific risks: The new alert turns red on an old status file or a non-zero exit. The register does not say what it shows when there is no status file, which is the case for any job that has never run to its end.
  Mitigations available: Count a job as "installed, unproven" until its first confirmed success, and show that state in the 05:45 report.
  STEELMAN:
    Item: PRESUMPTION-1285
    Strongest counterargument: A safeguard that has never worked once is not a safeguard. Announcing it as running is worse than having none, because people stop worrying about the gap.
    What would need to be true for C2A2 to be safe: Every scheduled job is on a list of expected jobs, and a job with no recorded success is shown as red or "unproven".
    How to test: In-house: remove the status file in a scratch copy and run the health job; then list all scheduled jobs that have no recorded success.
  Recommendation: CHALLENGED
