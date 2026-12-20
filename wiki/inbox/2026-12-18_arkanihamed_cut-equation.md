---
proposal_id: PROP-2026-12-18-002
thinker: Nima Arkani-Hamed
tradition_key: arkanihamed
source_type: paper
source_title: "The Cut Equation"
source_url: https://arxiv.org/pdf/2412.21027
source_date: 2024-12-30
searched_on: 2026-12-18
status: pending
---

## Summary
Arkani-Hamed, Hamid Frost and Giulio Salvatori (hep-th, 35 pages). In the "surfaceology" framework, amplitudes for colored particles are built from curves on surfaces rather than from Feynman diagrams. This paper defines "surface functions", which generate every distinct triangulation of a surface. It shows these functions obey one universal recursion relation, the cut equation. The recursion can be solved to all orders in the genus expansion (the series over surfaces with more and more holes) without introducing spurious poles. Applied to field theory, it efficiently computes all-loop planar integrands for general colored theories, and tree-level results for uncolored theories. It includes the all-order recursion for the integrand of the non-linear sigma model, the theory of pions. A Mathematica notebook is provided, with worked examples up to four loops.

**This is not new in the 30-day sense.** It was submitted in December 2024. It qualifies under "a significant work not yet captured": it appears in the Recent Publications list of Arkani-Hamed's IAS CV (updated 9/10/2026), and neither `prs_triplets.md` nor any proposal folder mentions it. No new Arkani-Hamed preprint, paper or lecture dated November or December 2026 was found this run.

## Why This Matters for This Tradition
Surfaceology is already in the wiki as a framework (PROP-2026-06-19-002). The cut equation is what turns it into a computation tool. It shows the combinatorial, spacetime-free description can generate results loop by loop on its own terms, without first reconstructing the diagrams.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Can the curve-on-surface ("surfaceology") description of scattering amplitudes produce full loop integrands by its own internal logic, or does it still lean on summing Feynman diagrams?
  Resource: Surface functions, which generate every distinct triangulation of a surface, and the cut equation, a universal recursion relation they satisfy.
  Solution: The cut equation is solved to all orders in the genus expansion without spurious poles. It gives all-loop planar integrands for general colored theories and the all-order planar integrand for the non-linear sigma model, with explicit results up to four loops.
  Confidence: High. These are the paper's stated results, taken from the abstract and secondary summaries. The full text was not read this run.
  Evidence: arXiv:2412.21027 abstract. The authors note the recursion is "quite different" from the topological recursion that matrix models satisfy.

PRS-CANDIDATE-02:
  Problem: What do the surface functions mean physically? They count triangulations, but is that counting itself a physical quantity?
  Resource: The paper's own list of open questions: a physical interpretation of surface functions, and a version of the cut equation at finite α′, the string-length parameter.
  Solution: Open. Recorded as a question the program generates, not as one it has answered.
  Confidence: Speculative (an open question).
  Evidence: The paper's concluding open questions, as given in secondary summaries.

## Cross-Tradition Signals
- **Wolfram:** Building physics recursively from counts of combinatorial structures (triangulations of surfaces) is close to Wolfram's rewriting of hypergraphs. Both obtain physical quantities by enumerating discrete combinatorial objects. A comparison of methods could ask whether the cut equation is a kind of multiway-system recursion.
- **Hoffman / Kastrup:** Strengthens the "spacetime is not fundamental" signal. Loop-level quantum field theory comes out of surface combinatorics without any reference to spacetime.
- **Carroll:** A direct contrast with Carroll's December 2026 rejection of Tegmark's view ("existing is different from being described"), PROP-2026-12-11-001. Is surfaceology a better description of the same physics, or evidence that the physics is combinatorial?
- Duplication check for the reviewer: this overlaps in theme with PROP-2026-06-19-002 (surfaceology / curve integrals). If the reviewer judges the cut equation to be already covered there, deny it as a duplicate.


## Agentic Calls
*Added by Sewing Agent on 2026-12-20*

[→ Arkani-Hamed agent]: Run the duplication check first: if PROP-2026-06-19-002 already covers the cut equation, deny as duplicate. Otherwise ingest PRS-01 at High and PRS-02 as an open question, paired with [[2026-12-18_arkanihamed_surface-kinematics-yang-mills-integrand]] as the surfaceology computation pair. Full text not yet read.

[→ Wolfram agent]: Is the cut equation a kind of multiway-system recursion? Both programs get physical quantities by enumerating discrete combinatorial objects (triangulations; hypergraph rewrites). Compare the two recursions in one paragraph, noting the authors say theirs differs from matrix-model topological recursion.

[→ Carroll agent]: Your rejection of Tegmark ("existing is different from being described") in [[2026-12-11_carroll_mindscape-ama-december-2026]] meets this directly. Is surfaceology a better description of the same physics, or evidence that the physics is combinatorial? Answer in [[arkanihamed_carroll_bridge]].

[→ Hoffman agent]: Add to the spacetime-not-fundamental evidence list: loop-level field theory from surface combinatorics with no reference to spacetime. Citation only; no new triplet.
