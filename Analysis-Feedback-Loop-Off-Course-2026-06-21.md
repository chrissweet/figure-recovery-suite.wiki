---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Analysis-Replot-Loop-Efficacy-2026-06-20]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Report-aedes-2014-eval-r4]]"
  - "[[Decision-Test-Harness-Principles-2026-06-20]]"
related:
  - "[[Methodology-Five-Phase-Workflow]]"
tags: [analysis, methodology-critique, feedback-loop, off-course, course-correction, user-diagnosis]
---

# Analysis: Feedback-Loop Extractor Went Off-Course (2026-06-21)

## Question

What went wrong during the construction of the `feedback-loop-extractor` branch? The plan was to take the working v3 `graph-data-extraction` skill (F1 ≈ 0.90 on aedes-aegypti-2014, recall ≈ 0.87) and improve it via extract → re-render → diff → density-guided fine-tune. After a week of iteration, the loop is not improving the extraction. The user (2026-06-21) named the divergence:

> "Prior to this repository we had an extractor that was 90% accurate and 87% recall. The plan was to take that successful recipe and improve it. This doesn't seem to be happening. My expectation: use old accurate method → re-render and take diff → use density to fine tune. What went wrong?"

## Context

Branch `feedback-loop-extractor` (project repo) created 2026-06-20 from the design at [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20). Initial design proposed two predicates (negative-space coverage check, glyph-vs-line discriminator) as gap-closers and a pixel-replot loop as the verification primitive.

Across the next two days, iterations were built and run on aedes el-100 (chosen because it's the worst-known-marker-error chart in the corpus):

1. Per-series IoU compare → diverged (mean IoU dropped 0.22 → 0.14 over 4 iterations)
2. Image-presence-mask diff + drop/add update → net residual got worse (+3,047 px missed)
3. Per-CC absdiff classification → net residual still worse (+343 px)
4. Per-CC sub-region decomposition → still worse (+343 px), 0 adds because global autotune failed
5. Local-crop per-CC analysis → 49 adds happened but residual went +3,423 (drew markers where source had thin lines)
6. **Per-color count balancing** → 70 % reduction in per-color over-ink in a single iteration (the first real productive signal)

Through all six iterations, the v3 baseline F1 was never re-measured. The loop's output was scored on per-pixel diff residual or per-color count balance, neither of which is what the project is trying to optimise (F1 against GT).

## Analysis

### What the plan was supposed to be

Per the user's stated expectation, the loop should:

1. **Start from v3's output** — the working extractor with known F1 = 0.90 / recall = 0.87 on aedes
2. **Re-render** the extracted data
3. **Take diff** between source and replot
4. **Use density** (per-color pixel count, CC density distribution) as the **fine-tune signal** for v3's PARAMETERS — color tolerances, marker-shape thresholds, line stroke detection, cluster splitter, fit-curve subtraction sensitivity
5. **Re-run v3 extraction with tuned parameters**
6. Iterate until density balance is achieved
7. Measure improvement against v3 baseline F1

### What was actually built

The branch built a parallel architecture that:

1. Took v3's `data.csv` as the bootstrap claim set (correct)
2. Re-rendered via a new pixel-precise renderer (correct, matplotlib-free)
3. Computed diff signals (per-pixel absdiff; per-series IoU; per-color count) — correct primitive
4. **Manipulated v3's output rows directly** (drop / add rows in `data.csv`) instead of feeding signals back into v3's extraction parameters
5. **Never re-ran the v3 extractor with tuned parameters**
6. **Never measured improvement against v3's F1 baseline** — measured per-pixel residual or per-color count instead

The architectural error is at step 4: the loop operated at the wrong layer of abstraction. The signals were correct (eventually the per-color count balance worked productively); the *target* of those signals was wrong. Manipulating output rows is shallow editing; tuning extraction parameters and re-running is the actual feedback the architecture promised.

### Concrete evidence of the wrong layer

- The local-crop attempt added 49 markers because the source crop had blue pixels in regions where the replot was white. But many of those blue pixels were dashed-line fragments, not missing markers. v3's `extract_markers.py` HAS shape filters that would have rejected those fragments. The loop bypassed v3 and made the decision directly on pixels, so it called them markers.
- The count-balancing attempt dropped 22 markers (a real improvement on the count signal: 70 % excess reduction). But the dropped positions were chosen by "highest local rep-only residual" — a property of the rendered output, not a property of the extractor's decision process. v3 would have had a principled reason to keep or drop each marker (shape, color tolerance, etc.); the loop dropped them based on a downstream pixel artefact.
- The IoU-based loop diverged precisely because it kept adding markers to colors that had shared series (24C / IF_24C both `#0000FF`). v3's logic separates marker series from line series via shape filters; the loop has no such separator because it never invoked v3's logic.

### What this looks like at the code level

Files written on `feedback-loop-extractor` (commit `c8b11d5` plus uncommitted) and what each does:

- `extractors/feedback-loop-extractor/predicates/{negative_space,glyph_discriminator,color_tolerance}.py` — new diagnostic predicates running ON THE OUTPUT, not feedback into v3
- `extractors/feedback-loop-extractor/render/pixel_replot.py` — pixel-precise renderer (this part is genuinely useful and reusable)
- `extractors/feedback-loop-extractor/compare/per_series_iou.py` — comparison metric (output-level)
- `extractors/feedback-loop-extractor/loop/driver.py` — iteration loop that manipulates `data.csv` rows
- `extractors/feedback-loop-extractor/single_pass/{diff_update,absdiff_update,subregion_update,local_crop_update,count_balance}.py` — six attempts at output-row-manipulation update heuristics
- `extractors/feedback-loop-extractor/research_demo/el-100/` — full run on el-100 with iteration artifacts
- `extractors/feedback-loop-extractor/single_pass/el-100_*` — per-iteration single-pass results

None of these feed back into v3's actual extractor parameters. None re-run v3 extraction with the diff signal informing the run.

### What did work as a finding (worth keeping)

- **Pixel-precise renderer** (`render/pixel_replot.py`): genuinely useful primitive. Removes matplotlib autolayout from the comparison signal. Reusable as-is.
- **Per-color count signal as convergence metric**: 70 % per-color over-ink reduction in one iteration. The 4-number summary per series (px count, CC count, area p90, area max) captures everything per-pixel diff was trying to surface.
- **HSV fallback for color detection**: the el-100 27C case where `#00FF00` returned 0 source pixels is resolvable by HSV hue matching. Should be in v3.
- **The user's "local crop" framing**: extract a small per-region image and look at what's actually there. Powerful as a diagnostic; powerful for future VLM adjudication of edge cases.
- **The user's "density" framing**: per-color pixel count is the right convergence signal. The 4-stat-per-color summary should be the primary loop signal in any future version.

## Conclusion

The plan was right; the execution was at the wrong layer. The feedback loop should drive v3's PARAMETERS (color tolerance, shape filter, cluster splitter, fit-curve subtraction sensitivity, etc.) given the diff/density signal, and re-run v3 extraction. Instead, it manipulated v3's output rows directly, which:

- Bypasses v3's principled detection logic (shape filters, cluster heuristics, color tolerance, etc.)
- Cannot reach better extraction states than what direct row edits permit
- Conflates the diagnostic signal (where is the loop wrong?) with the action (what should v3 do differently?)

The v3 baseline (F1 = 0.90 / recall = 0.87 on aedes) was never re-scored. There is no measured improvement OR regression against the actual project metric.

## Open follow-ups

These are now-open work items, not commitments. The user has not yet sanctioned a new direction.

1. **Re-establish v3 as the baseline.** Run v3 against aedes / synthetic-r4-1 / owid-r6-1 with the current post-c8a1d86 scorer. Lock those numbers as the bar to beat.
2. **Identify v3's tunable parameters.** Map every threshold / tolerance / shape filter in `.claude/skills/graph-data-extraction/scripts/{extract_markers,trace_curves,subtract_curves,write_calibration}.py`. These are the candidate fine-tune targets for the loop.
3. **Build the right feedback path.** Loop: v3 extract → pixel replot → per-color count signal → adjust v3 params (per chart, per series) → re-run v3 → measure both per-color count balance AND F1 against GT (offline scoring; the loop itself remains GT-free).
4. **Keep the pixel renderer and the count signal.** Both are genuinely useful primitives. Don't rebuild from scratch.
5. **Discard the row-manipulation update heuristics.** They operate at the wrong layer. The six iterations under `single_pass/` are evidence of the wrong direction; preserve them as artifacts of the diagnosis but don't extend.

## See also

- [Analysis Replot Loop Efficacy 2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20) — the analysis that motivated the feedback-loop-extractor branch
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the v3 extractor that was supposed to be improved
- [Report aedes-2014 eval-r4](Report-aedes-2014-eval-r4) — the F1 baseline this work was supposed to beat
- [Decision Test-Harness Principles 2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — Principle 1 is "accuracy and recall of extracted data" which this branch never measured against
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — the v3 methodology this branch was supposed to extend
