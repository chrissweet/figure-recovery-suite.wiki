---
type: reference
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Decision-Test-Harness-Principles-2026-06-20]]"
tags: [methodology, synthetic, ground-truth, matplotlib, corpus-design]
---

# Methodology: Synthetic GT Generation

How to assemble a synthetic test corpus whose ground truth is exact (not hand-transcribed). The pattern was established with [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) at r5 and is the canonical recipe for building any future synthetic corpus in this project. Lives at `corpora/synthetic-r4-1/generators/` as the reference implementation.

## Why synthetic

A real-world corpus ([Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014), [Corpus-owid-r6-1](Corpus-owid-r6-1)) has GT that is either hand-transcribed (subject to human error) or downloaded from a curated source (subject to schema drift between the chart and the data). When an extraction-vs-GT mismatch shows up, it could be the extractor or the GT.

A synthetic corpus has GT derived directly from the matplotlib draw commands and the axes' own transform. There is no human in the loop and no schema drift — GT is what matplotlib used to render the pixels. When an extraction mismatch shows up, it is the extractor by definition. This separates algorithm correctness (catchable on synthetic) from parameter assumptions (catchable on real), per [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) and the [r5 report](Report-eval-r5)'s methodology framing.

## The core trick — `ax.transData.transform()`

Every matplotlib Axes carries a `transData` attribute that maps data-space `(x, y)` to display-space `(px_x, px_y_from_bottom)`. The image we save grows downward; flip the y to get image-space `(col, row)`:

```python
def data_to_image_px(ax, x_data, y_data):
    fig = ax.figure
    H = fig.canvas.get_width_height()[1]
    px = ax.transData.transform([(x_data, y_data)])[0]
    col = float(px[0])
    row = float(H - px[1])
    return col, row
```

For linear axes this gives an exact pixel calibration `pixel = (value - b) / m`. For log axes, fit in log10 space: `pixel = (log10(value) - b) / m`. Both formulas are recorded in the GT calibration JSON so any consumer can round-trip without re-running matplotlib.

## Architecture (3 layers)

Reference implementation under `corpora/synthetic-r4-1/`:

1. **`generators/_common.py`** — shared utilities. Two exported functions matter:
   - `calibration_from_axes(ax, image_path, x_scale, y_scale)` — given a drawn Axes, returns the full calibration block (plot_frame_box, axis_calibration with m/b/scale/formula/inverse per axis, data_range, data_extent_box, detection_internals). For dual-y or categorical-x charts the generator emits a customised calibration (see chart 5 and chart 7 of synthetic-r4-1).
   - `write_chart(chart_id, ax, layers, metadata)` — persists `image.png`, `ground_truth.csv` (the layered `layer_idx, layer_type, series, x, y` schema), `ground_truth_calibration.json`, and `metadata.json`. Saves the image AFTER computing the calibration so the bbox reflects the on-screen layout.

2. **`generators/NN_<slug>.py`** — one file per chart. Each file:
   - declares the chart's `SEED` (fixed for byte-identical reruns)
   - draws the chart with matplotlib
   - assembles the `layers` list (one entry per data layer: Scatter Plot / Line Graph / Spline Chart / Grouped Column Chart / ErrorBarLayer / StackedSegmentLayer) and the `metadata` dict (chart_id, feature_stressed, axis titles + units, series_legend with hex colors + marker shapes, generator path, seed, predicate test descriptions)
   - calls `write_chart(...)` to emit the four files

3. **`validate.py`** — round-trip harness. Copies the GT files as a fake extractor output and runs the scorer + verifier. Establishes that the scorer / verifier agree with the GT before any extractor is pointed at the corpus. If round-trip fails, the corpus or the scorer is broken; fix before treating extraction failures as real.

## One chart, one stressed feature

Each synthetic chart targets ONE specific extractor recipe section or verifier predicate. This is the design discipline — a chart that mixes multiple stressors makes failure attribution hard. Synthetic-r4-1's 10 charts hit:

- linear scatter (baseline)
- simple bar (baseline `bar_top` predicate)
- grouped bar + asym error caps (multi-bar-per-x position; el-62/el-80 failure mode)
- log-y line (log-axis calibration; `data_to_pixel(value, m, b, scale="log10")`)
- stacked bar (per-segment cumulative-top boundary)
- scatter with asym x AND y error bars (§4 cap detection in 4 directions)
- dual y-axes (twin-axis calibration + series-to-axis assignment)
- percent + sci-notation ticks (tick label parser stress)
- open markers fused with same-color solid fit line (§3b paired-edge subtraction)
- two same-color crossing curves (§3 `trace_with_continuity()`)

## Series-name convention (CRITICAL)

The GT generator MUST use the series name that the legend label printed in the chart — verbatim. If the legend prints `"Power law: 500 / t^1.6"`, the GT series name should start with `"Power law"` (or `"Power_law"`), not a Python identifier like `"power_law"`. A subagent reading the rendered chart will naturally extract the legend-label prefix; if the GT generator drifts (snake_case identifier vs verbose label), the scorer's series mapping fails even though extraction is correct.

This is convention 2 in SKILL.md Phase 5 and was [retrofitted into chart 04 at r5](Report-eval-r5) after the divergence cost the chart 0.345 in F1. New generators inherit this discipline.

## GT format choices for each chart type

The generator chooses the layered schema per chart:

- **Scatter / line**: one Line Graph (or Scatter Plot) row per (series, x, y) tuple
- **Bar**: one Grouped Column Chart row per bar; x is the bar's CENTER (group + offset_i for grouped bars), not the group tick center
- **Stacked bar**: one StackedSegmentLayer row per (series, group) at the cumulative-top y value; raw per-segment values recoverable by subtraction
- **Error caps**: one ErrorBarLayer row per cap at the cap's data-space (x, y); cap-direction series names use the four reserved labels `y_err_upper`, `y_err_lower`, `x_err_left`, `x_err_right`
- **Categorical x**: 0-indexed (matches matplotlib's `np.arange(N)`); the calibration block carries `category_centers_px` instead of m/b

These match the five `data.csv` conventions in SKILL.md Phase 5. Generator and extractor share the same schema so the scorer can pair-match cleanly.

## How to add a new chart to an existing synthetic corpus

1. Write `corpora/<corpus>/generators/NN_<slug>.py` using one of the existing files as a template. Pick `NN` to position in the corpus.
2. State the **one** feature the chart stresses in a top-of-file docstring. If two features end up entangled, split into two charts.
3. Generate the chart: `python3 corpora/<corpus>/generators/NN_<slug>.py`. View `image.png` to confirm the chart matches intent.
4. Round-trip-validate: `python3 corpora/<corpus>/validate.py` — scorer should report F1 = 1.000 against the GT-copy fake extractor. If not, the GT generator has a bug.
5. Update [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) (or whichever corpus's wiki page) with the new chart's row.

## How to bootstrap a NEW synthetic corpus

1. Create `corpora/<new-corpus>/charts/` and `generators/` directories.
2. Copy `corpora/synthetic-r4-1/generators/_common.py` and `validate.py` over. They are corpus-agnostic.
3. Pick the features the new corpus should stress (in stable matplotlib idioms; if a feature can't be cleanly rendered with `ax.plot` etc., consider whether the test is well-posed).
4. Write one generator per chart. Run each. Confirm visually.
5. Round-trip-validate.
6. File a `Corpus-<new-corpus>` wiki page following [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) as the template.

## What synthetic does NOT catch

Per [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) and the [r5 methodology framing](Report-eval-r5): synthetic catches algorithm correctness; it does NOT catch:

- **Noise, occlusion, resolution loss** that real chart families always have (color collision in dense regions, marker clusters merging, sub-pixel resolution limits on extreme dynamic range axes)
- **Real-world conventions** (legend at line endpoints, SI-suffix tick labels, dollar prefixes, percent labels, BCE x-axes — these are common in OWID, never in matplotlib defaults)
- **Series-name model ambiguity** (when color encodes a categorical, does each color get its own series or all pool together?)

These need a real-world corpus to surface. Synthetic is a *complement* to real, not a *replacement*.

## See also

- [Corpus synthetic-r4-1](Corpus-synthetic-r4-1) — the reference 10-chart corpus this methodology is realised in
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the real-world corpus this methodology complements
- [Corpus owid-r6-1](Corpus-owid-r6-1) — the second real-world corpus, GT downloaded from OWID's API (a different generation pattern, also no human transcription)
- [Decision Test-Harness Principles 2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — governs how GT is treated regardless of how it was generated
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — the extraction methodology these corpora test
- [Report eval-r5](Report-eval-r5) — the methodology framing this generation pattern operationalises
