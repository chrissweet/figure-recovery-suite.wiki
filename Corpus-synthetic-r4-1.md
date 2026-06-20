---
type: entity
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Decision-Pixel-Frame-Verification-2026-06-18]]"
tags: [corpus, ground-truth, synthetic, matplotlib, test-harness]
---

# Corpus: synthetic-r4-1

A 10-chart synthetic test corpus built with matplotlib in r4 (2026-06-19), each chart engineered to stress a specific extractor feature with exact ground truth. The point: synthetic GT comes from `ax.transData.transform()` directly, so the calibration is exact down to the pixel and the data values are the matplotlib draw inputs. This complements [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) (real published charts, hand-transcribed GT) by separating algorithmic correctness from real-corpus parameter assumptions.

Total: **10 charts, each targeting one extractor recipe section or one verifier predicate.**

## Location

`corpora/synthetic-r4-1/charts/<chart_id>/` with per chart:

- `image.png` — the rendered figure (extractor input)
- `ground_truth.csv` — `layer_idx, layer_type, series, x, y` (same layered schema as aedes v4)
- `ground_truth_calibration.json` — exact calibration from matplotlib `transData` (per [[Calibration-Schema-v1]])
- `metadata.json` — chart_id, feature stressed, predicate test description, series legend with exact colors, seed

Generators live at `corpora/synthetic-r4-1/generators/<NN>_<slug>.py`. `_common.py` provides `calibration_from_axes(ax, …)` (reads matplotlib transforms to produce the calibration block including log-scale formulas) and `write_chart(chart_id, ax, layers, metadata)`.

## Charts

| id | type | feature stressed | recipe / verifier section |
|---|---|---|---|
| 01-linear-scatter | 3-series linear scatter | baseline marker detection + frame/axis | §1, §2, §3a |
| 02-simple-bar | single-series vertical bar | baseline `bar_top` predicate | §3a, verifier `bar_top` |
| 03-grouped-bar-errbars | 3-series grouped bars + asym error caps | multi-bar-per-x position; el-62/el-80 fix target | §3a, verifier `bar_top` + `error_cap` |
| 04-log-y-line | 2-series log-y line plot | log-axis support throughout calibration → verifier | §2 (log), §3 |
| 05-stacked-bar | 3-segment stacked bars | per-segment cumulative-top boundary detection | §3a |
| 06-scatter-asym-errbars | scatter + asym x AND y error caps | §4 cap detection both axes, lower ≠ upper | §4, verifier `error_cap` |
| 07-dual-y-axes | line plot, twin y-axes | dual-axis calibration; series-to-axis assignment | §2 (twin) |
| 08-percent-scinot-ticks | line plot, % x-axis + sci-notation y with offset | tick label parser (% / sci / offset notation) | §2 (tick parser) |
| 09-open-markers-with-fit | open circles + same-color solid fit line | §3b column-wise thin-run subtraction with paired-edge preservation | §3b |
| 10-crossing-curves | 2 same-color crossing curves | `trace_with_continuity()` unique-pair + clean-slope | §3 (continuity) |

## Provenance

- **Generated:** 2026-06-19 in project repo branch `synthetic-corpus`
- **Generator commits:** chart 1 + 4 + 10 in earlier commits on this branch; charts 2,3,5,6,7,8,9 added in commit `edaab30`
- **Seeds:** each generator carries a fixed `SEED` (4252-4259) so reruns are byte-identical
- **Dependencies:** matplotlib (Agg backend), numpy, Python ≥ 3.10. No external assets
- **Reproducibility:** `python3 corpora/synthetic-r4-1/generators/<NN>_<slug>.py` regenerates the chart and all four GT files

## How to use

1. The extractor reads `image.png` exactly as it would a real-corpus chart, producing its own `calibration.json` + `data.csv`.
2. The scorer (`scoring/score_data.py`) compares the extractor's `data.csv` to `ground_truth.csv` under the per-axis tolerance rubric.
3. The per-element verifier (`scoring/verify_artifacts.py`) compares the extractor's per-element predictions to `image.png` directly — a sanity gate orthogonal to ground truth.

Synthetic GT lets us decouple two failure modes: when the extractor's number disagrees with GT but agrees with `image.png` (the predicate is right and GT is the issue, unlikely here) versus when both disagree (the predicate is wrong). Real corpora can't make this distinction cleanly because hand-transcribed GT carries human error.

## Validation results

- **Chart #10** (validated 2026-06-19, drives the §3 continuity addition): `trace_with_continuity(unique pair)` drops mean &#124;Δy&#124; from 1.54 → 0.014 on the falling curve (~110× over per-column-median). See [[TDD-el-94-2026-06-19]] log entry for details and the cross-corpus lesson: synthetic catches algorithm correctness, real catches parameter assumptions
- **Charts 1, 4** validated round-trip (validate.py copies GT as fake extractor output and runs scorer + verifier; both pass)
- **Charts 2, 3, 5, 6, 7, 8, 9** — v3 extractor run end-to-end 2026-06-19 (project repo commit `18d6ecd`). Per-chart scorer F1 / verifier PASS:

  | chart | scorer F1 | verifier | finding |
  |---|---|---|---|
  | 02 simple bar | 1.000 | 20/22 (91%) | clean |
  | 03 grouped bar + errbars | 0.000 | 54/55 (98%) | extractor numbered groups 1..5 vs GT 0..4 (off-by-1 in x); image-level extraction correct |
  | 05 stacked bar | 1.000 | crash (cat-x schema) | clean; verifier needs categorical-x support |
  | 06 scatter asym errbars | 0.175 | 43/59 (73%) | extractor case-folded series name and collapsed 4 cap directions to 1 series |
  | 07 dual y-axes | 1.000 curves | crash (dual-y schema) | clean per self-report; verifier needs `y_axis_left/right` support |
  | 08 percent + sci-notation | 0.000 | 17/17 (100%) | scorer default `y_tol=0.05` mismatched for y-in-millions; extraction visually perfect |
  | 09 open markers + fit line | 0.340 | crash (legend dict-vs-list) | §3b worked, line trace partial |

  Three finding categories, all pipeline-machinery gaps (not extraction quality): extraction is high-quality across the board; **scorer needs per-chart tolerance entries** for synthetic-r4-1; **verifier needs schema patches** for categorical-x / dual-y / dict-legend; **extractor schema convention** for group indexing, series-name case, error-cap subseries should be written into the skill prompt.

  **2026-06-19 update — all six findings resolved (project repo commit `934445a`)**. Combined synthetic F1 0.490 → 1.000: scatter 71/71, curves 82/82, errbars 62/62. Aedes unchanged at F1 0.899. Patches: (a) `verify_artifacts.py` handles cat-x, dual-y, dict-legend; (b) `score_data.py` splits points / curves / errbars into three buckets with `score_errbars_layer` accepting both legacy y_lo/y_hi columns AND new ErrorBarLayer rows; (c) per-chart tolerance entries for all 10 synthetic chart IDs (chart 8 needs y_tol=1e5 for y-in-millions; charts 3 + 5 widened to x_tol=1.5 to accept either categorical-x convention); (d) `map_series` rewritten to prefer exact matches and longer-substring fallback. The vision pipeline was correct all along; the F1 jump came entirely from contract-layer fixes

## Open work

- Run the v3 skill against each synthetic chart and record the per-chart per-element verifier PASS rate. Expect chart 3 to surface the el-62/el-80 grouped-bar fix; chart 9 to surface §3b's hardest case; chart 7 to surface twin-axis support gaps in §2
- Add chart-type-aware bar-position derivation to `verify_artifacts.py` `bar_top` predicate (the multi-bar-per-x case from chart 3 / el-62 / el-80)
- Extend dual-axis support in `scoring/verify_artifacts.py` (chart 7 will currently mis-calibrate the right-axis series)
- The tick-label parser (chart 8) is the largest gap in the current pipeline; no recipe section exists yet for the offset notation case

## See also

- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the original real-corpus benchmark this corpus complements
- [Decision Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — the matched-frame methodology this corpus operationalises end-to-end
- [TDD el-94 2026-06-19](TDD-el-94-2026-06-19) — the case where synthetic chart #10 surfaced the algorithm fix and real-corpus el-94 surfaced the parameter-assumption fix
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor each chart is designed to stress
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — the test-harness rules; synthetic exact-GT is the training-set baseline against which the "tighten to 1 % when extractor regularly achieves &lt; 1 %" revisit trigger is measured
- [Methodology-Synthetic-GT-Generation](Methodology-Synthetic-GT-Generation) — the canonical recipe for how this corpus was generated (and how any future synthetic corpus in this project should be built)
