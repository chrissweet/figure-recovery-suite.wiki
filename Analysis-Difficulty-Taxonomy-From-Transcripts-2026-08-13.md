---
type: analysis
up: "[[Concept-Transcript-Saliency]]"
extends:
  - "[[Analysis-Attention-Map-Visualization-2026-08-12]]"
supports:
  - "[[Concept-Transcript-Saliency]]"
derived_from:
  - "[[Experiment-Free-Rein-Transcript-Review-2026-08-06]]"
  - "[[Analysis-Attention-Map-Visualization-2026-08-12]]"
related:
  - "[[Scoring-Rubric]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [analysis, difficulty, effort-saliency, transcript-mining, taxonomy, recompute, uncertainty, methodology]
---

# Analysis: Difficulty Taxonomy from Transcript Mining (2026-08-13)

## Question

Treating "difficulty" as the lens, what kinds of difficulty do the extraction
transcripts actually contain, and can they be categorized into a taxonomy that is
useful GT-free? Generalizes [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12)
from spatial attention to **effort allocation over the task** — the transcript as
a saliency map whose peaks are where the process concentrated iteration and
struggle.

## Context

Mined the 4 free-rein subagent transcripts ([Experiment: Free-Rein Transcript
Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06)) plus the
el-94 fusion-band recompute, for difficulty markers (PITFALLs, self-corrections,
iterations, honest abandonment). Evidence is the agents' own trajectory
annotations, corroborated by raw-transcript byte magnitude as an effort proxy.
Full write-up and artifacts: `docs/saliency-experiment/difficulty-taxonomy.md`.

## Analysis

### The distinguishing effort-signature

The transcript's own language separates three difficulty classes:

- **Perception** difficulty → "PITFALL / BUG / iteration / self-correction" →
  effort spent *and it converged*. Fixable.
- **Structural** difficulty → "unrecoverable / omitted / hidden / below threshold
  / NOT fabricated" → effort spent, *abandoned honestly*. Not fixable with effort.
- **Semantic** difficulty → "convention / interpolated / series identity" → a
  *decision*, not a struggle.

### Taxonomy (grounded in the transcripts)

| super-class | category | example (chart) | effort-fixable? |
|---|---|---|---|
| Perception | Contaminant rejection (legend swatch/dot leak) | grouped-bar, el-94 | yes (re-mask) |
| Perception | Threshold-vs-fill (green fill read as dark) | grouped-bar | yes (re-threshold) |
| Perception | Colored-label confusion (labels match marker color) | life-exp | yes (morphology) |
| Perception | Color separation (China navy == UK steel, antialiased) | annual-co2 | yes, 5 iterations |
| Perception | Overlap/fusion, resolution-limited | el-94, life-exp | yes (recompute 8/8 at 6x) |
| Structural | Occlusion (marker hidden behind marker/bubble) | el-94, life-exp | no (info absent) |
| Structural | Sub-threshold / faint signal | annual-co2, life-exp | no |
| Structural | Resolution floor (finer than pixels) | annual-co2 | no |
| Semantic | Calibration edge-case (clipped outer tick labels) | annual-co2 | yes (one-time) |
| Semantic | Convention ambiguity (categorical x-offset, series identity) | grouped-bar, life-exp | choice |
| Semantic | Gap-filling decision (PCHIP / model interpolation) | el-94 | choice |

### Effort ranking (raw-transcript byte magnitude)

el-94 **4.4 MB** > life-exp 3.0 MB > annual-co2 0.8 MB > grouped-bar 0.4 MB; the
el-94 fusion-band recompute alone was **10.7 MB** — the hardest single sub-task in
the project. Effort concentrates on **overlap/fusion** and **color separation**,
i.e. the perception class.

## Conclusion

**The transcript separates difficulty that effort can fix (perception) from
difficulty that effort cannot (structural), GT-free, before any scoring.**
Perception difficulties burn iterations and *converge*; structural difficulties
burn iterations and *terminate in "unrecoverable."* Deployable consequence: route
recompute/compute to the perception ("PITFALL/iteration") regions, not the
structural ("unrecoverable") ones. This predicts *when* attention-directed
recompute works: it recovered **8/8** of el-94's resolution-limited fusion misses
(recall 0.893 -> 1.000, `docs/saliency-experiment/FINDINGS.md`), and would not
recover life-exp's occluded-under-bubble misses — the two are lexically
distinguishable in the trace. Note the companion measurement: attention density is
a **region-level** difficulty signal, not point-level (attention->miss AUC ~0.54,
near chance), so target regions, not individual points.

## Validation (measured 2026-08-13)

The recoverability prediction was tested: the same dedicated high-res recompute was
applied to a perception case and a structural case ([Analysis: Attention Predicts
Error 2026-08-13](Analysis-Attention-Predicts-Error-2026-08-13)):

| chart | class | misses | recompute recovered | rate |
|---|---|---|---|---|
| el-94 (aedes) | Perception (resolution-limited fusion) | 8 | 8 | **100%** |
| life-exp (owid) | Structural (occlusion + density) | 54 | 20 | **~37%** |

Confirmed: effort fixes perception, not structural. The ~37% floor is genuine
occlusion ("no distinct pixels to recover"); the recovered ~20 were perception
misses hiding inside a structural chart. Operational definition: **structural
difficulty is "the miss that survives recompute."** (Caveat: dense-bubble matching
is noisy; the robust result is the 100% vs ~37% contrast, not the exact number.)

## Open follow-ups
- **Generalize beyond vision**: the same effort-mining applies to code (retries /
  churn) and reading (re-reads / dwell); alignment with human effort traces
  (review-comment density, reading-time) is the path to a saliency paper.
- **Faithfulness**: byte-magnitude conflates genuine struggle with verbosity /
  tool-output; needs a cleaner per-unit effort metric (normalized backtracks).

## See also

- [Concept: Transcript Saliency](Concept-Transcript-Saliency) — the hub; this taxonomy is its difficulty-categorization arm
- [Analysis: Attention Predicts Error 2026-08-13](Analysis-Attention-Predicts-Error-2026-08-13) — supplies the recompute contrast (100% vs ~37%) validating this taxonomy's recoverability claim
- [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — the transcripts this mines; its "4 contaminant classes" are the Perception rows here
- [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — the effort-mining method this generalizes from spatial attention to task difficulty
- [Scoring Rubric](Scoring-Rubric) — the measured error these difficulty categories aim to predict GT-free
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor whose per-region compute this taxonomy would target
