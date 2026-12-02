---
proposal_id: PROP-2026-12-01-001
thinker: Jeff Hawkins
tradition_key: hawkins
source_type: talk
source_title: "2026/10 - How to Use the New Attention System in Monty"
source_url: https://forum.thousandbrains.org/t/2026-10-how-to-use-the-new-attention-system-in-monty/1269
source_date: 2026-11-24
searched_on: 2026-12-01
status: pending
---

## Summary
A Thousand Brains Project (TBP) brainstorming video, posted 2026-11-24, in which TBP researcher Scott Knudstrup (@sknudstrup) walks through Monty's attention system as now implemented, and explains how to use it. Main video: https://www.youtube.com/watch?v=oDOxrQFSgFA (summary video: https://www.youtube.com/watch?v=6lXJMXzOUMs). The chapter list covers a salience-based segmentation strategy (a "SalienceSM" sensor module) that proposes attention regions; an attention system built from voxels and weights; a weight pooler; decay of attention over time; merging of regions; a goal filter; errata; and telemetry changes. The talk ends with a "handoff".

**Provenance caveat (reviewer, please weigh this):** the presenter is TBP staff, not Hawkins. This follows the precedent of earlier TBP-team proposals the queue has accepted, but it does not strictly meet the "FROM Hawkins himself" filter. I only had the forum post's description and chapter list. I did not have a transcript, so the triplet below rests on chapter titles and is marked Medium.

## Why This Matters for This Tradition
It answers a question an existing triplet left open. The Rome Focus Week entry (PRS evidence at prs_triplets.md line ~726) asked whether the hackathon attention prototype (PR #1199) would actually be merged. A "how to use" walkthrough with a handoff suggests attention has moved from prototype into Monty's usable platform. That would make attention, which the Q3 open-theory board ranked first, the first item on the board to get a working implementation.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: A sensorimotor thousand-brains system needs to decide where to attend before it can recognize an object (the "focus-until-recognized" problem, model-free). Until now Monty's attention interface was a no-op stub.
  Resource: An implemented attention pipeline. A salience sensor module segments the scene into candidate attention regions. Each region carries voxel-level weights, which a pooler combines; the weights decay over time; overlapping regions merge; and a goal filter keeps only the regions relevant to the current goal.
  Solution: Attention becomes a working, documented part of Monty that contributors can switch on, not a hackathon prototype. Regions are spatial areas, not single points, which fits the earlier "attentional area" proposal. Goal-filtering also gives the model-free mechanism a first place where goals can act on it.
  Confidence: Medium
  Evidence: Forum description: "discusses Monty's new attention system and provides instructions on how it works and how to use it ... segmentation, voxels, attention decay, and goal filtering." Chapters 3:03 "Segmentation Strategy (SalienceSM) for Attention Regions", 8:51 "Voxels & Weights, Proposed Regions, Goal Filtering", 14:02 "Decay", 18:02 "Merging", 22:54 "Goal Filter".

## Cross-Tradition Signals
- **Friston:** in active inference, attention is precision-weighting of prediction errors. Monty's decaying voxel weights plus a goal filter are a hand-engineered relative of precision control. Worth asking whether the weight pooler can be re-described as precision estimation.
- **McGilchrist:** this is a salience-first, then goal-filtered pipeline. It sets broad, bottom-up noticing ahead of narrow, goal-driven selection, which loosely echoes his ordering of right-hemisphere breadth before left-hemisphere focus. Speculative.
- **Fredrickson:** the goal filter narrows which regions survive. That makes it a concrete knob for her broaden-and-build question, already on the Hawkins watch list: what would a "broadened" setting of the filter do to learning?
