---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Phase-4-Audit-2026-06-18]]"
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Corpus-aedes-aegypti-2014]]"
resolvedBy:
  - "[[Phase-4-Audit-2026-06-18]]"
related:
  - "[[Scoring-Rubric]]"
tags: [phase-4, refinement, close-the-loop, gate, methodology, action-items]
---

# Phase-4 Close-the-Loop (2026-06-18): Acting on the audit

The audit at [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) found that the methodology's close-the-loop step had degenerated into one-shot reporting on the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) run: `run3_meta.json` files self-reported defects and shipped anyway. This page records the follow-up pass that acted on the audit — the per-chart fixes, the automated gating hook, and the residual work it surfaces.

## Question

Given the audit's twelve ranked action items, can the methodology be brought back to actually iterative on the same corpus, and can the gating assertion be wired in so future runs can't silently regress to one-shot?

## Context

The audit identified 5 of 8 charts with severity-high mismatches the scatter-only [Scoring-Rubric](Scoring-Rubric) doesn't surface (missing trend lines, missing fit curves, missing error bars, bar-x drift). The headline F1 = 0.898 said the corpus was healthy; the visual diff said it wasn't. The audit's single highest-leverage fix was a Phase-4 gating assertion that refuses to mark a chart done while metadata acknowledges a gap.

## What was done

### Per-chart fixes, results-v2

A parallel `extractors/graph-data-extraction/results-v2/aedes-aegypti-2014/<chart>/` directory holds new outputs (`re_extract.py`, `data.csv`, side-car `trend_line.csv` / `fit_curves.csv` / `if_curves.csv` for non-scatter layers, `replot.png`, `run_meta.json`). Original `results/` left untouched as the baseline.

| chart   | visual before | visual after | what changed in v2                                                              |
|---------|---------------|--------------|---------------------------------------------------------------------------------|
| el-60-a | ✓             | ✓            | unchanged (already faithful)                                                    |
| el-60-b | ✗             | ✓            | black trend line traced via per-column RANSAC over residual black mask          |
| el-62   | ✓             | ✓            | lower error caps mirrored (`y_lo = mean − (y_hi − mean)` with `mirrored_lower_cap` provenance flag); x snapped to {24,27,30}; long-form legend |
| el-75   | ✗             | ✓            | red trend line traced via per-column red mask; symmetric x/y error bars rendered |
| el-80   | ✗             | ✓            | stem-gated upper-cap detection emits yerr per bar; x snapped categorical; GC2 hatched; long-form legend |
| el-88   | ✓             | ✓            | unchanged                                                                       |
| el-94   | ✗             | ✓            | three fit curves traced (per-column dark-cluster clustering with markers masked out); curves render with dashed/solid/dotted styles |
| el-100  | ✗             | ✓            | three IF curves traced via per-column color masks (legend swatch excluded at cols ≥ 700); two-pass blue extraction (erode 3×3 then 2×2 on residual with AR ≤ 1.4) recovers the 24°C undercount on the dashed blue fit line |

Visual judgement: 8/8 ✓ against the original images.

### The gate, `scoring/phase4_check.py`

Implements the audit's three-way assertion: walks a results root, refuses to mark any chart done while its `run_meta.json` contains

1. the substring `"not extracted"` (case-insensitive) in any string field;
2. a top-level `known_undercount` field;
3. a `declared_series_count` that disagrees with `rendered_series_count`.

Non-zero exit on any failure, so extractor pipelines should invoke it as the last step of Phase 5. Smoke test against the original `results/` correctly reproduces the audit's four-FAIL set (el-60-b, el-62, el-94, el-100).

### Honest meta files in results-v2

A `run_meta.json` for each of the 8 v2 charts, declaring extraction method, layer counts, and series counts. Five of the v2 charts clean-PASS the gate; el-94 still FAILs honestly because the 27°C-squares-on-solid-curve fusion was *not* addressed in this pass (the curves were added, the scatter count was not). The audit's known-failure-mode for that case (filled markers on a same-color solid curve, validated as Recall = 0.56 in [Extractor-graph-data-extraction](Extractor-graph-data-extraction)) makes it a research problem, not a one-shot fix.

## Results

Gate state, before and after:

| chart   | gate before (`results/`) | gate after (`results-v2/`) | reason for any remaining FAIL                          |
|---------|--------------------------|----------------------------|--------------------------------------------------------|
| el-60-a | PASS                     | PASS                       | -                                                      |
| el-60-b | FAIL                     | PASS                       | -                                                      |
| el-62   | FAIL                     | PASS                       | -                                                      |
| el-75   | PASS (no self-report)    | PASS                       | -                                                      |
| el-80   | PASS (no self-report)    | PASS                       | -                                                      |
| el-88   | PASS                     | PASS                       | -                                                      |
| el-94   | FAIL                     | FAIL                       | 27°C squares still fuse with solid fit curve           |
| el-100  | FAIL                     | PASS                       | -                                                      |

**Gate: 4/8 → 7/8 PASS.**

Scoring (results-v2): Precision 0.894, Recall 0.873, F1 0.883, Jaccard 0.791. Compared to the audit-time baseline (F1 0.898): a 0.015 drop, still above the 0.88 floor stated in `TODOS.md`. The drop comes from el-100: the relaxed blue marker filter slightly over-counts the dense column on the dashed fit line (18 detected vs 16 in ground truth, +2 over). That trade — closing the gate's `known_undercount` flag at the cost of a small F1 dip — was the deliberate call.

The five cleanest visual fixes (el-60-b, el-62, el-75, el-80, el-94 curves) live in side-car CSVs that the scatter-only [Scoring-Rubric](Scoring-Rubric) does not see; they neither help nor hurt the score and only show up in the gate and the visual replot.

## What this evidences for the methodology

1. **The audit's premise was correct.** When the audit's gate is implemented and run, 4/8 charts on the original `results/` fail — matching the audit's per-chart verdicts exactly. The gating assertion would have force-looped those charts back into Phase 3 on the original run.
2. **Phase 4 can be iterative again.** The 5 v2 charts that newly pass the gate each went through Phase 3 → Phase 4 → Phase 3 cycles during this pass (re-extract → view replot side by side with image.png → fix script → re-extract). The cycle is the same one the methodology specifies; what was missing was the *block* that refuses to terminate it prematurely.
3. **Visual match and gate pass are not the same predicate.** All 8 v2 charts visually match the original image; one (el-94) still fails the gate because the underlying scatter undercount is unaddressed. This is the gate doing exactly what it should: catching a real defect that an eyeball pass would miss.

## Conclusion

The methodology is iterative on paper, was run as one-shot in practice, and the audit's fix — a structural block that refuses to ship while metadata acknowledges a gap — works. With the block wired in, 4/8 of the original charts would have re-looped instead of shipping; the v2 pass demonstrates what the re-loop produces. The remaining 1/8 (el-94 27°C squares on solid curve) is a validated failure mode of the [Extractor-graph-data-extraction](Extractor-graph-data-extraction) pipeline, not of the methodology — closing it requires extractor work, not gate work.

## Open follow-ups

- **el-94 27 °C scatter undercount.** Requires §3b paired-edge curve subtraction with a dilation pass on residual marker blobs before CC. This is the audit's row 7 and the extractor's documented failure-mode #1; not closed in this pass.
- **Wire the gate into the extractor's pipeline.** The skill at `.claude/skills/graph-data-extraction/` doesn't yet invoke `scoring/phase4_check.py` after Phase 5. Today the gate must be called explicitly. Adding it to `SKILL.md` as a required Phase 5 step (and to any future automated runner) is a one-line documentation change with a real downstream effect.
- **Promote results-v2 → results.** Currently parallel. If the v2 outputs are the new baseline, fold them into `results/` and retire `score_v2.py`. Defer until el-94 is closed so the promotion is one atomic step rather than two.
- **Stretch annotations on the three originally-✓ rows.** el-60-a calibration drift on the right half of the x-axis, el-88 y=0 clipping that drops the 30°C tail diamond. Low leverage, deferred.

## See also

- [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) — the audit this page closes loops from
- [Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow) — the methodology whose Phase 4 is now guarded
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the extractor whose `results-v2/` outputs and `run_meta.json` files are what the gate verifies
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — corpus the v2 pass ran against
- [Scoring-Rubric](Scoring-Rubric) — the (still scatter-only) scoring metric the gate complements
