---
type: concept
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Analysis-Attention-Map-Visualization-2026-08-12]]"
  - "[[Analysis-Attention-Predicts-Error-2026-08-13]]"
  - "[[Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13]]"
  - "[[Experiment-Free-Rein-Transcript-Review-2026-08-06]]"
tags: [concept, saliency, attention, difficulty, effort, transcript-mining, uncertainty, research-direction, human-alignment]
---

# Concept: Transcript Saliency

An agent's transcript is a **saliency map over the task**: it records where the
model directed attention and concentrated effort. Mining it recovers a GT-free map
of **difficulty**. This page is the hub for the project's saliency investigation
(2026-08-05 → 2026-08-13); the specific measurements live in the linked analyses.

## The core idea

"Saliency" here is stripped of its visual baggage and defined over any task
structure — image regions, code, reasoning steps, a search space. The operation is
always the same: **mine where the process dwelt** (revisits, retries, backtracks,
self-corrections, zoom crops, tokens spent). The chart attention maps
([Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12))
were this over image tiles; the [difficulty taxonomy](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13)
is this over the extraction transcript. Effort is the coordinate-free
generalization of visual attention.

## What the investigation established (measured)

- **Attention is surgical, and reconstructable.** Free-rein extraction concentrates
  zoom-attention on local ambiguity (el-94's marker/curve fusion band), recovered
  post-hoc from saved crops. See [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12).
- **Attention is a region-level, not point-level, error signal.** Attention→miss
  AUC ≈ 0.54 pooled (el-94 0.53, life-exp 0.57): misses cluster in hot regions, but
  those regions are dominated by correct points, so attention cannot pick the
  individual failures. See [Analysis: Attention Predicts Error 2026-08-13](Analysis-Attention-Predicts-Error-2026-08-13).
- **Region-targeted recompute fixes perception difficulty.** Recomputing el-94's
  high-attention fusion band at 6× recovered 8/8 misses (recall 0.893 → 1.000, 0
  hallucinations), no human, no GT needed to act. Same page.
- **Difficulty is three-class and lexically self-labeling.** The transcript's own
  words split difficulty into Perception ("PITFALL/iteration" → fixable), Structural
  ("unrecoverable/hidden" → not fixable), Semantic ("convention/interpolated" → a
  choice). See [Analysis: Difficulty Taxonomy 2026-08-13](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13).
- **The taxonomy predicts recoverability.** Same recompute recovers 100% of
  perception misses (el-94) but only ~37% of structural misses (life-exp), the floor
  being genuine occlusion — "no pixels to recover." **Structural difficulty is
  operationally "the miss that survives recompute."**

## The natural-image demo (why it generalizes)

Applied to a photo ("find the turkeys", `docs/saliency-experiment/`): the search
crops form a behavioral saliency map; **A − D** (attention minus detection) cancels
the targets and leaves the *process gold* — attention spent on decoys (a log, a moss
patch: ~92% of the residual mass) and cold, never-attended regions. Shows the method
is not chart-specific and that the informative signal is the process, not the answer.

![A minus D: attention vs detection on the turkey image](assets/saliency-2026-08-13/attention_minus_detection.png)

*A (attention/process, from the crops inspected) vs D (detection, where the turkeys are) vs A−D. Red = attention with no target (the log, the moss patch); blue = target found with little dedicated effort. The residual isolates the process from the answer.*

Honest framing: this is **behavioral** saliency (where the model chose to look,
GT-free), not gradient/encoder-internal saliency. The action (flag the region) is
GT-free; only the *scoring* of the recompute used GT.

## The general theory and research direction

Effort-saliency applies beyond vision: **code** (retries, re-reads, failed tests vs
human churn / review-comment density), **reading** (AI re-reads vs human eye-tracking
regressions — the same construct), **reasoning** (backtracks). Both AI-effort and
human-effort are noisy estimators of one latent — **intrinsic difficulty** — so
their agreement validates both and lets the cheap AI trace proxy the expensive human
study. The development loop itself (hypothesis → run → mine → recalibrate) is
effort-saliency-guided iteration: **effort is the gradient you descend when there is
no loss.**

Toward a paper: *the transcript is a saliency map, and computational effort aligns
with human cognitive effort across modalities — a GT-free difficulty instrument.*
Threats to validity: faithfulness (effort vs verbosity), harness-dependence (crop
tool affordances shape the map), behavioral ≠ internal, and single-pass variance.
Proposed GT-free validations: agreement with human saliency, attention predicts
inter-pass disagreement, and causal occlusion (perturb the salient region → answer
changes).

## Scope / honesty

Mostly single-chart, single-pass, n small; a **research program**, not a finished
result. Effort-magnitude proxies (transcript bytes) conflate struggle with
verbosity. Every numerical claim above is tagged to its corpus in the linked pages.

## See also

- [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — the vision-specific method (zoom crops → heatmap) this generalizes
- [Analysis: Attention Predicts Error 2026-08-13](Analysis-Attention-Predicts-Error-2026-08-13) — the AUC + recompute measurements
- [Analysis: Difficulty Taxonomy 2026-08-13](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13) — the perception/structural/semantic categorization + recoverability validation
- [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — the transcripts all of this mines
