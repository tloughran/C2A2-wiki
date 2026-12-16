---
proposal_id: PROP-2026-12-15-001
thinker: Jeff Hawkins
tradition_key: hawkins
source_type: talk
source_title: "2026/10 - COCO Part Two"
source_url: https://forum.thousandbrains.org/t/2026-10-coco-part-two/1279
source_date: 2026-12-09
searched_on: 2026-12-15
status: pending
---

## Summary
Recorded TBP research meeting (presenter: @hlee; posted to the forum 2026-12-09; ~60 min). It continues the COCO (Consistent Orientation of Child Objects) work, which PROP-2026-11-24-002 introduced. The meeting asks how 2D sensor modules, which report poses in a local tangent frame, should hand pose information to higher learning modules that need world-frame poses. It considers whether that orientation transform belongs in cortex or in thalamus, and explicitly draws on Figure 5 of the TBT 2.0 paper (egocentric to object-centric).

**Provenance caveat:** TBP team meeting implementing Hawkins's theory. The forum page does not show whether Hawkins speaks in it. Strictly this does not meet the "from Hawkins himself" filter. It is included on the same precedent as PROP-2026-11-24-002 (COCO part one, approved), and the reviewer may reject on provenance alone. No firm conclusions are stated on the page; the stated next steps are to prototype the fix to confirm the math, then visualize and implement it.

## Why This Matters for This Tradition
The wiki holds the thalamus-as-reference-frame-transformer proposal (PRS-19) and its rivalry with Friston's precision-weighting account as open (Active Questions 7 and 9). This meeting is the first engineering treatment in the record that tries to place a concrete transform (tangent frame to world frame) in cortex versus thalamus, distinguishing first-order from higher-order thalamic signals. It turns PRS-19's anatomical claim into a design decision in Monty.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: 2D sensor modules report child-object pose in a local tangent frame, but higher learning modules need poses in a consistent world frame. Without this, COCO's top-down pose consistency fails between 2D and 3D modules ("The Crux: Tangent Frame vs World Frame", "Asymmetry Between 2D and 3D Learning Modules").
  Resource: An explicit orientation transform informed by both subcortical and cortical signals, mapped onto TBT 2.0 Fig. 5 (egocentric to object-centric) ("Orientation Transform Informed by Subcortical & Cortical Signals", "TBT 2.0 Paper Figure 5").
  Solution: Proposed: send the tangent frame's orientation relative to the world with the pose, and give pose its own class with signed vs unsigned kinds handled separately. Not yet prototyped.
  Confidence: Speculative (from chapter titles and forum meta description; no transcript)
  Evidence: Forum description: covers how tangent-frame poses from 2D SMs could be transformed into world-frame poses when sent to higher-level LMs, with links to thalamic transformations in the TBT 2.0 paper.

PRS-CANDIDATE-02:
  Problem: Where is the egocentric-to-world orientation transform computed: in the cortical learning module, or by thalamus between modules?
  Resource: Distinction between first-order and higher-order thalamic signals ("First-Order vs Higher-Order Thalamic Signals", "Cortical vs Thalamic Transformations", "Where to Process the Orientation Transform").
  Solution: Open. Discussed but not resolved; next step is to prototype and check the math.
  Confidence: Speculative
  Evidence: Chapter list, 14:58-24:05 and 39:57-55:33.

## Cross-Tradition Signals
- **Friston:** directly bears on Hawkins Q9 (thalamus as coordinate transformer vs precision-weighting). If TBP places the transform in higher-order thalamic signals, that sharpens the disagreement with active inference's reading of the same anatomy. Worth routing to the Friston node.
- **Hawkins internal:** read with PROP-2026-11-24-002 (COCO part one) and PRS-19. Pending a transcript, ingest as a watch item rather than a settled advance.
