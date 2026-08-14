---
type: analysis
up: "[[Concept-Transcript-Saliency]]"
extends:
  - "[[Analysis-Attention-Map-Visualization-2026-08-12]]"
derived_from:
  - "[[Analysis-Attention-Map-Visualization-2026-08-12]]"
  - "[[Experiment-Free-Rein-Transcript-Review-2026-08-06]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-owid-r6-1]]"
related:
  - "[[Scoring-Rubric]]"
  - "[[Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13]]"
tags: [analysis, saliency, attention, error-prediction, AUC, recompute, adaptive-compute, uncertainty]
---

# Analysis: Attention Predicts Error — AUC and Region-Targeted Recompute (2026-08-13)

## Question

Does agentic attention (mined from transcripts) predict *where the extractor errs*,
and can acting on it *fix* those errors without a human — or only alert one?

## Context

Follows the attention maps of [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12).
The naive demonstration (recompute recovers the missed points) is circular because
it uses ground truth to know what was missed; the point of this analysis is to
separate what is GT-free (the *action*) from what needs GT (the *scoring*).
Artifacts: `docs/saliency-experiment/` (FINDINGS.md, ROC, overlays).

## Analysis

### Attention is a region-level, not point-level, error predictor

For every ground-truth point: sample attention density there, label recovered/missed,
compute AUC of attention → P(miss).

| chart | GT pts | misses | AUC |
|---|---|---|---|
| el-94 (aedes-aegypti-2014) | 75 | 8 | 0.534 |
| life-exp (owid-r6-1) | 165 | 54 | 0.567 |
| **pooled** | 240 | 62 | **0.541** |

AUC ≈ 0.54 is barely above chance. Misses **cluster** in high-attention zones
(el-94's 8 misses all sit in the single hottest blob), but those zones are dominated
by correctly-recovered points, so attention cannot discriminate the individual
failures.

![el-94 misses in the hottest attention zone](assets/saliency-2026-08-13/el94_attention_vs_miss.png)

*el-94: attention heatmap with GT points (green = recovered, red = missed). Every miss sits in the hottest zone, yet the zone is full of recovered points — hence AUC ≈ 0.53.*

![Attention→miss ROC](assets/saliency-2026-08-13/attention_error_ROC.png) **Consequence: per-point uncertainty and per-point compute allocation are
NOT justified; the signal is region-level.** (Caveat: attention reconstructed from
broad zoom crops; a finer effort signal — revisits, zoom depth — might discriminate
better.)

### Region-targeted recompute fixes the errors — GT-free action

el-94's 8 misses lie in one fused band (day 30–40). Recomputing ONLY that region at
6× resolution with a dedicated shape-based detector:

- recovered **8 / 8** of the original misses
- **precision 100%** (32/32 new markers match a real GT point; 0 hallucinations)
- **recall 0.893 → 1.000**

The misses were a *resolution artifact* — three marker types fuse at native scale
and separate at 6×. The attention map only had to say *where* to spend the expensive
pass (~5% of the image). The action needs no GT; only this measurement of success
does.

![el-94 fusion band at 6x](assets/saliency-2026-08-13/el94_fusion_zoom.png)

*The hot band at 6×: the three marker types (black circles, gray squares, open diamonds) that fuse at native resolution become separable — a resolution artifact, not lost information.*

![el-94 recompute detections](assets/saliency-2026-08-13/el94_recompute_overlay.png)

*The dedicated recompute's detected markers on the fusion band; all 8 original misses recovered, 0 hallucinations.*

### The recompute recovers perception difficulty, not structural

Applying the same recompute to life-exp's dense scatter (per-hue splitting at 5×):

| chart | difficulty class | misses | recovered | rate |
|---|---|---|---|---|
| el-94 (aedes) | Perception (resolution-limited fusion) | 8 | 8 | **100%** |
| life-exp (owid) | Structural (occlusion + density) | 54 | 20 | **~37%** |

Structural misses resist recompute: same-color dots fully behind a larger opaque
bubble contribute no distinct pixels, so nothing recovers them at any resolution.
The 37% (not 0%) is ~20 misses that were actually resolution-limited (perception)
hiding inside a structural chart. This validates the recoverability prediction of the
[difficulty taxonomy](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13).
(Caveat: dense-bubble point-matching is unreliable — recompute total even dropped
132→124 while recovering 20 specific misses — so treat life-exp's number as
approximate; the robust result is the *contrast direction and magnitude*.)

## Conclusion

Attention's usable value is **region-level adaptive test-time compute**: it localizes
the hard region cheaply and GT-free; recomputing that region at higher
resolution/effort fixes real errors automatically (el-94 +0.107 recall) — the "not
just alerting a human" answer. But it only helps for *resolution-limited* (perception)
misses; *structural* (occlusion, sub-threshold) misses are unrecoverable regardless
of effort, and the two are lexically distinguishable in the transcript before any
recompute. Point-level uses (per-point uncertainty/compute) are not supported (AUC
~0.54).

## Open follow-ups

- **GT-free success metric**: replace "recovered vs GT" with consensus tightening
  across independent passes, removing GT from the loop entirely.
- **Corpus-wide replication**: recompute distribution of recall gains; the recompute
  result is n = 2 charts.
- **Finer effort signal**: revisit/backtrack counts instead of crop coverage, to test
  whether point-level AUC rises above 0.54.

## See also

- [Concept: Transcript Saliency](Concept-Transcript-Saliency) — the hub this analysis sits under
- [Analysis: Difficulty Taxonomy 2026-08-13](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13) — the perception/structural split whose recoverability this validates
- [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — the attention maps sampled here
- [Scoring Rubric](Scoring-Rubric) — the TP/FN matching used to define misses and measure recovery
