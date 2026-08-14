---
type: analysis
up: "[[index_figure-recovery-suite]]"
supports:
  - "[[Analysis-Graph-Type-Characterization-2026-08-05]]"
derived_from:
  - "[[Experiment-Free-Rein-Transcript-Review-2026-08-06]]"
  - "[[Analysis-Graph-Type-Characterization-2026-08-05]]"
related:
  - "[[Extractor-graph-data-extraction]]"
tags: [analysis, attention, visualization, zoom, observability, free-rein, method]
---

# Analysis: Attention-Map Visualization from Free-Rein Zoom Crops (2026-08-12)

## Question

Can we *show* where a free-rein extraction agent looks — i.e. render "what is the
current attention area" as an image, rather than only asserting in prose that the
model calibrates the axes, extracts, then zooms to resolve ambiguities?

## Context

The [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06)
established that every free-rein run executes the same 6-step skeleton and that
zoom is surgical local-ambiguity resolution, echoing
[Analysis: Graph-Type Characterization 2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05).
Both claims were narrative. The agents, however, saved their magnified zoom crops
(`z_*`, `zoom_*`, `crop_*`, `scatter_*`) into their `work/` dirs. Those crops
*are* the attention regions — if we can put them back on the chart, we can show
the attention directly.

## Analysis

### Method

`assets/attention-map-2026-08-12/attention_map.py` locates each saved crop back
onto the full chart by **multi-scale template matching** (crops are integer-ish
upscales of a sub-rectangle; a plain 1:1 match fails, a scale sweep 0.15–1.0
recovers the region). It then renders two views:

- **boxes** — every located region as a numbered rectangle, colored by phase:
  calibrate/structure (blue), bulk survey (green), ambiguity zoom (red).
- **heatmap** — the rectangles accumulated, Gaussian-blurred, JET-mapped over the
  grayscale chart: where attention concentrated.

Match quality on the four 2026-08 charts (`aedes-aegypti-2014` el-94;
`owid-r6-1` life-exp, annual-co2; `synthetic-r4-1` grouped-bar): el-94 located
**15 of 17** crops at match ≥ 0.8 (two convergence crops matched ~0.5 but land in
the same zone); grouped-bar 1/1 exact; life-exp and annual-co2 had few crops and
several were annotated before saving, so their maps are sparse and approximate.

### Result — el-94 (aedes-aegypti-2014), the rich case

![el-94 attention heatmap](assets/attention-map-2026-08-12/el-94_heatmap.png)

![el-94 attention boxes](assets/attention-map-2026-08-12/el-94_boxes.png)

The three phases are visible and map onto the pipeline:

- **calibrate/structure** (blue): tight crops on the y-axis ticks, both x-axis
  ends, and the legend box — the "find the frame + read the ticks" stage.
- **bulk survey** (green): wide crops sweeping the marker field and the left
  region to fix curve order — the "pull points/lines" stage.
- **ambiguity zoom** (red): small crops, **not evenly spread**. They pile onto
  the day ~28–40 convergence band where the three marker series and three fit
  curves fuse (the grayscale-fusion hard region). The heatmap's hottest area is
  exactly that band, with secondary heat on the low-left circle-start cluster and
  the mid diamonds.

This is direct visual evidence for "zoom is surgical local-ambiguity resolution,
not a whole-chart mode": attention concentrates on the fusion zone, not uniformly.
The other three charts' heatmaps are in the same asset dir
(`life-exp_heatmap.png`, `annual-co2_heatmap.png`, `grouped-bar_heatmap.png`).

## Conclusion

Yes — the attention area is showable. The zoom crops a free-rein run saves are a
recoverable proxy for where it looked, and for el-94 they concentrate on the
convergence/fusion band, confirming the surgical-zoom claim with an image rather
than prose. The reconstruction is **post-hoc and a lower bound**: it only sees
crops written to disk, so it undercounts glances and cannot order them in time.

## Open follow-ups

- **Live attention emitter.** The stronger version instruments a free-rein run to
  emit its current attention region at each zoom step as it happens, giving an
  ordered "where is the model looking now" trace instead of a post-hoc, unordered
  reconstruction. This is the observability layer that would make the
  [transcript-review](Experiment-Free-Rein-Transcript-Review-2026-08-06) Lever-2
  (seeded contaminant tools) and Lever-3 (coverage-critic) measurable.
- **Undercount.** Crops not saved to disk are invisible here; a live emitter fixes
  this.
- **Temporal order.** The heatmap loses zoom order; a live emitter or parsing the
  `work/` script sequence would restore it.

## See also

- [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — the source run whose saved crops this reconstructs; makes its "6-step skeleton + surgical zoom" narrative visual
- [Analysis: Graph-Type Characterization 2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05) — the "zoom is surgical local-ambiguity resolution" claim this analysis shows as an image
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — a live attention emitter would attach to this extractor's cv_oracle tool surface
- [Analysis: Difficulty Taxonomy from Transcript Mining 2026-08-13](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13) — generalizes this spatial-attention mining into an effort-over-the-task difficulty taxonomy (perception vs structural vs semantic)
- [Concept: Transcript Saliency](Concept-Transcript-Saliency) — the hub that frames this attention map as one instance of transcript-as-saliency
- [Analysis: Attention Predicts Error 2026-08-13](Analysis-Attention-Predicts-Error-2026-08-13) — samples these attention maps to measure attention→error (AUC ~0.54) and region-targeted recompute
