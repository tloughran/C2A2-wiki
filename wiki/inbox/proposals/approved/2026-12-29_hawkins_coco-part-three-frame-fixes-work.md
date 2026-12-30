---
proposal_id: PROP-2026-12-29-001
thinker: Jeff Hawkins
tradition_key: hawkins
source_type: talk
source_title: "2026/10 - COCO Part 3"
source_url: https://forum.thousandbrains.org/t/2026-10-coco-part-3/1290
source_date: 2026-12-23
searched_on: 2026-12-29
status: pending
---

> **Provenance caveat.** TBP team meeting (presenter: @hlee) implementing Hawkins's theory. The forum page does not mention Hawkins. Strictly this does not meet the "from Hawkins himself" filter. It is included on the same precedent as COCO parts one and two (PROP-2026-11-24-002 and PROP-2026-12-15-001, both approved), and the reviewer may reject on provenance alone. Content is drawn from the forum description and chapter titles only; I did not watch the video or read a transcript.

## Summary
Third recorded meeting on COCO (Consistent Orientation of Child Objects), posted 2026-12-23. It continues the problem left open in part two: a 2D child object's pose is reported in a local tangent frame, but the parent needs it in the world frame. Two fixes are compared, one that corrects the rotation matrices mathematically and one that updates rotation hypotheses as the sensor moves across the object. The forum reports that both give the expected orientations, then covers tradeoffs and next steps.

Links: main video https://www.youtube.com/watch?v=ezl4j-djQ3o ; summary video https://www.youtube.com/watch?v=6YNH4hiTqJo

## Why This Matters for This Tradition
PRS-100 records the tangent-to-world transform as "proposed, not yet prototyped". This source reports a working result, so PRS-100 needs a status update. It also gives two competing mechanisms where the wiki has one.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: A child object's 2D pose in the tangent frame does not give a consistent orientation relative to its parent in the world frame ("Problem with the current 2D child pose: tangent vs. world frames"; the open problem in PRS-100).
  Resource: Two fixes: Idea 1, adding a sensor-to-world transform to the Cortical Messaging Protocol (CMP); Idea 4, world-frame outputs with rotation hypotheses updated as the sensor moves.
  Solution: Both are reported to produce correct orientations ("Results: Ideas 1 and 4 produce correct orientations", 15:16). Suggest recording this as an update to PRS-100, not a separate advance.
  Confidence: Medium that the result was reported; Speculative on its generality (no metrics or test conditions on the page)
  Evidence: Forum description and chapter list, 1:03-7:23 and 15:16.

PRS-CANDIDATE-02:
  Problem: When two mechanisms both give the right answer, which one could cortex use?
  Resource: Biological plausibility and the CMP's own constraint as selection criteria ("Biological plausibility issues with Idea 1", 5:54; "CMP constraint", 6:33).
  Solution: Open on the page. Plausibility issues are raised by name against Idea 1; the page does not say which idea was chosen. Compatibility with consistent pose and voting is listed as next steps (15:53).
  Confidence: Speculative (chapter titles only)
  Evidence: Chapter list, 5:54-7:23 and 15:53.

## Cross-Tradition Signals
The links below are my inferences, not claims in the source.
- **Friston:** Idea 4 revises a pose hypothesis through movement, where Idea 1 sends an explicit transform. The first is closer in kind to active inference. This bears on Hawkins Question 9 (thalamus as coordinate transformer or as precision-weighting), but the page does not mention thalamus.
- **Levin / Hoffman:** no connection found.
- **Hawkins internal:** read after PROP-2026-11-24-002 and PROP-2026-12-15-001.
