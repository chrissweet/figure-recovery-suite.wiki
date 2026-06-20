---
type: decision
up: "[[index_figure-recovery-suite]]"
decided_at: 2026-06-18
derived_from:
  - "[[Phase-4-Close-The-Loop-2026-06-18]]"
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Extractor-graph-data-extraction]]"
related:
  - "[[Phase-4-Audit-2026-06-18]]"
  - "[[Scoring-Rubric]]"
tags: [methodology, phase-4, verification, decision, pixel-frame, image-matching]
---

# Decision: Phase-4 verification belongs in the source image's coordinate frame

A design decision that changes how the [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) Phase 4 closes the loop. Made on the project repo's `image-matching-extraction` branch as the direction-setting decision for the next pass on [Extractor-graph-data-extraction](Extractor-graph-data-extraction).

## Question

How should the Phase-4 closed-loop check actually be performed: render the extracted data as a fresh matplotlib figure and compare it to `image.png` side by side, or place the extracted data into the source image's own coordinate frame and verify per-artifact alignment within an epsilon?

## Context

The [Phase-4 Close-The-Loop pass](Phase-4-Close-The-Loop-2026-06-18) produced 8/8 visual ✓ judgments using the side-by-side replot approach. Reflecting on what those judgments actually examined: the eyeballing only checked whether the same *elements* existed in `replot.png` and `image.png` — a trend line in both, three marker shapes in both, error bars in both. Every quantitative claim the methodology hoped to verify (calibration drift, position accuracy, counts in dense clusters, dash-fragment misclassification) was unreachable because the two figures live in different coordinate frames: different aspect ratios, different padding, different axis tick spacing, different font widths shifting the plot area inside the figure. The eye cannot register sub-pixel discrepancies across two such figures.

This was visible in concrete cases this session:
- el-100 dense column at x ≈ 0.34: 16 GT markers stack at near-identical x. The side-by-side replot rendered the column as a blob; visual inspection couldn't tell 11 markers from 18 markers.
- el-60-a calibration drift on the right half of the x-axis: known to the audit, invisible at the by-eye scale.
- el-94 27 °C scatter fused with the solid fit curve: the v2 replot displayed the three curves and the scatter, side-by-side eyeballing passed it, but the scatter undercount remained real (and was flagged by the gate, not by the replot).

The information one gets from "open `image.png` and `replot.png` side by side" is exactly the information one gets from opening `image.png` alone: which elements are present in the source. The replot adds no comparison signal because it does not share a coordinate frame.

## Options considered

### A. Keep the by-eye side-by-side replot

**Pros:** Already implemented; matplotlib renders work for free; familiar workflow.
**Cons:** Only verifies element existence. Cannot detect calibration drift, sub-pixel position errors, or count discrepancies in dense clusters. The session this decision came out of had to use ground truth (`12.959 vs GT 12.903`) for every actual quantitative comparison; the replot did not contribute.

### B. Render the replot at the source image's exact axes-pixel geometry, then side by side

**Pros:** Same workflow, but at least the two figures would share scale; eyeballing a 0.4-day x-axis drift would become possible.
**Cons:** Significant matplotlib gymnastics to set axes-in-pixels precisely. Still leaves the comparison as a per-figure overlay-by-mental-superposition step, which is fragile. Does not naturally extend to per-element verification.

### C. Render extracted data directly onto a copy of `image.png` as a colored overlay

For each extractor-detected artifact (axis line, tick center, marker centroid, line endpoint, curve sample, bar top, error-bar cap, legend box), map back to source-image (col, row) via calibration and draw at that position. Save `overlay.png`.

**Pros:**
1. Same coordinate frame as source — direct coincidence check at any zoom level.
2. Per-artifact: each pixel-space decision the extractor committed to is independently visible and checkable. Calibration drift shows as the axis line being off; legend-pixels-as-markers shows as a centroid in the legend region; dash misclassification shows as a "marker" centroid sitting on a stroke pixel that other markers don't sit on.
3. Per-element epsilon: each artifact type can carry its own tolerance (axes sub-pixel, markers ~2-3 px, line endpoints ~5-10 px).
4. **No ground truth required** — the source image itself is the reference. Generalises to any chart in the wild.
5. Output is automatable: count source-image dark pixels within epsilon of each detected artifact; report coverage as a metric.

**Cons:** Requires writing the overlay renderer. Each artifact type needs its own draw convention. Per-element epsilon table must be defined.

### D. Pure-numerical scoring (the layered `score_data.py` route)

**Pros:** Already implemented; combined F1 + per-layer breakdown.
**Cons:** Requires GT, so does not extend to wild charts. Pairs in data space, not pixel space; cannot diagnose *which step* of the pipeline a discrepancy came from.

## Decision

**Option C.** The Phase-4 closed-loop verification renders every detected pixel-space artifact on a copy of `image.png` and checks coincidence within a per-artifact epsilon. The matplotlib `replot.png` is retained as an auxiliary debugging artifact but is no longer the Phase-4 evidence; `overlay.png` is.

The layered numerical scorer (Option D) is kept alongside as the **graded** rubric when GT is available, but the **verification** rubric is the pixel-frame overlay.

Initial per-element epsilon table (to be tuned on the corpus during step 4 of the branch's work):

| artifact            | epsilon (source-image pixels) |
|---------------------|-------------------------------|
| axis line           | 1 px                          |
| tick label center   | 2 px                          |
| marker centroid     | 2-3 px (per-chart marker size) |
| trend-line endpoint | 5-10 px                       |
| fit-curve sample    | 2-3 px                        |
| bar top row         | 2 px                          |
| error-bar cap row   | 2 px                          |
| legend box edge     | 5 px                          |

## Rejected alternatives

- **Option A** (side-by-side as-is) — rejected because reflection on the close-the-loop session showed it adds no comparison signal beyond opening `image.png` alone. Existence-only checks do not justify the Phase-4 step.
- **Option B** (scaled side-by-side) — rejected because direct overlay (C) dominates it on every dimension at a similar implementation cost.
- **Option D** (numerical only) — kept *alongside* C, not *instead of* C, because D requires GT and C does not. C is the primary verification; D is the corpus-grade rubric.

## Revisit triggers

- A chart type emerges where pixel-frame overlay does not factor cleanly into "axes + ticks + markers + lines + bars + legend" artifacts (e.g. heatmaps, treemaps, raster-fill scientific plots). In that case the per-element epsilon framework breaks down and the decision should be re-opened for the affected chart type.
- The per-element epsilon table proves un-tunable on the corpus — i.e. there exists no setting where the corpus's correct extractions pass and the corpus's known defects fail. Then either the epsilon abstraction is wrong or per-element drift is the wrong metric.
- A ground-truth-free use case (charts in the wild) ships and the pixel-frame overlay produces too many false positives to be useful. Then add a per-artifact context check (e.g. detected marker centroid must be at the centroid of a connected dark blob, not just within epsilon of one).

## See also

- [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18) — the close-the-loop session that surfaced the side-by-side check's blind spot
- [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) — original audit; the failure modes the audit listed are the same ones pixel-frame overlay would catch in one shot
- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the methodology this decision amends at Phase 4
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the extractor the new approach will be evaluated against on the `image-matching-extraction` branch
- [Scoring-Rubric](Scoring-Rubric) — the numerical (data-space) rubric the pixel-frame overlay complements
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — names this verifier as a diagnostic in service of the accuracy-and-recall objective, not the deliverable itself
- [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20) — data-driven evaluation of how well this verifier actually delivers its stated diagnostic role; finds it catches calibration drift well but misses marker/line-level errors (0 of 72+ on examined charts), and names two new predicates that would close the gap
