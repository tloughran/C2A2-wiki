---
proposal_id: PROP-2026-12-18-003
thinker: Nima Arkani-Hamed
tradition_key: arkanihamed
source_type: paper
source_title: "Surface Kinematics and \"The\" Yang-Mills Integrand"
source_url: https://arxiv.org/abs/2408.11891
source_date: 2024-08-21
searched_on: 2026-12-18
status: pending
---

## Summary
Arkani-Hamed, Qu Cao, Jin Dong, Carolina Figueiredo and Song He. The paper was later published in Physical Review Letters as "Surface Kinematics and the Canonical Yang-Mills All-Loop Integrand". The problem it addresses: for ordinary Yang-Mills theory (gluons, without supersymmetry), there has been no well-defined, unique loop "integrand", because single cuts run into infamous 1/0 pathologies. The paper argues this obstruction is "essentially kinematical" and that the curves-on-surfaces picture of gluon amplitudes gives a structural fix. Kinematic variables are assigned to curves on a surface rather than to momenta. This "surface kinematics" generalizes momenta, so that degenerations which would be ambiguous in momentum space stay distinct. With it you get "the" integrand, which is surface-gauge-invariant and matches every loop cut. It also vanishes at infinity, so it can be rebuilt from single cuts by new recursion relations unrelated to BCFW. The paper works this out explicitly through one loop at all multiplicity and for the simplest two-loop case.

**This is not new in the 30-day sense.** It was submitted in August 2024. It qualifies under "a significant work not yet captured": it is in the Recent Publications list of Arkani-Hamed's IAS CV (updated 9/10/2026), and neither `prs_triplets.md` nor any proposal folder cites it. The approved surfaceology proposal (PROP-2026-06-19-002) mentions the Yang-Mills extension only in one clause ("via scaffolding and splits"). This is a backlog item, found in the same CV sweep as this morning's PROP-2026-12-18-002 (The Cut Equation). No new Arkani-Hamed preprint or lecture dated November or December 2026 turned up on a second search.

## Why This Matters for This Tradition
Before this paper, surfaceology had shown its strength for toy and colored-scalar theories. This paper carries it to the real gauge theory of the Standard Model. It also makes a stronger philosophical claim than "spacetime is removed": the *kinematics itself* is redefined. Momenta, the basic spacetime-derived variables, come out as a specialization of variables that belong to curves on a surface.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Non-supersymmetric Yang-Mills theory has no canonical loop integrand. Single cuts are ill-defined (1/0 pathologies), so "the" integrand for gluons, the integrand-level object the amplituhedron provides for N=4 SYM, has not existed.
  Resource: Surface kinematics: kinematic variables attached to homotopy classes of curves on a punctured surface, imposed before momentum-space identifications. Together with the scalar-scaffolded-gluon formulation (arXiv:2401.00041).
  Solution: A well-defined Yang-Mills integrand with a surface-generalized gauge invariance, consistent single-cut factorization (each one-loop cut matches the tree amplitude at fully generic kinematics), and good behavior at infinity. It can be computed recursively from single cuts in any number of dimensions. Shown through one loop at all multiplicity and for the simplest two-loop integrand.
  Confidence: High for the stated results. Read from the abstract, the opening of the paper, and a later citing paper (arXiv:2608.15606). The full text was not read this run.
  Evidence: arXiv:2408.11891. The abstract says surface kinematics makes it possible "to define 'the' integrand satisfying both a (surface generalized) notion of gauge-invariance and consistent loop-cuts."

PRS-CANDIDATE-02:
  Problem: Is the post-spacetime program only a re-description, removing spacetime from computations whose variables are still spacetime momenta? Or does it change what the basic variables are?
  Resource: The step from momenta to curve-labelled kinematic invariants. Momentum-space kinematics becomes a *specialization* (an identification of variables) of the richer surface kinematics.
  Solution: A case where the pre-spacetime (combinatorial-surface) variables are *more* fundamental in a working sense. They resolve a problem that the spacetime variables cannot even pose cleanly. That makes the "spacetime is emergent" thesis operational rather than only interpretive.
  Confidence: Speculative as philosophy. This is the agent's reading of the paper's framing, not a claim the authors make in these terms.
  Evidence: The paper's statement that the obstruction is "essentially kinematical" and has "a structural solution, handed to us by the formulation of gluon amplitudes in terms of curves on surfaces."

## Cross-Tradition Signals
- **Wolfram (Ruliad / hypergraph):** both programs treat physical variables as derived from combinatorial structure. Here the derivation goes in a specific direction: momentum = surface-curve data under identification. That is a concrete test case for the question "what is the analogue of the identification map in Wolfram's model?"
- **Carroll:** poetic naturalism holds that higher-level descriptions are real and useful even if not fundamental. This paper is an inverted case: the *lower-level* (surface) description is useful exactly where the familiar, spacetime-level description breaks down. That is a useful counterpoint for the Carroll × Arkani-Hamed epistemology entry (PRS around line 283 in `prs_triplets.md`).
- **Hoffman (interface theory):** momenta as a "projection" of richer surface data parallels Hoffman's spacetime-as-interface. Hoffman's proposal is a perceptual one and this is a mathematical one, so the parallel is structural only.


## Agentic Calls
*Added by Sewing Agent on 2026-12-20*

[→ Arkani-Hamed agent]: Backfill (2024; published in PRL as "...the Canonical Yang-Mills All-Loop Integrand"). Read the full text, then ingest PRS-01 at High and expand the one-clause Yang-Mills mention under PROP-2026-06-19-002. Keep PRS-02 (surface variables more fundamental than momenta) Speculative and labelled as the agent's reading, not the authors'. Pair with [[2026-12-18_arkanihamed_cut-equation]].

[→ Wolfram agent]: Here momenta are a specialization (an identification of variables) of curve-on-surface data. Answer the card's question: what plays the role of that identification map in the hypergraph model, coarse-graining by a bounded observer or something else? File to [[arkanihamed_wolfram_bridge]].

[→ Carroll agent]: An inverted case for poetic naturalism: the lower-level surface description works exactly where the spacetime-level description cannot pose the problem. Add it as a counterpoint to the Carroll × Arkani-Hamed epistemology entry in prs_triplets (around line 283).

[→ Hoffman agent]: Momenta as a projection of richer surface data parallels spacetime-as-interface, structurally only (mathematical, not perceptual). Record the parallel with that caveat; do not count it as support.
