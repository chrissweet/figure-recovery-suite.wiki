---
type: reference
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Calibration-Schema-v1]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [scoring, evaluation, metrics, benchmark, ground-truth]
---

# Scoring Rubric

How extractor outputs are compared against ground truth in this benchmark. One Python script (`scoring/score.py`) implements the entire rubric and runs against any extractor + any corpus that follow the project's layout.

## Inputs

- **Ground truth** at `corpora/<corpus_id>/charts/<chart_id>/ground_truth.csv`. Columns vary by corpus; the canonical schema is `series, x, y` plus optional error columns.
- **Predicted data** at `extractors/<extractor_name>/results/<corpus_id>/<chart_id>/data.csv`. Schema documented in the extractor's README.
- **Per-axis tolerances** per chart (default values in `scoring/score.py`; override via `--tolerances FILE`).

## Matching

For each ground-truth point, find the nearest **unmatched** predicted point using a Chebyshev distance normalized by per-axis tolerances:

```
d_norm = max( |x_pred − x_gt| / x_tol ,
              |y_pred − y_gt| / y_tol )
```

A pair is accepted iff `d_norm ≤ 1.0` (equivalently `|Δx| ≤ x_tol AND |Δy| ≤ y_tol`).

- **TP** (true positive) = matched pair
- **FN** (false negative) = ground-truth point with no match
- **FP** (false positive) = predicted point with no match

## Per-series metrics

For each series within a chart:

- **Precision** = `TP / (TP + FP)`
- **Recall**    = `TP / (TP + FN)`
- **F1**        = `2 · P · R / (P + R)`
- **mean |Δx|, mean |Δy|** = mean absolute axis-difference over matched pairs only
- **Pair distance distribution** = the list of `d_norm` values, so a downstream consumer can see how tight the matches are without re-running anything

## Corpus aggregates

Totals across all charts × series in the corpus:

- **Precision** = `TP / (TP + FP)`
- **Recall**    = `TP / (TP + FN)`
- **F1**        = `2 · P · R / (P + R)`
- **Jaccard**   = `TP / (GT_points + FP)` — penalizes phantom points harder than F1
- **Matched-pair normalized-distance distribution** — median, mean, 90th pct, max, and the fraction of matched pairs within ε/2. This last is the answer to "are the matches sitting tight against ε, or comfortably inside?"

Headline scoring choice: **F1** is the recommended single number. Recall alone lets a trivial "predict every pixel" model win; precision alone is gamed by predicting only the easy points.

## Per-axis tolerance defaults

Tolerances are set to ~2 % of axis span on each axis. For grouped bar charts the `x_tol` is widened to absorb the bar-within-group visual offset (the bar visually sits ~0.7 °C off the group-center tick that the GT records).

Defaults for the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) corpus:

| chart | x_tol | y_tol | layout |
|---|---|---|---|
| el-60-a | 1.0 day | 0.03 | 3-color line plot |
| el-60-b | 1.0 °C | 0.05 | 3-point scatter |
| el-62 | 1.5 °C | 0.5 day | grouped bar |
| el-75 | 1.0 °C | 0.5 day | scatter w/ error |
| el-80 | 1.5 °C | 2.0 eggs | grouped bar |
| el-88 | 1.0 day | 0.03 | grayscale 3-shape scatter |
| el-94 | 1.0 day | 0.003 | grayscale + fit curves |
| el-100 | 0.03 rate | 1.0 day | scatter + fit lines |

For a new corpus, set tolerances proportional to axis span and document the choice in `corpora/<id>/README.md`.

## Series label mismatch handling

Several corpora label series inconsistently between extractor and GT:

- **el-60-b**: GT uses `Series 1/2/3` (no temperature label). The scorer maps mine `24/27/30` to GT `Series 1/2/3` by sorted x position.
- **el-75**: GT pools all three temperatures as `Data Points`. The scorer pools the predicted series too before matching.
- **el-94, el-100**: GT includes fit-curve points labeled `p curve for <T>°C` or `IF for <T>°C`. The scorer excludes these by name substring.

These special cases are hard-coded in `scoring/score.py`. New corpora should aim for consistent labeling; if they don't, add the special case to the script.

## Why this rubric

Several other rubrics were considered and rejected for this benchmark:

- **Naked recall** ("of the GT points, how many were recovered within ε"): rejected. Trivially gamed by predicting every pixel.
- **Squared error on matched pairs only**: rejected. Says nothing about whether the right points were extracted — a model that recovers 1/10 GT points perfectly looks great on this metric.
- **Curve-based metrics** (Dynamic Time Warping, Hausdorff): rejected as too cute for scatter / bar charts where the GT is a discrete point set, not a curve.

Greedy nearest-neighbor matching with per-axis tolerances + TP/FN/FP is the cleanest framing that punishes both misses (recall) and hallucinations (precision) and admits a single headline F1 number.

## What's NOT scored

- The `calibration.json` accuracy (the calibration is a separate engineering artifact; if it's wrong, the data CSV will be wrong, which the rubric catches).
- The re-plot fidelity (visual; humans can compare against the source).
- Failure-mode honesty (qualitative; called out in the extractor's report).

## Usage

```bash
cd figure-recovery-suite
python3 scoring/score.py <corpus_id> <extractor_name>
# writes extractors/<extractor>/results/<corpus>/scoring.json
```

Override tolerances:

```bash
python3 scoring/score.py <corpus_id> <extractor_name> --tolerances my_tols.json
```

Output JSON includes `totals` (corpus-level Precision / Recall / F1 / Jaccard + distance distribution) and `charts[<id>].series[<name>]` (per-series TP/FN/FP, P/R/F1, mean |Δx|/|Δy|, and the list of matched-pair normalized distances).

## See also

- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the extraction methodology this rubric grades
- [Calibration-Schema-v1](Calibration-Schema-v1) — the calibration format; not scored, but tells a consumer where the points live in pixel coords
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — first corpus, with tolerance defaults documented
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — first extractor, headline F1 = 0.90 on this rubric
- [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) — the match-tightness distribution on the 220 TP pairs validates the per-chart epsilon defaults (89.6 % within ε / 2, max 0.96)
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — the principles this rubric implements: tolerance derived from GT y_range (2 % default), no GT used to enhance extraction, format rationalisation pre-scoring, unscorable charts flagged not zeroed
- [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20) — the rubric and the verifier predicate are complementary; this analysis evaluates what the verifier predicate catches before scoring even runs
- [Analysis-Graph-Type-Characterization-2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05) — argues this rubric is **type-insufficient**: TP/FN position matching is right for separable markers but misleads on dense/overlapping markers (needs count/density), lines (needs curve fidelity), and bars (needs value + layer completeness); a single free-rein pass scores 0.83–1.0 once the per-type metric is applied
- [Experiment-Free-Rein-Transcript-Review-2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — names the matching layer as the **highest-leverage fix**: annual-co2 scores 0.34 (289 TP / 0 FP) against an overlay-verified trace, driven by the out-of-range=FN curve rule + tolerance model on a large-dynamic-range multi-series chart; and grouped-bar error-bar recovery is **unscorable** because the GT file carries no error columns
