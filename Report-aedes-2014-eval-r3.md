---
type: source-summary
up: "[[Corpus-aedes-aegypti-2014]]"
related:
  - "[[Report-aedes-2014-full-report]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Scoring-Rubric]]"
  - "[[Calibration-Schema-v1]]"
tags: [report, pass-3, aedes-2014, scoring, per-chart]
---

# Report: aedes-2014 Pass-3 Extraction Report (eval_r3)

The narrower of the two pass-3 reports the [Extractor-graph-data-extraction](Extractor-graph-data-extraction) skill produced for the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) corpus. Lives at `docs/aedes-2014_eval_r3.pdf` (9 pp). Companion to the broader [Report-aedes-2014-full-report](Report-aedes-2014-full-report), which adds Pass 1 / Pass 2 iteration history, methodology, and the artifact tree.

## What it covers

Final scoring run of all 8 charts using the skill as it stood after three rounds of refinement. For each chart: side-by-side original vs. reconstruction, the linear calibration formula, the extraction technique and parameters, and per-series TP / FN / FP / Precision / Recall / F1 / mean |Δx| / mean |Δy| under that chart's per-axis tolerances. Followed by a per-chart summary table, the corpus scoring rubric, the per-chart epsilon table, and a plot-frame pixel-coordinate table.

## Headline result (corpus-level, aedes-aegypti-2014)

```
GT = 251   predicted = 239
TP = 220   FN = 31    FP = 19

Precision = 0.921
Recall    = 0.876
F1        = 0.898
Jaccard   = 0.815
```

**Five of eight charts F1 = 1.00.** The 31 + 19 = 50 errors concentrate in the two charts where the skill's documented failure modes bite (el-94 and el-100), plus a small handful of antialiased-ring false positives on el-88.

## Per-chart summary (corpus: aedes-aegypti-2014)

| chart | type | TP | FN | FP | F1 | notes |
|---|---|---|---|---|---|---|
| el-60-a | 3-color line plot | 26 | 0 | 0 | 1.00 | clean |
| el-60-b | 3-point scatter + trend | 3 | 0 | 0 | 1.00 | clean |
| el-62 | grouped bars w/ error | 8 | 0 | 0 | 1.00 | clean (upper error only) |
| el-75 | 3 markers w/ x and y error | 3 | 0 | 0 | 1.00 | clean |
| el-80 | small grouped bars, stippled | 8 | 0 | 0 | 1.00 | clean |
| el-88 | grayscale 3-shape scatter | 73 | 2 | 4 | 0.96 | 24°C +2 FP, 30°C 2 / 2 |
| el-94 | grayscale + fit curves | 58 | 17 | 5 | 0.84 | documented failure modes |
| el-100 | scatter + same-color fit lines | 41 | 12 | 10 | 0.79 | documented failure modes |

Sums: TP 220, FN 31, FP 19. F1 0.898 corpus-level. Numbers above are the report's own per-chart per-series totals (page 7-8 of the PDF).

## Match-tightness distribution (220 TP pairs, aedes-aegypti-2014)

For the 220 matched pairs, the normalized distance `d_norm = max(|Δx|/x_tol, |Δy|/y_tol)`:

| stat | value |
|---|---|
| median | 0.22 |
| mean | 0.28 |
| 90th percentile | 0.51 |
| max | 0.96 |
| within ε / 2 | 89.6 % |
| within ε / 4 | 53.2 % |

Most matched pairs sit well inside ε: the tolerance is not doing heavy lifting. Tightening to ε / 2 would only drop ~10 % of TPs. (Validates the [Scoring-Rubric](Scoring-Rubric) defaults.)

## Per-chart epsilon table (aedes-aegypti-2014)

| chart | x_tol | y_tol | x range | y range | ε as % of axis span |
|---|---|---|---|---|---|
| el-60-a | 1.0 day | 0.03 | 1-23 | 0-1.0 | x: 4.5 %, y: 3.0 % |
| el-60-b | 1.0 °C | 0.05 | 10-35 | 0-1.0 | x: 4.0 %, y: 5.0 % |
| el-62 | 1.5 °C | 0.5 day | 24-30 | 0-16 | x: 25 %†, y: 3.1 % |
| el-75 | 1.0 °C | 0.5 day | 0-40 | 0-25 | x: 2.5 %, y: 2.0 % |
| el-80 | 1.5 °C | 2.0 eggs | 24-30 | 0-80 | x: 25 %†, y: 2.5 % |
| el-88 | 1.0 day | 0.03 | 0-50 | 0-1.05 | x: 2.0 %, y: 2.9 % |
| el-94 | 1.0 day | 0.003 | 0-50 | 0.93-0.98 | x: 2.0 %, y: 6.0 % |
| el-100 | 0.03 rate | 1.0 day | 0-1.0 | 0-25 | x: 3.0 %, y: 4.0 % |

† The grouped bar charts (el-62, el-80) use `x_tol = 1.5 °C` to absorb the bar-within-group visual offset (GC1 sits ~0.7 °C left of the group-center tick, GC3 sits ~0.7 °C right). "25 %" looks large only because the axis span is narrow (6 °C between 24 and 30); the physical pixel width the tolerance allows is the same as for the scatter charts.

## Plot-frame pixel coordinates (aedes-aegypti-2014)

Each chart's `extracted/calibration.json` records pixel geometry following [Calibration-Schema-v1](Calibration-Schema-v1):

| chart | image (w×h) | plot frame offset (L,T) | plot frame (w×h) | data extent offset (L,T) | data extent (w×h) |
|---|---|---|---|---|---|
| el-60-a | 870×563 | (111, 77) | 673×356 | (126, 77) | 658×357 |
| el-60-b | 870×563 | (97, 61) | 692×409 | (97, 61) | 692×410 |
| el-62 | 989×637 | (83, 14) | 751×557 | (232, 14) | 602×556 |
| el-75 | 924×637 | (82, 14) | 827×543 | (82, 14) | 827×543 |
| el-80 | 964×702 | (42, 67) | 763×545 | (195, 67) | 610×544 |
| el-88 | 993×638 | (56, 29) | 779×540 | (56, 29) | 779×541 |
| el-94 | 965×660 | (56, 75) | 885×516 | (56, 75) | 885×517 |
| el-100 | 935×654 | (56, 0) | 759×571 | (56, 0) | 759×571 |

The `plot_frame_box` (visible region) and `data_extent_box` (tick-to-tick) differ on inset layouts (el-62, el-80 grouped bars) and on charts where data extends past the topmost label.

## Where the errors come from

The 31 FN + 19 FP concentrate in the two failure-mode charts:

- **el-94 27°C** — Recall = 0.56. Filled gray squares on the solid same-color 27°C fit curve fuse into elongated CCs that fail the aspect-ratio filter. 11 of 25 GT squares missed. (Validates failure mode 1: filled-marker-on-solid-curve, from the [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow).)
- **el-100 27°C** — F1 = 0.65, worst per-series. Solid green fit line fragments into marker-sized blobs under erosion, generating 7 FP; 6 real green squares are similarly mis-classified, generating 6 FN.
- **el-100 24°C** — F1 = 0.79. Markers on the dashed blue fit line classify as dash fragments under the aspect-ratio > 2.5 filter, so 5 of 16 GT markers are missed.

None of the errors come from calibration or basic detection. All come from the same structural problem: distinguishing a marker from a same-color smooth curve passing through it.

## Provenance

- File: `docs/aedes-2014_eval_r3.pdf`, 9 pp
- Machine-readable per-series scores: `extractors/graph-data-extraction/results/aedes-aegypti-2014/run3_scoring.json`
- Per-chart extraction metadata: each chart subfolder's `extracted/run3_meta.json`

## See also

- [Report-aedes-2014-full-report](Report-aedes-2014-full-report) — broader sibling: same per-chart content plus Pass 1 / Pass 2 iteration history, methodology, and artifact tree
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the corpus this report scores against
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the skill producing these results
- [Scoring-Rubric](Scoring-Rubric) — the rubric these numbers use; the match-tightness distribution above validates its defaults
- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the failure modes this report's errors validate
- [Calibration-Schema-v1](Calibration-Schema-v1) — the schema the per-chart calibration.json files follow
