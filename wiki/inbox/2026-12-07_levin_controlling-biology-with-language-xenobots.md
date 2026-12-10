---
proposal_id: PROP-2026-12-07-002
thinker: Michael Levin
tradition_key: levin
source_type: paper
source_title: "Toward Controlling Biology with Language: Offline Learning of Prompt-Conditioned Interventions for Cells, Organoids, and Biobots"
source_url: https://arxiv.org/abs/2610.02247
source_date: 2026-09-30 (v1); v2 revised 2026-11-09
searched_on: 2026-12-07
status: pending
---

## Summary
Le, Blackiston, Levin and Bongard ask whether natural language can become an interface to living matter. Re-tracking 155 archived xenobot recordings under a single electrical pulse of varying duration, they separate behaviours the pulse controls (longer pulses stop bots; short pulses leave them moving) from those it does not (turning direction, starting from rest). A blind multimodal language-model "critic" scores each bot against 176 instructions; a prompt-to-intervention model trained only on critic scores maps unseen instructions, including negations, to the correct dose range on unseen bots, matching a model trained on measured labels.

## Why This Matters for This Tradition
It is a concrete step on Levin's "persuadability" axis: a calibrated language interface that issues instructions to a synthetic living agent, and that explicitly *refuses* instructions for behaviours the intervention cannot set. It also shows Levin's lab using AI as a translation layer between human intentions and non-neural agents.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Stimuli applied to cells have no fixed linguistic meaning, and every instruction–outcome pair costs a wet-lab experiment, so there is no language interface to living matter.
  Resource: An existing archive of 155 xenobot recordings, re-tracked by two methods, plus a blind multimodal LLM critic scoring behaviour against 176 instructions.
  Solution: A prompt-to-intervention model trained on critic scores alone generalizes to unseen instructions and bots as well as one trained on measured labels — language control from archived data, no new experiments.
  Confidence: High (preprint; quantitative claims stated in abstract)
  Evidence: arXiv abstract, v2.

PRS-CANDIDATE-02:
  Problem: Interfaces to biological agents risk over-claiming control ("hiding" what an intervention cannot do).
  Resource: Dose-response decomposition into controllable vs. uncontrollable behaviours for a single-pulse stimulus.
  Solution: A "calibrated, refusing" interface that identifies the three behaviours a pulse can set and declines the rest — an empirical map of the agent's persuadability under one tool.
  Confidence: High
  Evidence: Abstract's final sentence and controllable/uncontrollable findings.

## Cross-Tradition Signals
- **Friston:** Pulse-as-intervention mapped to instruction is a policy-selection problem; the LLM critic acts as a learned likelihood over behaviour — an active-inference framing is available but not used by the authors (Speculative).
- **Wolfram:** Language → intervention → morphospace behaviour is an instance of computational irreducibility being tamed only locally (only 3 behaviours controllable).
- **C2A2 / AI alignment:** A "refusing" interface that states what it cannot control is a small, concrete model of honest capability disclosure — worth flagging to the master wiki.
