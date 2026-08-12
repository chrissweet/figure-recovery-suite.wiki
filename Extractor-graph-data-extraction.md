---
type: entity
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Calibration-Schema-v1]]"
  - "[[Scoring-Rubric]]"
  - "[[Corpus-aedes-aegypti-2014]]"
tags: [extractor, claude-code, opencv, pure-vision, baseline]
---

# Extractor: graph-data-extraction

A pure-vision (OpenCV + matplotlib) extractor, packaged as a Claude Code skill. The first extractor entered in this benchmark and the de facto baseline. The same artifact is shipped from the upstream [chrissweet/AI_skills](https://github.com/chrissweet/AI_skills) repo and is installed project-locally at `.claude/skills/graph-data-extraction/` for testing.

## What it does

Implements the [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) end-to-end:

1. Load image, view, identify chart type and hazards
2. Calibrate axes from tick-label positions (linear, with the `bot-10` y-band crop fix)
3. Extract by chart type using one of the recipes in `references/extraction_recipes.md`
4. Re-plot the extracted CSV with matplotlib, view side-by-side with source
5. Write `data.csv`, `replot.png`, and a [Calibration-Schema-v1](Calibration-Schema-v1) `calibration.json`

## Recipes implemented

- **§2 Scatter** — HSV color mask + CC + centroid + area-ratio k-means split for overlapping markers
- **§2a Error bars** — `walk_with_gap` to bridge the marker disk between error-arm halves
- **§2b Grayscale-shape scatter** — area/density classifies filled-disk / solid-square / open-diamond
- **§3 Line/curve** — one color mask per series; per-column median row
- **§3a Marker-on-line** — erode connector line (kernel = line width + 2 px), then CC + centroid
- **§3b Fit-curve subtraction** — per-column thin-run subtraction with paired-edge preservation
- **§4 Bar** — color mask + top of fill
- **§4a Bar via outline** — for stippled fills that CC fragments
- **§4b Upper error-bar caps** — horizontal run above bar top, ≥ 5 rows above the bar's own edge

## Where it lives in this repo

- Project-local install (Claude picks up automatically): `.claude/skills/graph-data-extraction/`
- Per-chart outputs: `extractors/graph-data-extraction/results/<corpus>/<chart_id>/`
- Per-corpus aggregate: `extractors/graph-data-extraction/results/<corpus>/set_calibration.json`, `scoring.json`
- Reports: `docs/<corpus>_eval_r3.pdf`, `docs/<corpus>_full_report.pdf`

## Hazards documented

The skill calls out hazards directly inline in METHODOLOGY.md and the recipe pages. The biggest five:

- **Legend occlusion** — a legend swatch is the same color as a series; wipe out the legend box on `mask_area` *before* the color mask. Widen exclusion by ~30 rows past visible text to absorb descenders.
- **Dashed/dotted fit lines sharing a series color** — dash segments survive erosion as marker-sized blobs. Filter by aspect ratio `max(w,h)/min(w,h) > 2.5`.
- **Gridline/series color collision** — raise the saturation floor in the color mask.
- **Overlapping markers** — area-ratio + k-means split.
- **X-axis "0" label bleeding into y-tick band** — cap the y-band crop at `bot − 10`.

## Documented failure modes (from METHODOLOGY.md)

These are the ones validated on [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014):

1. **Filled markers sitting on a solid same-color curve** — ~~fundamentally not fixable column-wise, because inside the marker's own columns there's no "outside the marker" to use as evidence. Validated on el-94 27°C, Recall = 0.56.~~ **Closed 2026-06-19**: the [TDD el-94 pass](TDD-el-94-2026-06-19) implemented a 3×1 vertical opening + 2×2 dilation fix on branch `image-matching-extraction`. 27 °C series went from 14 detected to 25 — matches the audit's expected truth count. The fix lives in `references/extraction_recipes.md §3b` as a new "Filled-square markers fused with a same-color solid curve" subsection.
2. **Dotted curves with marker-height-spaced dots** — pair-preservation keeps them as phantom open markers.
3. **Steep curves** — at near-vertical sections, per-column thickness exceeds `thin_h` and the curve gets classified as "thick = marker" and preserved.
4. **Crossing curves** — two thin runs at marker-height spacing get preserved as a phantom open marker. (Partially addressed 2026-06-19 with §3 `trace_with_continuity()`, validated on el-94 fit curves — still untested on the marker-mimicking variant.)

The skill is honest about these in its own METHODOLOGY.md.

## Performance on aedes-aegypti-2014

```
GT points: 251
Predicted: 239
TP: 220   FN: 31   FP: 19

Precision = 0.921
Recall    = 0.876
F1        = 0.898
Jaccard   = 0.815
```

Five of eight charts F1 = 1.00. The remaining errors concentrate in three charts hitting the documented failure modes above. Headline rounded F1 = 0.90. Numbers sourced from [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) and [Report-aedes-2014-full-report](Report-aedes-2014-full-report); the corresponding machine-readable score file is `extractors/graph-data-extraction/results/aedes-aegypti-2014/run3_scoring.json`.

**Important caveat from a later audit** ([Phase-4 Audit 2026-06-18](Phase-4-Audit-2026-06-18)): the TP/FN/FP scoring above only counts marker points. A workflow-driven side-by-side audit of replot vs original found that **5 of 8 charts have severity-high mismatches the scorer doesn't see**: missing trend lines (el-60-b, el-75), missing fit curves (el-94, el-100), missing error bars (el-80), and continuous-pixel bar x-positions not snapped to categorical ticks (el-62, el-80). The extractor's `run3_meta.json` files self-report several of these gaps. The 12 ranked refinements live in the audit page and at `TODOS.md` in the project root.

**Follow-up pass** ([Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18)): a parallel `extractors/graph-data-extraction/results-v2/aedes-aegypti-2014/` directory holds the re-extracted outputs (trend lines, fit curves, error bars, categorical x, relaxed blue filter for el-100's dense column on the dashed fit line). New scoring: Precision 0.894, Recall 0.873, F1 0.883, Jaccard 0.791 — a 0.015 F1 drop in exchange for closing seven of the eight audit-flagged charts. The eighth (el-94 27°C squares on the solid fit curve) is documented failure mode #1 below and was deferred. A new `scoring/phase4_check.py` enforces a gating assertion that refuses to mark a chart done while metadata self-reports a gap; gate state is 4/8 → 7/8 PASS between `results/` and `results-v2/`.

**Per-element image-matching verifier** (2026-06-19, commits `7550ac5` + `8ebd10c`): `scoring/verify_artifacts.py` consolidates the methodology the three TDD passes exercised in ad-hoc form. It derives the list of per-element artifacts the extractor committed to (frame box, axis lines, tick centers, legend box, marker centroids, line endpoints, line samples, bar tops, error caps) from `calibration.json` + layered `data.csv` + `chart_metadata.json`, runs a type-specific predicate per artifact against `image.png` within a per-type epsilon tolerance, and emits `verification.json` + `verify_overlay.png` (every artifact drawn green for pass, red for fail). After one predicate refinement for grouped-bar charts (widen the column search window to ±70 px so the predicate finds the actual bar position rather than the tick center it shares with the middle bar of the group), the corpus result is **439/476 = 92.2 %** pass rate. **el-94 reaches 107/107 (1.000)** — the chart that went through the full TDD pass plus the audit-row-7 defect closure is consistent with `image.png` at every artifact tested. el-62 went 0.64 → 0.82, el-80 went 0.43 → 0.75 with the bar-search fix; the remaining sub-corpus-mean rates on el-62 and el-80 come from the same tick-center and axis-line predicate thresholds that affect other charts (predicate tuning, not extraction quality).

**v3 corpus sweep** (2026-06-19): a third `results-v3/aedes-aegypti-2014/` directory holds the full corpus re-extracted under the cumulative TDD lessons (V_max=255, line/spline layered `data.csv`, `chart_metadata.json`, audit-row-7 27 °C fix, etc.). The layer-aware `scoring/score_data.py` reports:

| layer    | results/  | results-v2/ | results-v3/ |
|----------|-----------|-------------|-------------|
| scatter  | 0.890     | 0.869       | **0.903**   |
| curves   | 0.000     | 0.890       | **0.924**   |
| errbars  | 0.000     | 0.914       | **0.914**   |
| **combined** | **0.630** | **0.879** | **0.912**   |

Cumulative lift over the audit-time baseline: **+0.282 combined F1**. The scatter gain comes from el-94's audit-row-7 fix (27 °C series 14 → 25 markers) and el-88's three phantom legend rows being dropped; the curves gain comes from the layered `data.csv` schema letting the scorer grade trend lines and fit curves directly. Errbars unchanged from v2.

## Iteration history

The skill evolved across three passes against the corpus, with each pass surfacing failure modes that fed back into the recipes:

- **Pass 1** (baseline) — covered the four canonical chart types and the canonical hazards. Three charts came back rough: el-88 (under-counted gray squares, over-counted diamonds), el-94 (worst), el-100 (over-counted by dashed-line fragments).
- **Skill update v1 → v2** — added §2a, §2b, §3a, §4a, §4b, the aspect-ratio dashed-line filter, the legend-text descender hazard, and the x-tick bleed fix.
- **Pass 2** — el-88 and el-100 went rough → clean. el-94 partially improved.
- **Skill update v2 → v3** — added §3b fit-curve subtraction and the honest "what this covers vs not" assessment.
- **Pass 3** (final scoring) — el-94 30°C improved; 27°C still failed (the validated filled-on-solid-curve case). Two bugs caught at Phase 4: §3b mis-applied to el-88 (no fit curves), and a bar-chart replot filter that dropped GC1/GC3.
- **Skill update v3 → v4** (2026-06-19, project repo commit `2c0fbff` on `main`, post-r5) — five `data.csv` schema conventions added to SKILL.md Phase 5, derived from the [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) v3 run which exposed contract drifts the aedes corpus could not (because hand-transcribed GT had its own ambiguity): (1) categorical x is 0-indexed; (2) preserve series-name case; (3) error caps as separate per-direction series in `ErrorBarLayer` with reserved names `y_err_upper` / `y_err_lower` / `x_err_left` / `x_err_right`; (4) grouped-bar x is each bar's CENTER (group + offset_i), not the group tick center; (5) dual y-axes use an `axis` column on data rows and `axis_calibration.y_axis_left` / `y_axis_right` in calibration. Parallel call-outs in recipe §4 (bar chart) and §2a (error bars). Each convention ties to a specific synthetic chart that surfaced its absence.

Full history in `docs/aedes-2014_full_report.pdf`. The bug-discovery story is the strongest argument for the Phase-4 close-the-loop rule.

## Upstream

Canonical source: [chrissweet/AI_skills/skills/graph-data-extraction/](https://github.com/chrissweet/AI_skills/tree/main/skills/graph-data-extraction). The copy in this repo at `.claude/skills/graph-data-extraction/` is mirrored from there.

If you update the canonical version, sync the local copy:

```bash
cp -R ~/Documents/projects/CRS_research/AI_skills/skills/graph-data-extraction/* \
      .claude/skills/graph-data-extraction/
```

(Or use the AI_skills repo's `scripts/install-skills.sh` to push the canonical into `~/.claude/skills/`, then re-copy.)

## Dependencies

Python 3 + `opencv-python-headless` + `numpy` + `matplotlib`. Optional `scikit-learn` for the k-means split. Poppler (`pdftoppm`) for PDF page rendering.

## See also

- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the workflow this skill implements
- [Calibration-Schema-v1](Calibration-Schema-v1) — the calibration JSON it emits in Phase 5
- [Scoring-Rubric](Scoring-Rubric) — how its `data.csv` is graded
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — corpus benchmarked above
- [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) — pass-3 per-chart scoring report
- [Report-aedes-2014-full-report](Report-aedes-2014-full-report) — adds the Pass 1 → v1→v2 → Pass 2 → v2→v3 → Pass 3 iteration history
- [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) — retrospective that flagged 5/8 charts with severity-high visual mismatches the scorer doesn't see
- [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18) — follow-up pass that produced `results-v2/` and the `scoring/phase4_check.py` gate
- [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20) — data-driven critique of this extractor's `verify_artifacts.py` replot loop. 0 of 72+ marker/line errors caught on 5 examined charts; calibration-drift catches are the real value. Motivates the design of a new feedback-loop-first extractor
- [Analysis-Feedback-Loop-Off-Course-2026-06-21](Analysis-Feedback-Loop-Off-Course-2026-06-21) — the new-extractor effort went off-course because it operated on output rows instead of feeding signals back into THIS extractor's parameters. v3 (this extractor, F1 = 0.90 / recall = 0.87 on aedes) remains the baseline; no measured improvement OR regression against it from the `feedback-loop-extractor` branch work. The pixel renderer and per-color count signal from that work ARE worth keeping as future inputs to a properly parameter-targeted feedback loop on this extractor
- [Experiment-Free-Rein-Transcript-Review-2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — transcript review proposing this extractor's cv_oracle tool surface be seeded with the 4 contaminant fixes (legend leak, in-plot labels, color collision, threshold-vs-fill) that free-rein currently rediscovers per chart
- [Analysis-Attention-Map-Visualization-2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — a live per-step attention emitter (its open follow-up) would attach to this extractor's cv_oracle tool surface as an observability layer
