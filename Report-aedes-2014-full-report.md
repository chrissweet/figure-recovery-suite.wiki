---
type: source-summary
up: "[[Corpus-aedes-aegypti-2014]]"
related:
  - "[[Report-aedes-2014-eval-r3]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Scoring-Rubric]]"
  - "[[Calibration-Schema-v1]]"
tags: [report, aedes-2014, iteration-history, methodology, per-chart, full]
---

# Report: aedes-2014 Full Report (FULL_REPORT)

The broader of the two pass-3 reports the [Extractor-graph-data-extraction](Extractor-graph-data-extraction) skill produced for the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) corpus. Lives at `docs/aedes-2014_full_report.pdf` (12 pp). Adds Pass 1 / Pass 2 iteration history, the five-phase methodology, and an artifact tree to the per-chart content that [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) covers on its own.

## What it covers

Five sections:

1. **Part 1 — Iteration history.** Three extraction passes against the test set. Each pass surfaced a class of failures that fed back into the skill before the next pass.
2. **Part 2 — Methodology.** The five-phase workflow ([Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow)) with the per-chart-type recipe assignments used in this study.
3. **Part 3 — Per-chart results.** Original vs. reconstruction, calibration formula, technique, per-series TP / FN / FP / Precision / Recall / F1 / mean |Δx| / mean |Δy| under per-axis tolerances.
4. **Aggregate score.** Corpus totals, per-chart epsilons, match-tightness distribution. (Same numbers as in [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3).)
5. **Plot-frame pixel coordinates, known limits, artifacts.** Calibration table + the four documented failure modes + the artifact tree.

## Part 1: Iteration history (corpus: aedes-aegypti-2014)

### Pass 1 — baseline skill

Covered the four common chart types (scatter, line/curve, bar, histogram) and the canonical hazards (legend occlusion, gridline collision, overlapping markers). Pass-1 status:

| chart | type | pass-1 status |
|---|---|---|
| el-60-a | 3-color line plot | clean |
| el-60-b | 3-point scatter | clean |
| el-62 | grouped bars + error | clean (upper error only) |
| el-75 | 3 markers + x/y error | clean |
| el-80 | grouped bars, stippled fill | clean |
| el-88 | grayscale 3-shape scatter | rough — 17 vs 25 squares, 47 vs 22 diamonds |
| el-94 | grayscale + 3 fit curves | rough — 5 vs 25 squares, 17 vs 21 diamonds |
| el-100 | colored scatter + dashed fit lines | rough — 27/38/20 vs 16/18/19 |

Root cause across the three rough cases: a strong color or shape signal that distinguishes markers from line/curve overlays or from sibling series in pure grayscale was missing, so the existing recipes had to work harder than they reliably could.

### Skill update v1 → v2

Added to the skill:

- **§3a Marker-on-line recipe** — erode the connector line away (kernel 2 px wider than line thickness), then CC + centroid. Replaces the per-column thickness-peak detection that gives false positives at sharp line bends.
- **§2a Error bars on scatter** — `walk_with_gap` routine that bridges the marker disk between error-arm halves.
- **§2b Grayscale-shape scatter** — classify by area / density (filled disk / solid square / open diamond) when there's no color cue.
- **§4a Bar via outline** — for stippled / dotted fills that fragment under CC, scan rows for a horizontal dark border that spans most of the bar width.
- **§4b Bar-chart error caps** — upper caps yes, lower caps usually no (occluded by bar fill).
- **New hazards** — dashed-line fragments (aspect ratio > 2.5 filter), legend text descenders, x-tick bleed into y-band.

### Pass 2 — after v1 → v2

el-88 went rough → clean. el-100 went rough → clean. el-94 went rough → partially improved (24°C clean, 27°C and 30°C still mis-counted).

The residual el-94 problem: three fit curves drawn in the same gray tones as the three marker series, and the curves pass through the markers. Even with aspect-ratio and density filters, the markers fuse with the curves into elongated CCs (under-count) or the dotted curve dots fool the open-diamond classifier (over-count).

### Skill update v2 → v3

Added to the skill:

- **§3b Subtracting a fit curve before extracting markers** — per-column thin-run subtraction with paired-edge preservation. A thin run with no thin neighbor = curve trace → subtract. Two thin runs at marker-height spacing = an open marker's top + bottom edges → preserve. A run thicker than `thin_h` = filled marker → preserve.
- **Honest assessment of generality** in METHODOLOGY.md — four named failure modes (filled-marker-on-solid-curve, dotted-curve-with-marker-height-spacing, steep curves, crossing curves).

### Pass 3 — final scoring

§3b applied to el-94 brought the 30°C diamond count close to GT and stopped the dotted curve from generating phantom open markers. The 27°C square under-count survived as the documented filled-on-solid-curve failure mode.

**Two bugs caught at Phase 4** (close-the-loop visual comparison):

1. **§3b mis-applied to el-88** (which has no fit curves) regressed the 30°C diamond count from 22 → 5, because thin-run subtraction removed legitimate diamond outline pixels. **Fix**: §3b now invoked per-chart, only when fit curves are present.
2. **Bar-chart replot filter** (`round(temp) == t` excluded bars whose visual centroid sat between ticks) dropped GC1 and GC3 from reconstructed bar charts. The CSVs were correct; only the reconstruction figures were missing the side bars. **Fix**: replaced the rounded-equality check with a nearest-tick-within-1.5 °C match.

This is exactly the kind of bug Phase 4 ("re-plot and visually compare against source") exists to catch.

## Part 2: Methodology (recipe assignments for aedes-aegypti-2014)

The five-phase workflow is summarised in [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow). The per-chart-type recipes used in this study:

| Recipe | Used by |
|---|---|
| §2 scatter (HSV + CC + centroid) | el-60-b, el-100 |
| §2a error bars (walk_with_gap) | el-75 |
| §2b grayscale-shape classifier | el-88, el-94 |
| §3a marker-on-line (erode-then-CC) | el-60-a |
| §3b fit-curve subtraction | el-94 only (NOT el-88: no curves to subtract) |
| §4 bar fills via color mask | el-62 |
| §4a bar via dark outline | el-80 (stippled GC2 fill) |
| §4b upper error-bar caps on bars | el-62 |

## Aggregate score (corpus: aedes-aegypti-2014)

```
GT = 251   predicted = 239
TP = 220   FN = 31    FP = 19

Precision = 0.921
Recall    = 0.876
F1        = 0.898
Jaccard   = 0.815
```

Per-chart totals are the same as in [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) and are not duplicated here.

**Interpretation from the report itself**: 87.6 % of ground-truth points recovered within ε; 92.1 % of predicted points correspond to a real GT point. Five of eight charts perfect (F1 = 1.00). The 50 total errors (31 FN + 19 FP) concentrate in el-94 and el-100, where the skill hits the documented failure modes called out in METHODOLOGY.md. None of the errors come from calibration or basic detection — they all come from the same structural problem of distinguishing a marker from a same-color smooth curve passing through it.

## Known limits (from METHODOLOGY.md, quoted in the report)

> The skill is moderately general, not universal.

- **The bones carry** across most matplotlib-style and Excel-style figures: the five-phase workflow, tick-cluster calibration with the `bot − 10` y-band crop, legend-bounding-box exclusion before color masking, the erode-by-(line-width + 2) trick for §3a, the aspect-ratio > 2.5 filter for dashed-line fragments, and the close-the-loop validation step.
- **Every numeric threshold is chart-specific.** HSV ranges are tuned for saturated matplotlib defaults and common Office-y palettes. Pastels, transparent fills, dark themes, and corporate palettes need re-tuning. `thin_h`, `marker_span`, gray cutoffs, erosion kernel sizes, and mask exclusion rectangles are hand-set per figure. There is no autonomous "drop image in, get CSV out" mode.
- **The §3b fit-curve subtraction recipe has four documented failure modes**:
  1. Filled markers on a solid curve — fundamentally not fixable column-wise (validated under-count: el-94 27°C, Recall = 0.56).
  2. Dotted curves with marker-height-spacing — pair-preservation keeps them as phantom open markers.
  3. Steep curves — at near-vertical sections, per-column thickness exceeds `thin_h`, classified as "thick marker", preserved.
  4. Crossing curves — at a crossing, two thin runs at marker-height spacing get preserved as a phantom open marker.

True generality would require a learned marker-detection model or a UI workflow where the user clicks one marker and the system template-matches the rest. Both are out of scope for a pure-vision skill.

## Artifacts (per the report)

Each chart subfolder under `corpora/aedes-aegypti-2014/charts/` contains:

- `image.png` — source figure (input)
- `data.csv` — ground truth
- `extracted/data.csv` — this run's CSV
- `extracted/replot.png` — this run's reconstruction
- `extracted/run3_meta.json` — per-chart calibration, technique, parameters, counts

Top-level artifacts referenced by the report:

- `docs/aedes-2014_full_report.pdf` — this document
- `docs/aedes-2014_eval_r3.pdf` — narrower pass-3 report (per-chart breakdowns + scoring only)
- `extractors/graph-data-extraction/results/aedes-aegypti-2014/run3_scoring.json` — machine-readable per-series TP / FN / FP / P / R / F1

The skill itself is packaged at `~/Desktop/graph-data-extraction.zip` and unzips into `~/.claude/skills/` to install.

## Why this report exists alongside eval_r3

- **eval_r3** is the publishable narrower scoring report: per-chart, per-series, aggregate, and the epsilon + calibration tables. It is the "this is what the skill scored on this corpus" artifact.
- **full_report** layers in *how the skill got there* (Pass 1 / Pass 2 / Pass 3 with the v1 → v2 and v2 → v3 skill updates) and the methodology section so a reader without context can follow the result without leaving the document.

## See also

- [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) — the narrower sibling report
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the corpus this report scores against
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the skill whose iteration history this documents
- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the workflow Part 2 summarises and Phase 4 is the bug-catcher highlighted in Pass 3
- [Scoring-Rubric](Scoring-Rubric) — the rubric used for all per-chart and corpus numbers
- [Calibration-Schema-v1](Calibration-Schema-v1) — the schema the per-chart calibration tables follow
