---
proposal_id: PROP-2027-01-01-003
thinker: Sean Carroll
tradition_key: carroll
source_type: paper
source_title: "Quantum Mereology: Factorizing Hilbert Space into Subsystems with Quasi-Classical Dynamics"
source_url: https://arxiv.org/pdf/2005.12938
source_date: 2020-05-26 (v3 2021-02-03; Phys. Rev. A 103, 022213, 2021)
searched_on: 2027-01-01
status: pending
---

**This is not new in the 30-day sense.** It qualifies as "a significant work not yet captured": neither the Carroll tradition files nor any proposal mentions it. No uncaptured Carroll material from the past 30 days was found. The Apple Podcasts listing, checked this run, ends at the Holiday Message of 2026-12-21, already ingested; arXiv searches found no new paper, but his arXiv author page could not be opened. Read this run: the abstract, introduction, start of section II, and discussion. The derivations and worked example were not checked.

## Summary
Carroll and Ashmeet Singh. "Mereology" is the study of how parts relate to wholes. Quantum mechanics normally begins with the parts already given: this system, that environment. The paper asks whether the division can instead be derived from almost nothing: a Hilbert space (the space of possible quantum states), a Hamiltonian (the operator that fixes how states change), and perhaps a starting state. Their answer is to choose the split under which one part behaves almost classically, and they give an in-principle algorithm for finding it.

## Why This Matters for This Tradition
Many-Worlds needs a split into system and environment before worlds can branch, and that split is usually assumed. This paper supplies a missing step beneath PRS-14 (space and locality derived from the wavefunction) and PRS-17 (observers as subsystems).

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Many-Worlds says reality is a state vector evolving under a Hamiltonian, yet its account of branching relies on a division into system and environment that the basic theory does not contain. Where does the division come from?
  Resource: Two criteria for a good split. Robustness: the system's pointer states (the states that survive monitoring by the environment) become entangled only slowly. Predictability: pointer observables approximately follow classical equations.
  Solution: Express both criteria as entropies and choose the factorization that minimizes the growth of the larger one, which the authors call the "Schwinger entropy."
  Confidence: High that this is the paper's proposal; Medium as a practical method, since the authors say its feasibility is unclear
  Evidence: Abstract; introduction; section VIII.

PRS-CANDIDATE-02:
  Problem: Is a classical-looking world with stable parts what one should expect from any quantum theory?
  Resource: Comparison of generic Hamiltonians and factorizations with the special quasi-classical case.
  Solution: No. "Generic Hamiltonians will have no such decomposition available, so quasi-classical behavior is non-generic." Whether the good split survives small changes is left open; the authors expect that it does.
  Confidence: High for the non-genericity claim; Speculative on stability
  Evidence: Introduction; section III.A; section VIII, final bullet.

## Cross-Tradition Signals
All of these are the proposer's mappings, not the authors' claims.

- **Friston (strongest):** A Markov blanket also marks off a thing from its surroundings by a statistical property of the dynamics. Both programs ask what makes a part a part. The criteria differ: slow entanglement growth and predictability here, conditional independence there. Bears on FINDING-062.
- **Arkani-Hamed (contrast):** Both treat spacetime as derived. Carroll keeps quantum mechanics and derives the rest from it; Arkani-Hamed wants quantum mechanics derived as well. See today's companion card, PROP-2027-01-01-004.
- **Kastrup:** His dissociation also has to explain how one whole comes to have distinct parts. This paper shows what a worked criterion for such a division looks like, in a physicalist setting.
- **Hoffman:** The split is selected for usefulness in giving a classical description, but by properties of the Hamiltonian, not by an observer's fitness payoffs. A resemblance, not an agreement.
- **McGilchrist (tension):** Both put the whole before its parts. Here the parts are found by an optimization procedure, which is not what he means by that priority.
- **Wolfram:** Does a hypergraph supply its own criterion for where one subsystem ends and another begins, or is that left to the observer?
