---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Corpus-aedes-aegypti-2014]]"
resolvedBy:
  - "[[Phase-4-Close-The-Loop-2026-06-18]]"
related:
  - "[[Scoring-Rubric]]"
tags: [audit, phase-4, refinement, validation, retrospective, action-items]
---

# Phase-4 Audit (2026-06-18): Did the re-plot get compared to the original for refinement?

A retrospective audit of the [Extractor graph-data-extraction](Extractor-graph-data-extraction) results on [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014), asking whether the [Phase 4 close-the-loop step](Methodology-Five-Phase-Workflow) actually drove refinement or quietly skipped to delivery. Run as a workflow with 8 parallel chart-audit agents plus a synthesizer.

Raw findings at `docs/audits/phase4-audit-2026-06-18.json` in the project repo.

## Question

In the five-phase chart digitization methodology, Phase 4 is supposed to compare the re-plot to the original *for refinement* — iterating Phase 4 → Phase 3 → Phase 4 until the reconstruction matches. Is that actually happening on the current shipped artifacts, or has Phase 4 degenerated into a one-shot visual check?

## Context

The methodology explicitly says (from `Methodology-Five-Phase-Workflow`):

> "This loop is iterative. Repeat Phase 3 fix → Phase 4 re-plot until the reconstruction matches."

During the original pass on this corpus, Phase 4 caught two real bugs:
- §3b mis-applied to el-88 (no fit curves) regressed 30°C diamond count from 22 → 5
- Bar-chart replot filter `round(temp) == t` silently dropped GC1 and GC3

Both were invisible in the data CSV. Both were fixed by looping back through Phase 3. The methodology worked as designed for those two specific bugs.

The question is whether *the rest of the corpus* got the same loop treatment.

## Analysis

### Smoking gun: extractor metadata self-reports gaps

Multiple `run3_meta.json` files acknowledge defects and ship anyway:

| chart | self-reported gap in `run3_meta.json` |
|---|---|
| el-60-b | "trend line NOT extracted" |
| el-62 | "Lower error caps NOT extracted (occluded by bar fill)" |
| el-75 | "(trend line) NOT extracted" |
| el-94 | "27°C squares on the solid 27°C fit curve" under-counted |
| el-100 | "Blue markers that sit on the dashed blue fit line classify as dash fragments" |

A truly iterative Phase 4 would refuse to terminate while its own metadata acknowledges a missing series or known undercount. The fact that these strings live in the metadata of *shipped* artifacts is direct evidence that Phase 4 was treated as a *reporting* step, not a *refinement* step, for these charts.

### Audit verdict per chart

| chart | matches well | top issue (severity) | self-reported in meta? |
|---|---|---|---|
| el-60-a | ✓ | tight legend exclusion (low) + ~0.4-day x-axis drift on right half | partly |
| el-60-b | ✗ | **trend line missing from replot** (high) | yes |
| el-62 | ✓ | lower error caps collapsed onto bar top (medium) | yes |
| el-75 | ✗ | **red trend line missing from replot** (high) | yes |
| el-80 | ✗ | **error bars entirely missing**, bar x on continuous pixels (high) | partly |
| el-88 | ✓ | one missed 30°C tail diamond at y≈0; ~1.5 % y-offset on 24°C (low) | no |
| el-94 | ✗ | **three fit curves missing**; 27°C squares severely under-counted (high) | yes |
| el-100 | ✗ | **three IF curves missing**; phantom green at (0.645, 0.25); 24°C low (high) | yes |

5 of 8 charts have severity-high mismatches that a side-by-side replot-vs-original diff would catch on the first comparison.

### Recurring defects across the corpus

1. **Trend/fit curves declared in ground truth or metadata but absent from replot** — el-60-b, el-75, el-94, el-100. Single fix closes all four.
2. **Error bars missing or one-sided when occlusion hides lower caps** — el-62, el-80.
3. **Bar x-positions left on continuous pixel calibration instead of snapped to categorical ticks** — el-62 (23.34, 26.33, 29.33), el-80 (similar).
4. **Abbreviated/auto-generated legends** that don't mirror the source figure — el-62, el-80, el-94, el-100.
5. **Under-counts when markers fuse with fit-line strokes** — el-94 27°C (recall 0.56), el-100 24°C.

## Conclusion

**Yes, the methodology IS iterative.** No, it is **not** currently being run as iterative on this corpus. Phase 4 has degenerated into a one-shot audit that records gaps in `run3_meta.json` instead of looping back to close them.

The fix is structural, not procedural: a future extraction run should refuse to mark a chart "done" while metadata or replot/source comparison surfaces a gap. The methodology itself doesn't need changing — the *delivery gate* does.

## Open follow-ups

Concrete actions, ranked by leverage:

1. **Phase-4 gating assertion** ✓ — implemented as `scoring/phase4_check.py`; gate state 4/8 → 7/8 PASS after the follow-up pass. See [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18).
2. **Trend/fit-line extraction pass** ✓ — added per-column dark-cluster and per-column color-mask curve tracing in `results-v2/`. Closed el-60-b (black trend), el-75 (red trend), el-94 (3 grayscale fit curves), el-100 (3 IF curves) visually.
3. **Lower-error-cap mirroring** ✓ — el-62 now ships symmetric whiskers with `mirrored_lower_cap` provenance flag in `results-v2/`.
4. **Bar-chart x-snap** ✓ — el-62 and el-80 categorical x in `results-v2/`.
5. **Sync `run_meta.json` counts with the final post-Phase-3 CSV** — partially addressed: `results-v2/` meta files declare `counts` matching the v2 `data.csv`. Original `results/` left untouched.

What remains open after the follow-up pass: el-94 27°C scatter undercount on the solid fit curve (validated failure-mode #1 of [Extractor-graph-data-extraction](Extractor-graph-data-extraction); requires §3b paired-edge curve subtraction with marker dilation). All other audit-flagged items are closed in `results-v2/`. Detailed follow-up at [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18).

**Update (2026-06-19):** the last open item — el-94 27 °C undercount, audit row 7 — is now **closed**. The [TDD el-94 pass](TDD-el-94-2026-06-19) implemented the fix on branch `image-matching-extraction` (commit `74ca3e2`). 27 °C series goes from 14 detected (Recall = 0.56) to **25 detected** (matches audit's expected truth count); matched-frame overlay confirms every source gray square from x = 14 to x = 38 is now ringed. Audit's recommended kernel orientation was wrong (suggested `1×5` horizontal opening; actual fix is `3×1` vertical opening followed by `2×2` dilation), but the underlying intuition — opening to remove the line, dilation to restore the square — was correct. Failure mode #1 of the extractor is no longer documented as open.

Full per-chart audit and 12 detailed refinements: `docs/audits/phase4-audit-2026-06-18.json`.

## See also

- [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18) — follow-up pass that acts on this audit's actions (gate + per-chart fixes in `results-v2/`)
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — the methodology this audit grades against
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor whose results were audited
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the corpus audited
- [Scoring Rubric](Scoring-Rubric) — the (current) scoring metric, which does NOT detect missing layers/curves; this audit shows why a layer-count gating check is needed alongside TP/FN/FP scoring
