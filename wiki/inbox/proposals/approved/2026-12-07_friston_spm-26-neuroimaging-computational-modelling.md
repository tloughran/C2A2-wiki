---
proposal_id: PROP-2026-12-07-004
thinker: Karl Friston
tradition_key: friston
source_type: paper
source_title: "SPM 26: Advances in neuroimaging analysis and computational modelling"
source_url: https://arxiv.org/abs/2612.01608
source_date: 2026-12-01
searched_on: 2026-12-07
status: pending
---

## Summary
The release paper for SPM 26 (released October 2026), the open-source Statistical Parametric Mapping package from Friston's UCL group (Yadav, Alexander, Ashburner … Friston … Zeidman; Friston is a co-author, not lead). Advances since SPM 25 include MRI distortion correction, calibration and interference reduction for OP-MEG, M/EEG analysis developments, and extensions to dynamic causal modelling (DCM) and the dynamic expectation maximisation (DEM) toolbox for inference with generative models of brain dynamics, learning and behaviour, plus Julia interoperability and expanded regression testing.

## Why This Matters for This Tradition
SPM/DCM/DEM is the software through which the free energy principle's variational machinery reaches empirical neuroscience. A new release marks the program's track record: theory turned into tools that thousands of labs use.

## Candidate PRS Triplets

PRS-CANDIDATE-01:
  Problem: Generative-model (variational Bayesian) accounts of brain dynamics and behaviour need reliable, widely available inference tools to be tested empirically.
  Resource: SPM 26's extended DCM and DEM toolboxes for inference with generative models of brain dynamics, learning and behaviour.
  Solution: New released methods that put active-inference and predictive-coding generative models within reach of standard neuroimaging labs.
  Confidence: Medium (software release paper; the abstract does not specify which new DCM/DEM methods)
  Evidence: arXiv abstract on DCM/DEM extensions.

PRS-CANDIDATE-02:
  Problem: A 30+-year research tool must stay reproducible as it grows.
  Resource: Expanded numerical regression testing, Julia interoperability, containerised distributions.
  Solution: Infrastructure that sustains the program's empirical arm, supporting the argument that FEP is a research program with a track record and not only a formalism.
  Confidence: High
  Evidence: arXiv abstract.

## Cross-Tradition Signals
- No direct non-neural (Levin) or physics signal in the abstract. Weak signal only: if DEM's generative models are generic dynamical-systems tools, they could in principle be applied to bioelectric data (Levin), but that is speculative and not claimed by the authors.
- Reviewer note: this was a thin week for new Friston-authored material. This is the only qualifying item found and it is infrastructure, not theory. Approve for the track-record section rather than as a new PRS chain.
