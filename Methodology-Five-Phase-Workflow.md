---
type: synthesis
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Calibration-Schema-v1]]"
  - "[[Scoring-Rubric]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [methodology, chart-digitization, workflow, validation, calibration]
---

# Methodology: Five-Phase Workflow for Chart Digitization

The reference methodology for any extractor benchmarked in this suite. Pulled from the `graph-data-extraction` skill's `METHODOLOGY.md` and adapted for the benchmark layout.

The single most important idea: **digitization is not done until the extracted data has been re-plotted and compared against the source image.** A column of numbers gives no way to see that the calibration is off by a few percent, that a legend box silently clamped a stretch of a curve, or that a dark trend line was misread as data points. Those errors are obvious the instant the re-plot is overlaid on the source. Build this loop in from the start; treat it as the definition of "done."

## The five phases

### Phase 1 — Obtain a clean, high-resolution image

Resolution is accuracy: more pixels per data unit means smaller reading error. For figures inside PDFs, render the page at 300 DPI (`pdftoppm -png -r 300 -f PAGE -l PAGE`) rather than using a low-res embedded image. View the image before writing any code to identify the chart type, axis ranges, series and colors, and hazards (a legend over the data, dense markers, log axes, gridlines colored like a series). Crop to one panel at a time.

### Phase 2 — Calibrate pixel space to data space

This determines whether every number is right or wrong. Find the plot frame, then find the pixel positions of at least two tick labels per axis and pair them with the printed tick values. Fit `value = m·pixel + b` (or fit in log space for log axes).

Two cautions that catch most mistakes:

- **Do not assume the axis begins at the frame edge.** Plotting libraries inset the first tick. Anchor on labeled ticks.
- **Sanity-check the fit** by plugging the tick pixels back in and confirming you recover the printed values. If 0.0 comes back as 0.06, the tick detection caught stray text (often a rotated axis title); narrow the detection band and refit before going on.

The calibration output is captured in a [Calibration-Schema-v1](Calibration-Schema-v1) JSON file alongside the extracted CSV.

### Phase 3 — Extract by chart type

Per-type recipes from the skill:

| Chart type | Approach |
|---|---|
| Scatter (colored) | HSV color mask → CC + centroid; split overlapping markers by area-ratio + k-means |
| Scatter with error bars | + `walk_with_gap` to bridge the marker disk between error-arm halves |
| Grayscale-shape scatter | Density classification: filled disk / solid square / open diamond |
| Line / curve | One color mask per series; per x-column take the median row |
| Line with markers at integer x | Erode connector line (kernel = line width + 2 px), then CC + centroid |
| Scatter + same-color fit curve | Per-column thin-run subtraction with paired-edge preservation, THEN CC |
| Bar | Per bar's x-band, find top of colored fill |
| Stippled / dotted bar fill | Detect bar tops by horizontal dark border (gray<160, run ≥ 60% of bar width) |
| Histogram | Per x-column top of colored region; report per-bin envelope |

The failure modes that matter are not the happy-path code but the hazards: legend occlusion (a series-colored box over the data), gridline/series color collision, overlapping markers, and decorations (trend lines, error bars) matching a series color. **Filter detections to inside the plot frame and to plausible value ranges before converting.**

### Phase 4 — Re-plot and close the loop (REQUIRED)

Re-plot the extracted CSV with the same chart type, axis ranges, and series colors as the original, then compare side-by-side. Check that series shapes, orderings, crossings, and endpoint values match. A monotonic series that suddenly jumps or flatlines is almost always a legend-occlusion artifact from Phase 3: repair the occluded x-span by linear interpolation between the clean neighbors on each side, regenerate the CSV, and re-plot again.

For scatter plots where the original printed a regression equation or R², refit the extracted points and compare; close agreement is strong evidence of fidelity, divergence signals a calibration or detection error.

**The Phase-4 step catches bugs that no amount of careful Phase-3 work would surface.** During the first benchmark run on the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) corpus it caught two bugs: a fit-curve subtraction applied to a chart with no fit curves (which wiped legitimate marker outlines), and a bar-chart replot filter that silently dropped GC1/GC3 bars whose centroids sat between ticks. Both were invisible in the data CSV.

### Phase 5 — Deliver with honest caveats

Write the corrected CSV, save the reconstruction image, and emit the [Calibration-Schema-v1](Calibration-Schema-v1) `calibration.json` so downstream consumers can locate any data point in pixel coordinates. State plainly that the data is pixel-estimated, not the original: give an error budget tied to the calibration (e.g. ±0.3 in x, ±0.5 in y), name any spans that are interpolations rather than direct reads, note likely undercounts in dense clusters, report the scatter refit comparison, and recommend the original source data for anything beyond drafts or rough re-analysis.

If Phase 4 changed values, say the corrected file supersedes earlier intermediate ones.

## Why the loop is non-negotiable

Every other phase can be done carefully and still produce wrong numbers, because the things that go wrong (calibration offsets, occlusions, color collisions) are systematic and invisible in the output table. The re-plot converts an invisible numeric error into a visible geometric mismatch. It is cheap, it is fast, and it is the only step that actually proves the extraction worked.

## What this method covers, and what it doesn't

Moderately general, not universal. Honest framing matters because over-claiming wastes the user's time when the method silently under-performs.

**Carries across most matplotlib-style and Excel-style figures:**

- the five-phase workflow itself
- tick-cluster calibration (with the y-band crop above the x-axis to stop the corner "0" label from contaminating the fit)
- legend-bounding-box exclusion *before* color masking
- the erode-by-(line-width + 2) trick to recover discrete markers from a line+marker plot
- the aspect-ratio > 2.5 filter for dashed-line fragments
- the close-the-loop validation step

**Numeric thresholds are chart-specific.** HSV ranges are tuned for high-saturation matplotlib defaults plus common Office-y palettes. Pastels, transparent fills, dark themes, and custom corporate palettes need re-tuning. `thin_h`, `marker_span`, gray cutoffs, erosion kernel sizes, and mask exclusion rectangles are hand-set per figure. There is no autonomous "drop image in, get CSV out" mode.

**The fit-curve subtraction recipe has four documented failure modes:**

1. *Filled markers sitting on a solid same-color curve*: fundamentally not fixable column-wise. Validated under-count on the el-94 27°C series, recall 0.56.
2. *Dotted curves with dots at marker-height-spacing*: pair-preservation keeps them as phantom open markers.
3. *Steep curves*: per-column thickness exceeds `thin_h` and the curve is preserved.
4. *Crossing curves*: at a crossing, two thin runs at marker-height spacing get preserved as a phantom open marker.

True generality would require a learned marker-detection model or a UI workflow where the user clicks one marker and the system template-matches the rest. Both are out of scope for a pure-vision skill.

## Apply this methodology to your extractor

Any extractor benchmarked here should:

1. Document its calibration in the [Calibration-Schema-v1](Calibration-Schema-v1) format and emit one per chart.
2. Produce a Phase-4 re-plot alongside `data.csv` and commit it.
3. Run [Scoring-Rubric](Scoring-Rubric) against ground truth and commit `scoring.json` next to the per-chart outputs.
4. State failure modes honestly in a report under `docs/`.

## See also

- [Calibration-Schema-v1](Calibration-Schema-v1) — the calibration JSON format produced in Phase 5
- [Scoring-Rubric](Scoring-Rubric) — how extractor outputs are scored against ground truth
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the first extractor entered in the benchmark
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the first corpus, with the bugs Phase 4 caught
- [Report-aedes-2014-full-report](Report-aedes-2014-full-report) — Part 2 summarises this workflow; Pass 3 narrates the two Phase-4-caught bugs end-to-end
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — governs what this workflow's outputs are scored on (accuracy + recall) and the rules for treating GT during evaluation
- [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20) — assessment of how well Phase 4's current replot loop catches the extraction errors this workflow needs to surface
