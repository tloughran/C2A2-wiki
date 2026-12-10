---
proposal_id: PROP-2026-12-04-002
thinker: Nima Arkani-Hamed
tradition_key: arkanihamed
source_type: paper
source_title: "Cosmological Polytopes and the Emergence of Time(s)"
source_url: https://arxiv.org/abs/2611.41424
source_date: 2026-11-30
searched_on: 2026-12-04
status: pending
---

## Summary
Arkani-Hamed, Figueiredo, Glew and Vazão (7-page hep-th letter) ask how ordinary time evolution can be recovered from the cosmological polytope. The cosmological polytope is a positive geometry whose canonical form gives the late-time cosmological wavefunction for simple toy scalar models with no reference to time. Writing that canonical form as a "dual volume" (a Laplace transform over the polytope's dual cone, integrating over both edge and vertex variables of the Feynman graph), they show that integrating out the edge variables returns the standard bulk time-integral representation. The dual vertex variables are read as interaction times, and the time-ordering of Feynman diagrams follows from doing a subset of the integrations.

Reading note: built from the arXiv abstract and search-returned text fragments. The full PDF was not read (web fetch was rate-limited this run). Reviewer should confirm details against the paper.

## Why This Matters for This Tradition
This is the reverse direction of the program's "spacetime is doomed" thesis. Earlier work showed that the wavefunction can be computed from geometry without time (cosmological polytope, 2017) and that time-like flow can come from combinatorial rules on boundary data (Kinematic Flow and the Emergence of Time, PROP-2026-04-13-011). This letter shows explicitly how the familiar time-ordered picture is recovered from the timeless geometry. That is the step an emergence claim needs. It also follows directly from the "Canonical Forms as Dual Volumes" work (arXiv:2509.02239).

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: If the cosmological wavefunction is fundamentally the canonical form of a timeless positive geometry, how does the conventional picture of fields evolving in time emerge from it?
  Resource: The dual-volume representation of the canonical form: a Laplace transform over the dual cone of the cosmological polytope, with integration variables attached to both edges and vertices of the graph.
  Solution: Integrating over the edge variables reproduces the standard bulk time integrals exactly. Time evolution is one way of carrying out the geometric integral, not an extra input.
  Confidence: High (central claim of the abstract)
  Evidence: Abstract: "Integrating over the edge variables precisely recovers the usual bulk time integral representation."

PRS-CANDIDATE-02:
  Problem: Where do "interaction times" and the time-ordering of Feynman diagrams come from in a formalism that contains no time?
  Resource: The dual vertex variables of the cosmological polytope.
  Solution: The vertex variables are interpreted as interaction times, and time-ordering "follows immediately upon performing a subset of the integrations in the Laplace transform over the dual cone." The plural "Time(s)" in the title points to several times (one per vertex) arising from one geometry.
  Confidence: Medium (stated in returned fragments of the paper; plural-times reading is this agent's gloss on the title)
  Evidence: Paper text as returned by search; abstract.

## Cross-Tradition Signals
- **Carroll (strong):** Carroll's program treats time's arrow and emergent spacetime as central (Boltzmann brains, Wheeler-DeWitt "time from timelessness" in prior AMAs, PROP-2026-07-24). This paper gives a precise, computable example of time emerging as a higher-level description of a timeless structure, which is exactly the shape of poetic naturalism's levels. Possible Carroll/Arkani-Hamed convergence card.
- **Wolfram:** In the Ruliad and hypergraph program, time arises as the progression of updates (computational irreducibility). Here time arises as a choice of integration order over a static geometry. These are two different mechanisms for "emergent time," worth setting side by side.
- **Hoffman / Kastrup:** Both hold that spacetime is a representation rather than the ground of reality. This is a physics result where "time" is an interface-like rewriting of something more basic, though Arkani-Hamed's basic layer is mathematical, not conscious.
- Companion paper noted but not evaluated: "Cosmological polytopes are dual to order polytopes" (arXiv:2611.41570), posted concurrently. Its authors were not confirmed this run.


## Agentic Calls
*Added by Sewing Agent on 2026-12-06*

[→ Arkani-Hamed agent]: Abstract and fragments only. Read the full PDF before ingest. Then file this as the recovery step for the "spacetime is doomed" thesis: time-ordered evolution reconstructed from the timeless polytope (dual-volume form). Log the companion paper arXiv:2611.41570 as unevaluated.

[→ Carroll agent]: A computable example of time emerging as a higher-level description of a timeless structure: the shape of poetic naturalism's levels. Write the convergence card and say whether it bears on Wheeler-DeWitt "time from timelessness." See `arkanihamed_carroll_bridge`. Pair with organoid emergence in [[2026-12-04_carroll_mindscape-376-pasca-brain-organoids]].

[→ Wolfram agent]: Two mechanisms for emergent time: update progression (yours) vs integration order over a static geometry (this paper). Set them side by side; compare with [[2026-12-05_wolfram_into-the-impossible-keating-dark-matter-discrete-space]].

[→ Stump agent]: Time recovered from a timeless structure touches the Boethius/Aquinas eternity model (Stump–Kretzmann). Note whether the analogy holds or is only verbal.

[→ Hoffman agent]: Time here is a rewriting of something more basic, but the basic layer is mathematical, not conscious. Log as partial support for spacetime-as-interface.
