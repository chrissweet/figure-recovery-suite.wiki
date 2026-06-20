---
type: entity
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Extractor-graph-data-extraction]]"
  - "[[Scoring-Rubric]]"
tags: [corpus, ground-truth, aedes, dengue, paper-atomizer]
---

# Corpus: aedes-aegypti-2014

The first corpus entered in this benchmark. 8 charts (subfigures) from a single paper on *Aedes aegypti* parity and longevity under controlled temperatures: "Parity and Longevity of *Aedes aegypti* According to Temperatures in Controlled Conditions and Consequences on Dengue Transmission Risks."

Total: **251 ground-truth data points across 8 charts.**

## Location

`corpora/aedes-aegypti-2014/charts/<chart_id>/` with per chart:

- `image.png` — the figure (extractor input)
- `ground_truth.csv` — `series, x, y` columns (plus optional error fields)
- `ground_truth_calibration.json` — the paper-atomizer tool's own calibration format (`selector_rect`, `axis_calibration`, `marking_method`, `points`, `version`). **Not the same schema as [Calibration-Schema-v1](Calibration-Schema-v1)** — extractor outputs follow the new schema, ground truth keeps the upstream format.
- `metadata.json` — chart type, axis labels, n_points, source paper

## Charts

| id | type | series | y-axis | notes |
|---|---|---|---|---|
| el-60-a | 3-color line plot | 24°C / 27°C / 30°C | parity rate (0–1) | well-behaved; clean target |
| el-60-b | 3-point scatter + trend line | 24°C / 27°C / 30°C | max parity rate (0–1) | GT labels series `Series 1/2/3` (no temp); map by x |
| el-62 | grouped bar chart | GC1 / GC2 / GC3 | GC duration (0–16 days) | grouped-bar inset — needs widened x_tol |
| el-75 | scatter w/ x and y error bars | single series | mean GC (0–25 days) | GT pools all three temps as "Data Points" |
| el-80 | grouped bar, stippled fill | GC1 / GC2 / GC3 | egg count (0–80) | grouped-bar inset; stippled GC2 fill |
| el-88 | grayscale 3-shape scatter | 24°C / 27°C / 30°C | survival (0–1) | shape-only discrimination |
| el-94 | grayscale 3-shape + 3 fit curves | 24°C / 27°C / 30°C | daily survival p (0.93–0.98) | fit curves in same gray tones |
| el-100 | colored scatter + same-color fit lines | 24°C / 27°C / 30°C | life expectancy (0–28 days) | dashed/solid fits in series colors |

## Provenance

- **Source paper id (paper-atomizer):** `e9d2f862-1273-47c2-a91f-95b0c6c6f8bd`
- **Ground-truth tool:** paper-atomizer (separate project under `paper-atomizer-eval/`)
- **Ground-truth file marker:** `calibration_version: 3`, produced 2026-06-17

The ground-truth files were created by an upstream extraction tool independent of any extractor benchmarked here. They are not the paper's published source data — they are themselves a digitization, which we treat as the corpus-defined truth for benchmarking purposes. If the original paper's tables become available, the corpus could be re-grounded; until then, "ground truth" in this corpus means "what paper-atomizer recorded."

## Known quirks (load-bearing for extractors)

These are documented because they affect both extraction and scoring:

- **el-60-a** has a misplaced 14th 27°C row appended at the end of the CSV (manual edit), out of x order. Extractors should still produce 14 points; the order doesn't matter to the scorer.
- **el-60-b** series are labeled `Series 1 / 2 / 3` rather than `24°C / 27°C / 30°C`. [Scoring-Rubric](Scoring-Rubric) maps mine to GT by x position.
- **el-75** has a single series `Data Points` for all three temperatures; the scorer pools the predicted series before matching.
- **el-94** and **el-100** include fit-curve points labeled `p curve for <T>°C` / `IF for <T>°C` in the ground-truth CSV. The scorer excludes these by name; extractors are not expected to extract fit-curve points.
- **el-62, el-80** (grouped bar charts) have x-tick centers at the *group center* rather than the bar center. A bar's pixel centroid sits ~0.7 °C off the tick. Scoring uses `x_tol = 1.5` on these charts to absorb the offset.

## Hazards exposed (extractor-driven)

The corpus surfaces these failure modes via the [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow):

- **el-94 27°C series:** filled gray squares sitting on a same-color solid fit curve. The graph-data-extraction skill scored Recall = 0.56 on this series — the worst case in the corpus. Validated the "filled-marker-on-solid-curve" failure mode documented in the skill's METHODOLOGY.md.
- **el-100 27°C series:** solid green fit line fragments into marker-sized blobs under erosion, generating both false positives (phantom markers) and false negatives (real markers fused with the line). F1 = 0.65, the worst on this corpus.
- **el-100 24°C series:** dashed blue fit line — markers on the dashed line classify as dash fragments (aspect ratio > 2.5 filter), so 5 of 16 GT markers are missed.

## Benchmark results (so far)

[Extractor-graph-data-extraction](Extractor-graph-data-extraction) on this corpus:

```
TP = 220  FN = 31  FP = 19   (GT = 251, predicted = 239)
Precision = 0.921
Recall    = 0.876
F1        = 0.898
Jaccard   = 0.815
```

Five of eight charts perfect (F1 = 1.00). Errors concentrate in the three charts above. Headline rounded F1 = 0.90.

Source: the corpus' two pass-3 reports — [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) and [Report-aedes-2014-full-report](Report-aedes-2014-full-report). The match-tightness distribution on the 220 TP pairs (median 0.22, mean 0.28, max 0.96, 89.6 % within ε / 2) lives in the eval_r3 report.

## License & redistribution

TBD. The corpus files are derived from a published paper; check the paper's license before redistributing. Internal benchmarking use within this project is fine.

## See also

- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the workflow used to score against this corpus
- [Calibration-Schema-v1](Calibration-Schema-v1) — extractor calibration schema (not the ground-truth format)
- [Scoring-Rubric](Scoring-Rubric) — TP/FN/FP rules, including the tolerance widening for grouped bar charts
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — first and so far only extractor evaluated on this corpus
- [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) — pass-3 per-chart scoring report (narrower)
- [Report-aedes-2014-full-report](Report-aedes-2014-full-report) — full report (adds Pass 1 / Pass 2 iteration history + methodology + artifact tree)
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — the test-harness rules every evaluation against this corpus follows; what GT can and cannot feed back into extraction
