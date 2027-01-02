---
proposal_id: PROP-2027-01-01-005
thinker: Chris Fields
tradition_key: fields
source_type: paper
source_title: "Amplituhedra for generic quantum processes via the TQNN representation of UQC"
source_url: https://arxiv.org/abs/2509.19772
source_date: 2026-07-30 (v3; first posted 2025-09-24)
searched_on: 2027-01-01
status: pending
---

**This is not new in the 60-day sense.** It qualifies as "a significant work not yet captured": a search of `wiki/` for the arXiv number and title found nothing. It is a preprint by Fields, James F. Glazebrook, Antonino Marcianò and Emanuele Zappala; I did not check for a journal version. Read this run: the abstract, introduction, section 2.5, Theorem 1 with its proof, the end of section 4.5, section 4.6 (Theorem 2 with its proof) and the conclusion. The rest of sections 2 to 4, including the detailed constructions, was not read.

## Summary
The amplituhedron is Arkani-Hamed and Trnka's geometric object whose "volume" gives particle-scattering amplitudes in one special theory (planar N=4 supersymmetric Yang-Mills). Fields and colleagues argue that the idea is not limited to that theory. Any quantum computation can be run on a topological quantum neural network (TQNN, their model of computation built from spin networks), and they claim every such computation corresponds to an amplituhedron. If so, amplituhedra could represent any quantum process, not only particle collisions.

## Why This Matters for This Tradition
It is the first direct formal link in this wiki between the Fields program and Arkani-Hamed's, which until now shared only a general appeal to symmetry. It also carries the program's boundary-observer theme forward: an observer limited to its own boundary can read the same data as a computation or as a scattering event.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Amplituhedra were found for one highly symmetric theory. Do they exist for quantum processes in general?
  Resource: TQNNs as a universal model of quantum computation (Theorem 1), plus the "execution trace," the path a computation takes through its state space.
  Solution: Theorem 2: the execution trace of any quantum computation, on any input for which it is defined, is described by a unique amplituhedron, "and conversely." The result is stated to be independent of computer architecture.
  Confidence: Medium. It is a stated theorem, but under assumptions: gravity neglected, the Standard Model taken as complete, and pure initial states. Agent's worry, not the authors': the proof passes from "scattering and TQNNs can both compute f" to "this evolution has a unique amplituhedron" in a few lines, resting on constructions in sections 4.1 to 4.5 that were not checked here.
  Evidence: Section 4.6, Theorem 2 and proof, pp. 33-35.

PRS-CANDIDATE-02:
  Problem: Is there a fact, available to an observer, about whether a physical process is a computation or a scattering event?
  Resource: An observer confined to its boundary, choosing which reference frame (computational or scattering) to apply to the same outcomes.
  Solution: With no further information the observer can interpret the outcomes either way, and the two readings are related by a definite map. The authors call this the "operational indistinguishability of computation and scattering."
  Confidence: High that this is their claim
  Evidence: Section 2.5, Diagram 7; conclusion, p. 35.

PRS-CANDIDATE-03:
  Problem: Can one measure how far two observers share a frame of reference?
  Resource: The "edge complexity" of the amplituhedron associated with their exchange.
  Solution: It "potentially provides a measure of how similar the QRFs employed by A and B are — the extent to which they 'speak the same language'." The authors add that it cannot be observed from within the exchange itself.
  Confidence: Speculative (offered in the conclusion as a possible application, not derived or computed)
  Evidence: Conclusion, p. 36.

## Cross-Tradition Signals
Except where noted, these are the proposer's mappings.

- **Arkani-Hamed (strongest; the authors' own link):** The paper builds on Arkani-Hamed and Trnka directly and claims generality far beyond their theory. That bears on his Active Question 1, whether the amplituhedron idea reaches less symmetric theories. Today's companion card (PROP-2027-01-01-004) extends the geometry by explicit construction for one simple theory; this one argues from universality. The two kinds of support should not be merged. Nothing read here says whether Arkani-Hamed accepts the extension.
- **C2A2 core (flag):** Candidate 03 is a proposed measure of whether two parties "speak the same language," with the caveat that neither party can read it from inside the exchange. That is close to the detector idea: shared understanding between traditions may need an outside measure. The step from quantum reference frames to traditions is an analogy only.
- **Hoffman:** His program also seeks a map from its own dynamics to amplituhedra, through decorated permutations. Fields has co-authored with Hoffman, so this is a second route from a related group, not independent confirmation.
- **Carroll:** Today's companion card (PROP-2027-01-01-003) derives the split into system and environment from the dynamics. Here the authors say that whether generic processes are isolated enough to have well-defined amplitudes "remains an open question," which is the same gap seen from the other side.
- **Wolfram:** Both treat physical process as computation. Here computation is a reading applied by an observer, not the substrate.
