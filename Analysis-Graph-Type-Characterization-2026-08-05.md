---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-owid-r6-1]]"
  - "[[Analysis-V4-V5-Recall-Step-2026-06-24]]"
related:
  - "[[Scoring-Rubric]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [analysis, characterization, graph-types, metrics, zoom, per-graph-tools, methodology-critique]
---

# Analysis: Graph-Type Characterization and Per-Type Metrics (2026-08-05)

## Question

Two questions, deliberately breadth-first rather than depth-first (a prior habit
of deep-diving one chart to a local best, then failing on the next, is what this
pass corrects): **(1)** what does the LLM do, natively, when asked to extract
different *types* of graph, and does the "zoom" behaviour generalise? **(2)**
what evaluation metric is actually meaningful per type? Motivated by a corpus
scan showing the largest single scatter-recall "gap" is not the grayscale-fusion
chart the project had fixated on (aedes el-94, gap 21) but an **owid dense bubble
scatter (life-expectancy-vs-gdp, gap 97 of 165 markers)**, a type never probed.

## Method

Six charts spanning the type space, one **free-rein** probe each ("extract this
chart however you judge best; write code, zoom, whatever works"), a single pass,
GT-free. Each **trajectory was mined** (behaviour, not self-report) for what the
LLM built and where it zoomed. Each output was then scored with the
**type-appropriate** metric via `scoring/score_data.py` (per-layer, per-series,
with its categorical / log tolerance models), not a uniform row-count or TP/FN.

## Finding 1 — the LLM builds a per-graph detection tool in every case

Confirmed across all six types; sophistication scales with difficulty, and every
refinement is **zoom-triggered**.

| type (corpus) | what the LLM built (from trajectory) | zoom crops | code runs |
|---|---|---|---|
| clean scatter (synthetic-r4-1) | color-mask + CC centroids | 3 (surgical: overlaps only) | 4 |
| grouped bars (synthetic-r4-1) | per-series color-mask, column-band bar-top | 0 | 2 |
| log-line (synthetic-r4-1) | color trace + log10 cal, formula sanity-check | 0 | 2 |
| multi-line (owid-r6-1) | **invented white-blend residual color model** after zoom found antialiasing | 3 | 8 |
| fused-colored (aedes el-100) | color-mask + erosion + **distance-transform peaks** | 6 | 9 |
| dense bubble (owid-r6-1) | **opacity-invariant cosine color model + text-label erasure + distance-transform split** | 9 | 18 |

## Finding 2 — zoom is surgical local-ambiguity resolution, not a whole-chart mode

`zoom_crops` tracks exactly where the signal is *locally* ambiguous — overlap,
occlusion, antialiasing, semi-transparent blending, dense clusters — and is
**zero** where the signal is clean (bars, log-line). Multi-line switched its
colour model only *after* zooming the flat-left region and diagnosing
antialiasing; dense-bubble added a saturation gate only *after* seeing gray text
pollute a series. Zoom is the tool the model reaches for at ambiguities, and it
drives the per-graph tool-building of Finding 1.

## Finding 3 — the useful metric is type-dependent; uniform TP/FN / row-count misleads

Scored with the right metric per type (real `score_data.py` output unless noted):

| type | right metric | value | uniform metric (misleading) |
|---|---|---|---|
| clean scatter (synthetic) | position F1 | **0.99** (R 0.97, P 1.0) | — (position is correct here) |
| dense bubble (owid) | count ratio + density-grid corr | **1.10 / r=0.93** | position F1 0.76 (pooled) / 0.0 (per-series) |
| multi-line (owid) | curve fidelity F1 | **0.88** (R 0.78, P 1.0) | row-count ratio 2.99× |
| log-line (synthetic) | curve fidelity F1 | **0.46** (R 0.30, P 1.0) | row-count ratio 0.72× |
| fused-colored (aedes el-100) | marker F1 / curve F1 | **0.83 / 0.96** | count ratio 1.80× |
| grouped bars (synthetic) | bar-value F1 / errbar completeness | **1.00 / layer absent** | count ratio 0.33× |

The density-grid correlation (12×12 count-map Pearson r) is a small local metric
not in `score_data.py`; all other values are its output. My first-cut
reimplementations of these metrics were themselves *buggy* (pooled multi-series
interpolation, mixed-layer marker precision, relative x-tolerance on categorical
bars) and produced artifact numbers (multi-line 0.22, bars 0.09) — a reminder
that the metric must respect per-series matching, layer separation, and
categorical-vs-continuous tolerance, which `score_data.py` already encodes.

## Finding 4 — under the right metric, free-rein extraction is already strong; the real gaps are narrow

Where the metric is type-appropriate, a single free-rein pass scores **0.83–1.00**
on five of six types. The apparent failures were metric artifacts. The genuinely
remaining gaps are specific and small:

- **dense bubble**: exact marker positions are inherently ambiguous (overlapping
  semi-transparent circles); the count/density is near-exact (1.10 / r=0.93), so
  the metric, not the extraction, was the problem. **The corpus's biggest
  "recall gap" (97) was largely a measurement artifact.**
- **log-line**: recall capped at 0.30 by the power-law curve being **clipped at
  the frame top** (structural, unrecoverable), while precision is 1.0.
- **grouped bars**: bar values perfect (F1 1.0) but the **error-bar layer was not
  extracted** (a completeness omission, not a value error).

None of these is the grayscale-fusion recall problem the project deep-dived on
aedes el-94. Note el-100 (fused but *colour-separable*) scores 0.83/0.96, so
colour-fusion is far more tractable than the grayscale-fusion of el-94 — the two
should not be conflated.

## Conclusion

The generalisable output of this phase is not a better extractor but **a
per-type map plus two stable facts**: the LLM authors a per-graph detection tool
and refines it via zoom; zoom resolves *local* ambiguity surgically. The largest
lever on the benchmark is a **per-type metric** (position for separable markers,
count/density for dense/overlapping markers, curve fidelity for lines, value +
layer-completeness for bars), because uniform recall/F1 measures the wrong thing
on several types and manufactured a "97-marker gap" that a single pass already
essentially closes.

## Caveats

- **n = 1 probe per type**, one free-rein pass, characterised not optimised.
- `layer_type` was inferred to route the scorer (series-name heuristic for el-100
  markers vs `IF_` curves); dense-bubble per-series scatter matching returns 0.0
  in `score_data.py` (series/label mismatch), which is *why* the density metric
  is needed and is a gap in the current scorer.
- Grayscale-fusion (aedes el-94) is a distinct, harder type not in this six and
  remains the one case where localized-semantic recovery (not a single pass) is
  required.

## See also

- [Scoring Rubric](Scoring-Rubric) — the TP/FN machinery this analysis argues is type-insufficient; already carries the categorical-bar x_tol widening this pass relied on
- [Analysis: V4/V5 Recall Step 2026-06-24](Analysis-V4-V5-Recall-Step-2026-06-24) — prior recall-metric work; this analysis reframes the recall "gap" as partly a metric artifact
- [Corpus owid-r6-1](Corpus-owid-r6-1) — home of the dense-bubble and multi-line charts that drove Findings 3–4
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the skill whose forward pass these probes exercised
- [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — confirms and extends the "per-graph tool + surgical zoom" finding into a full 6-step skeleton plus a fixed set of 4 contaminant classes rediscovered every run (the improvement lever)
- [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — shows the "surgical zoom" claim as an image: reconstructed attention concentrates on el-94's marker/curve fusion band, not uniformly across the chart
