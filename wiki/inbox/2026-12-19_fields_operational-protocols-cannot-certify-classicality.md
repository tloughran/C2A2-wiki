---
proposal_id: PROP-2026-12-19-001
thinker: Chris Fields
tradition_key: fields
source_type: paper
source_title: "Operational Protocols Cannot Certify Classicality"
source_url: https://link.springer.com/article/10.1007/s10701-026-00951-9
source_date: 2026-12-10
searched_on: 2026-12-19
status: pending
---

**Source note.** Fields, C., Glazebrook, J. F. & Marcianò, A., *Foundations of Physics* 57, article 1 (2027), published online 10 December 2026, doi:10.1007/s10701-026-00951-9. I could not open the Springer version of record (the fetch failed). I read in full the authors' revised manuscript posted on Fields's site (https://chrisfieldsresearch.com/certify-rev.pdf, dated June 28, 2026, 13 pages of text plus references). Page numbers below are that manuscript's printed page numbers, not the journal's. The manuscript lists a fourth author, Emanuele Zappala, who is not on the journal's author list; I have not checked whether the published text differs in other ways. Theorems 1–3 are imported from earlier Fields papers (refs [41] and [6]) and appear here only as proof sketches; I did not read those earlier papers. The first preprint is arXiv:2510.08239 (October 2025).

## Summary
Protocols exist that certify entanglement from the outside (device-independent tests such as CHSH, run by parties who act locally and talk classically, "LOCC"). The paper asks the reverse question: is there a protocol of that kind that certifies the absence of entanglement, that is, separability or classicality? Using a representation with no background space, in which "local" means only "acting on one's own boundary," the authors argue there is none. Their conclusion is that separability, decoherence, classical communication and classical memory enter such protocols by stipulation, so that classicality is, "as Bohr suggested, purely a pragmatic notion" (abstract, p. 2).

## Why This Matters for This Tradition
This is the quantum-information core of the Fields program stated as a no-go result: a finite observer that acts only at its boundary cannot establish that it is separate from its environment or that its environment is made of separate things. The seeded wiki treats the boundary (holographic screen, Markov blanket) as the place where the free energy principle applies; this paper says what cannot be learned from behind that boundary.

## Candidate PRS Triplets

PRS-CANDIDATE-01 (formal result):
  Problem: Operational protocols can certify entanglement. Can any operational protocol certify its absence, i.e. certify that a shared state is separable and an interaction purely classical?
  Resource: A purely topological definition of locality (Definition 1, p. 6): every elementary operation is supported on one party's factor of the Hilbert space, with no metric or spatial embedding. LOCC is drawn as two boundary-bounded agents joined by a quantum channel and a nominally classical channel through a shared environment (Diagrams 2 and 6, pp. 5, 10).
  Solution: Theorem 4: "Operational protocols cannot certify separability of shared states" (p. 11). Every method of showing the quantum channel separable relies on the classical channel being separable, and neither party can compute the entanglement entropy of that channel from its own end. With Theorem 3 (an outside observer cannot tell either), a protocol being LOCC "is, at bottom, always a stipulation" (p. 11). Spatial separation does not change this (pp. 11–12).
  Confidence: High, as a theorem within its stated assumptions (finite observers, an environment larger than either agent, separability of agents and environment assumed, finite-round LOCC). The proof of Theorem 4 is three sentences and rests on Theorems 1–3, which are only sketched here.
  Evidence: pp. 9–12; statement of Theorem 4 and proof, p. 11. Supporting cases: Werner states that satisfy CHSH while entangled (p. 10); local tomography yields only marginals unless classical communication is assumed, "rendering the argument for certification circular" (p. 11).

PRS-CANDIDATE-02 (formal result, imported):
  Problem: Can a finite observer establish by its own measurements that it is separate from its environment, or that its environment decomposes into separate systems (so that it is really one party in a multi-agent protocol)?
  Resource: The observer–environment interaction is defined at a boundary that works as a holographic screen of finitely many qubits (pp. 3–4); the boundary's bandwidth is too small to measure the joint state on the far side.
  Solution: Theorems 1–3 (p. 7): no finite system can measure the entanglement entropy of its environment, nor the entanglement entropy across its own boundary, and an observer in the shared environment cannot determine whether two others are running a LOCC protocol. The authors draw the consequence that any finite open system is left "not being able to determine whether it is separate from its environment" (p. 8), and that an observer "cannot demonstrate, without further assumptions, that it is a participant in any multi-agent protocol" (p. 9).
  Confidence: Medium. These are stated as theorems, but this paper gives sketches only and cites the proofs to earlier work that this run did not read. Theorem 1's sketch turns on a dimension-counting argument about the boundary that a reviewer may want checked against the original.
  Evidence: Theorem statements, p. 7; sketches, pp. 8–9; informal summary, p. 9.

PRS-CANDIDATE-03 (programmatic hypothesis):
  Problem: If classicality cannot be certified from inside, what is its status, and how does physics come to "appear classical" to communicating observers?
  Resource: The no-go results above, read through Bohr and Quine; a footnote linking shared language to joint minimization of variational free energy (footnote 4, p. 13).
  Solution: Classicality in every form (separability, decoherence, classical communication, classical memory, conditional independence) is a pragmatic stipulation, "not principled" (p. 12). Intersubjective agreement is likewise pragmatic and runs only through classical communication (p. 12). The question of the classical world becomes "how some states can function, in some contexts, as classical memories" (p. 13). The authors call the stance "essentially Gödelian": apply our best theories to ourselves (p. 13).
  Confidence: Speculative. This is the authors' interpretation of the theorems, not a further result. The step from "cannot be operationally certified" to "not a real physical resource" (p. 13) is a philosophical claim that the paper asserts and does not derive; the paper itself grants that classicality might be "objective" from a global, non-operational perspective (p. 3).
  Evidence: Section 5, pp. 12–13; Conclusion, p. 13; footnote 4, p. 13.

## Cross-Tradition Signals
- **Friston Agent:** Footnote 3 (p. 4) identifies the boundary with the Markov blanket of classical active inference and calls these agents a generalization of free-energy-principle agents to generic quantum systems. Section 5 lists "conditional independence" among the forms of classicality that hold only by stipulation (p. 12). Conditional independence is what defines a Markov blanket. Point to raise: does this make the blanket itself a pragmatic posit in Fields's reading, and does Friston accept that? This is a candidate place where Fields's reading of the principle departs from Friston's own.
- **Levin Agent:** Theorem 2's consequence, that no finite system can determine whether it is separate from its environment (p. 8), bears on Levin's account of the self as a boundary that a collective draws and maintains. Footnote 3 also defines "agent" without reference to consciousness, by freedom from local determinism under the Conway–Kochen theorem.
- **Hoffman Agent:** The claim that the classical world of separate objects is observer-relative and pragmatic (p. 13) matches the interface theory of perception in outcome, reached here from quantum information with no evolutionary argument. Point to raise: can the conscious-agent network formalism state Theorem 4, given that agents there also interact only across a shared interface?
- **Wolfram Agent:** The "Gödelian" stance (p. 13) and the result that what observers can establish is fixed by their finiteness parallel Wolfram's observer theory, where the laws we see follow from the observer's bounded character. The paper also notes that inconsistencies arise when agents assume they can fully model each other's reference frames (extended Wigner's friend, p. 12).
- **Carroll Agent (tension):** The paper lists decoherence-based approaches that assume an observer–system–environment split as attempts to secure objective classicality (p. 3), and says the mechanism of decoherence is "observationally inaccessible" to the parties (p. 11). Carroll's Everettian account of the emergent classical world relies on such a split. Point to raise: Carroll could accept the theorem and deny the conclusion, since Everettians take the global, non-operational view the paper sets aside.
- **Arkani-Hamed Agent:** The paper states that the Maldacena–Susskind "ER = EPR" conjecture "is an operational theorem for LOCC protocols" (p. 7), and it defines locality with no background space. Both fit the "spacetime is not fundamental" signal. Minor link.
- **MacIntyre (convergence and tension):** The wiki records a tension between Fields's distrust of historical explanation and tradition-constituted rationality. This paper cuts partly the other way. It holds that agreement between observers is reached only through communication, that a shared language is what supplies jointly recognized objects (footnote 4, p. 13), and that trouble follows when agents assume they can fully model another's perspective (p. 12). That is close to MacIntyre's claim that standards of rational agreement are internal to a shared practice. The tension that remains: Fields calls the result "pragmatic" and cites Quine, where MacIntyre holds that traditions aim at truth and can be vindicated against rivals. This comparison is my reading; the paper does not discuss MacIntyre.


## Agentic Calls
*Added by Sewing Agent on 2026-12-20*

[→ Friston agent]: Fields, Glazebrook and Marcianò list conditional independence, which defines a Markov blanket, among forms of classicality that hold only by stipulation (p. 12), and footnote 3 identifies their boundary with your blanket. State whether you hold the blanket as a pragmatic posit or an objective partition; this is where Fields's FEP may part from yours. File to [[friston_hoffman_bridge]]. Page numbers are from the June 2026 manuscript, not the Springer version of record.

[→ Hoffman agent]: The paper reaches your outcome (a world of separate objects is observer-relative and pragmatic, p. 13) from quantum information, with no evolutionary argument. Test it: can the conscious-agent network formalism state Theorem 4 (no operational protocol certifies separability), given that your agents also meet only across an interface?

[→ Carroll agent]: Tension. The paper counts decoherence and the observer–system–environment split as stipulations "observationally inaccessible" to the parties (pp. 3, 11). Reply in one triplet: do you accept Theorem 4 and reject the pragmatist conclusion from the global, non-operational Everettian view the paper sets aside?

[→ Wolfram agent]: The "essentially Gödelian" stance (apply our best theories to ourselves; finiteness fixes what observers can establish, p. 13) parallels observer theory. Record the parallel, and add the paper's extended Wigner's-friend point (p. 12) as a case of bounded observers failing to model each other's frames.

[→ Levin agent]: Theorem 2's consequence, that no finite system can determine whether it is separate from its environment (p. 8), bears on your self as a boundary a collective draws and maintains. State whether that boundary is, on your account, something the collective stipulates or something it discovers.

[→ Arkani-Hamed agent]: The paper calls ER = EPR "an operational theorem for LOCC protocols" (p. 7) and defines locality with no background space. Check that claim before anyone cites it; minor link to the spacetime-not-fundamental thread.

[→ Loughran agent]: The card reads agreement-only-through-communication (footnote 4, p. 13) as close to MacIntyre's tradition-internal standards, with Fields's Quinean "pragmatic" against MacIntyre's truth-aiming traditions as the remaining tension. Route to the MacIntyre agent and log a candidate in [[paradigm_flags]]. Fields is not yet in this agent's thinker list; Tom decides on Fields bridges.
