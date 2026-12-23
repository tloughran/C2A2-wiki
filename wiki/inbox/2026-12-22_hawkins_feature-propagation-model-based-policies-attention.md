---
proposal_id: PROP-2026-12-22-001
thinker: Jeff Hawkins
tradition_key: hawkins
source_type: talk
source_title: "2026/10 - Feature Propagation: For Model-Based Policies and Attention"
source_url: https://forum.thousandbrains.org/t/2026-10-feature-propagation-for-model-based-policies-and-attention/1286
source_date: 2026-12-16
searched_on: 2026-12-22
status: pending
---

## Summary
Recorded TBP research meeting (presenter: @nleadholm; posted to the forum 2026-12-16; ~2 h, main video https://www.youtube.com/watch?v=Vx3PoH-mSeo, summary video https://www.youtube.com/watch?v=cJ0yGzeYLEw). Leadholm introduces "feature propagation", a new model-based exploration policy for Monty. Instead of comparing several object hypotheses and mentally rotating each to choose where to look, it takes the predicted features of the single leading hypothesis, marks which regions of the object are already explained, and steers attention toward unexplained regions. Early experimental results compare it with the existing hypothesis-testing policy, and a live demo shows feature propagation together with model-based salience.

**Provenance caveat:** TBP team meeting implementing Hawkins's theory. The forum page does not show whether Hawkins speaks in it. Strictly this does not meet the "from Hawkins himself" filter. It is included on the same precedent as PROP-2026-11-24-002 and PROP-2026-12-15-001 (COCO parts one and two, both approved), and the reviewer may reject on provenance alone. Content below is drawn from the forum description and chapter titles only; no transcript was read.

## Why This Matters for This Tradition
The wiki already tracks attention in Monty (hackathon prototype, PROP-2026-12-01-001 on the new attention system) and compositional objects (COCO). This meeting ties the two: it proposes that an object model can drive where attention goes ("attend and explore parts until they are understood"), which is the Thousand Brains claim that movement is guided by the model rather than by bottom-up salience alone. It also raises, as an open question, how a learning module locates child objects inside a compositional model.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Monty's existing hypothesis-testing policy picks the next sensor move by comparing and mentally rotating multiple object hypotheses, which is costly and does not tell the system which parts of an object it has already understood ("Limitations of the Existing Hypothesis-Testing Policy").
  Resource: Feature propagation: predicted features from the leading hypothesis are propagated across the object model to mark already-explained regions and segment parts ("Algorithm: Propagating Predicted Information", "Algorithm: Visualizing Part Segmentation").
  Solution: Proposed policy: direct attention and movement toward regions the leading hypothesis has not yet explained, exploring parts until they are understood ("Core Proposal: Attend and Explore Parts Until They Are Understood"). Early results reported; the forum does not state whether it beats hypothesis testing.
  Confidence: Speculative (chapter titles and forum description; early results only)
  Evidence: Forum description: "feature propagation uses predicted features from the leading hypothesis to identify already-explained regions and direct attention toward unexplored areas."

PRS-CANDIDATE-02:
  Problem: How should an attention window be bounded and kept from returning to places already examined, and is that the same operation as segmentation?
  Resource: Model-based inhibition of return; model salience as a measure of "interestingness" ("Discussion on Attention Windows and Model-Based Inhibition of Return", "Segmentation versus Attention", "Model Salience Tracks Interestingness for Attention").
  Solution: Open. Discussed, with a live demo of feature propagation plus model-based salience; no settled design stated.
  Confidence: Speculative
  Evidence: Chapter list, 56:30-1:27:30.

PRS-CANDIDATE-03:
  Problem: Does object identification and the choice of attention window work differently with one learning module than with many modules voting, and how are child objects located within a compositional model?
  Resource: Comparison of single-LM versus multi-LM voting for informing the attention window ("High-Level Observation", 1:32:05); open question on locating children (1:38:42).
  Solution: Open. Flagged as an open question; the forum also lists biological plausibility as unresolved.
  Confidence: Speculative
  Evidence: Forum description: "The discussion among the team also raises many open questions about biological plausibility, compositional object inference, and how exploration could differ if using systems with multiple learning modules."

## Cross-Tradition Signals
- **Friston:** choosing the next look to resolve what is not yet explained is close to active inference's epistemic (information-seeking) action. The difference is mechanism: TBP uses explicit propagated predictions from one hypothesis, not expected free energy over a distribution. Worth routing to the Friston node as a comparison point, not a convergence claim.
- **Hoffman:** weak signal only. "Model salience" as interestingness is a fitness-relevant, not truth-relevant, selection of what to perceive next; it could be cited alongside interface theory, but nothing in the source makes that link.
- **Hawkins internal:** read with PROP-2026-12-01-001 (attention system) and the COCO proposals. Ingest as a watch item until a transcript or the results are available.
