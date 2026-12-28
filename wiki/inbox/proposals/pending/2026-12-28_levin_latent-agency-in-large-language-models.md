---
proposal_id: PROP-2026-12-28-001
thinker: Michael Levin
tradition_key: levin
source_type: paper
source_title: "Latent Agency in Large Language Models"
source_url: https://www.preprints.org/manuscript/202612.1776
source_date: 2026-12-16
searched_on: 2026-12-28
status: pending
---

## Summary
A position preprint (not peer-reviewed) by Witkowski, Doctor, Colognese, Ishihara and Levin (senior author). It argues that the visible assistant may be the wrong unit of analysis for a language model, and proposes a testable hypothesis: "persistent quasi-agents", semi-stable, goal-driven sub-entities beneath the conversational layer. The authors state that they do not report detecting any. They set out criteria, a five-part test program, and an alignment proposal in which coherence comes from a shared orientation of care rather than from memory.

**Read:** a tool-extracted summary covering about 85% of the page (the end of the appendix and references was not read). Figures below should be checked against the paper before ingestion.

## Why This Matters for This Tradition
It carries Levin's multiscale-agency method into AI interpretability, with an operational test in place of an assertion. It also extends the existing alignment thread (PRS-40/41, 54/55, 90/91) by asking *what* inside a model would need aligning.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Alignment and evaluation target the conversational persona, but if goal-directed organization exists below that layer, aligning the persona may not be enough.
  Resource: The "quasi-agent" as a graded, operational notion: it makes a selective causal contribution to behavior, adapts its means to a goal when circumstances change, and predicts or explains better than feature, circuit or persona accounts.
  Solution: Turns "are there agents inside the model?" into a comparative causal test, with rival non-agentic explanations specified. No detection is claimed.
  Confidence: Medium (clear framework; hypothesis untested)
  Evidence: The authors write: "We do not report a detection of quasi-agents."

PRS-CANDIDATE-02:
  Problem: When a system carries two separable goals, does that show there are two planners inside it?
  Resource: Exploratory experiments on small recurrent networks holding two delivery goals, plus a deliberately built single-planner comparison.
  Solution: A negative methodological result. The goals could be edited independently in about half of cases (48.8% at 32 units, 55.5% at 64), but a single planner with separate memory entries passed all 1,024 episodes. Separable goals therefore do not establish separate agents.
  Confidence: Medium (exploratory, small samples, no preregistration; a companion test on a small language model failed its own screen)
  Evidence: Appendix results; the authors call the single-planner case a constructive counterexample.

PRS-CANDIDATE-03:
  Problem: How can a system without persistent memory have a coherent identity or stable values?
  Resource: The bodhisattva vow, modelled as a "constitutive attractor": care as the default direction of the dynamics rather than a remembered rule.
  Solution: Coherence through consistent orientation rather than biographical memory, with alignment aimed at default dynamics.
  Confidence: Speculative
  Evidence: The authors label this a modelling analogy and call real attraction in a computational system an open empirical question.

## Cross-Tradition Signals
- **C2A2 (strong):** bears on AI membership in traditions. If orientation rather than memory can carry identity, an AI member's standing might rest on stable orientation to a tradition's goods. MacIntyre would press the opposite point, since for him identity is narrative. This is a real disagreement worth recording, not smoothing over.
- **Friston:** the paper cites Markov-blanket individuality but says blanket evidence alone does not establish boundaries or goals. Relevant to FINDING-062 and CROSS-202.
- **Hawkins:** many semi-independent units beneath one output resembles the Thousand Brains picture. (My inference, speculative.)
- **Hoffman / Kastrup:** sub-agents within one system invite comparison with conscious-agent composition and dissociation. (My inference, speculative.)

## Reviewer Note
The paper discloses that ChatGPT and Codex assisted with experiments, drafting and literature search. It also cites work on Claude, the model family writing this card.
