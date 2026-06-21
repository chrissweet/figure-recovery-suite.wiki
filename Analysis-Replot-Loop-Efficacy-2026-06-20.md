---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Decision-Pixel-Frame-Verification-2026-06-18]]"
  - "[[Decision-Test-Harness-Principles-2026-06-20]]"
  - "[[Report-owid-r6-1-eval-r1]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Corpus-owid-r6-1]]"
related:
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [analysis, replot, verifier, efficacy, methodology-critique, predicates]
---

# Analysis: Replot-Loop Efficacy (2026-06-20)

## Question

Is the replot loop, as currently implemented in `scoring/verify_artifacts.py`, helping with the project's primary objective of finding extraction errors and missed data? Per [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) Principle 1, the objective is accuracy AND recall of extracted graph data. The replot loop's stated purpose ([Decision-Pixel-Frame-Verification-2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18)) is to be the diagnostic that drives that objective.

## Context

After three corpora (aedes-aegypti-2014, synthetic-r4-1, owid-r6-1) and three evaluation rounds, the verifier reports a corpus-wide 88-92% per-element PASS rate. The natural reading is "vision pipeline at ~90% accuracy." This analysis asks whether that reading is supported by the data.

The user's specific prompt: "is the replot loop helping with our main objective of extraction accurate data and finding data we may have missed?" Then: "the replot loop's primary purpose is to find errors in the extraction and things that were missed NOT to build an exact replica of the input image."

## Analysis

### Method

5 charts examined, all with known, scored extraction errors at the marker/line level. Looked at `verification.json` per chart, cross-referenced against `scoring_data.json` to count what the verifier caught vs. what scoring later flagged.

### Per-chart breakdown

| chart | known extraction errors | marker/line predicate result | structural predicate fails |
|---|---|---|---|
| el-100 (aedes) | 18 FP markers (dashed-fit fragments mis-classified as markers) | 57/57 marker_centroid PASS | 1 frame_box, 2 axis_line, 1 legend_box, 2 tick_center |
| el-88 (aedes) | 1 FP marker (phantom legend row) | 74/74 marker_centroid PASS | 1 frame_box, 1 axis_line, 1 legend_box |
| el-94 (aedes) | 4 FP markers (post audit-row-7 fix) | 74/74 marker_centroid PASS | 0 |
| 04-log-y-line (synthetic) | 5 FN at very-low-x trace endpoint | 12/12 line_sample PASS | 0 |
| life-expectancy-vs-gdp (owid) | ~44 of 164 markers undetected (~27 % recall miss) | 120/120 marker_centroid PASS | 1 frame_box, 2 axis_line, 1 legend_box, 7 tick_center |

### Headline numbers

- **Verifier caught 0 of 71+ marker/line-level extraction errors** across the 5 charts (corpus: 18 + 1 + 4 + 5 + 44 = 72 known failures at the marker/line level; verifier marker/line PASS rate: 399/399 = 100 %).
- **Verifier caught ~20 structural geometry errors** (frame, axis, tick, legend) — real and useful for calibration drift, but downstream of the failure modes that drive F1 down.
- **Corpus-wide 88-92 % verifier PASS rate** is a high-precision claim about what was extracted, not a recall measure of what was missed.

### Why marker/line predicates miss their stated purpose

The current predicates ask: *"Is there a glyph at the claimed pixel position?"* They never ask: *"Is what I claimed actually a marker, vs a dashed-line fragment or legend swatch?"* They also never ask: *"Are there glyphs at positions I didn't claim?"*

Concretely:

- **el-100**: each of the 18 FP markers IS a real dark glyph (a fragment of a dashed fit line). Predicate accepts every one.
- **el-88**: the 1 FP marker IS a real glyph (a legend swatch). Predicate passes. The legend-hit gate (separate code, `scoring/data_csv_legend_check.py`) is what caught this in practice — not the verifier predicate.
- **el-94 post-fix**: 4 FP markers similarly pass the predicate.
- **synthetic 04**: the 5 missing GT samples are at x-positions the extractor never claimed. Predicate iterates over claims, not over source positions; the gap is invisible.
- **OWID life-exp-vs-gdp**: 44 markers in the source have no `marker_centroid` claim. Predicate never visits those source positions.

### Charts where the loop DID help

Tally is honest: only the **structural** wins came from the verifier predicates. The marker-level wins came from human eyes on the overlay or from separate gates.

- **el-94 audit row 7** (14 → 25 markers): caught by **human eye comparison** of overlay vs source image. The verifier passed the 14 it had.
- **el-88 phantom legend rows**: caught by the **legend-hit gate**, not by `marker_centroid` predicate.
- **el-60-a column-name vs axis-title**: caught by **human eye comparison** of overlay; the `tick_center` predicate passed because the text bbox center was where the calibration said it should be.
- **OWID per-chart honest caveats** (Oceania-at-0, broken-axis-brief-was-wrong, marker-cluster collapse): caught by **subagents looking at their own replots**, not by predicates.

### Efficacy verdict by failure mode

| failure mode | current loop catches? | mechanism |
|---|---|---|
| Calibration drift (axis / tick mis-placement) | **Yes** | structural predicates work as designed |
| Over-counting markers (FP from real-looking glyphs) | **No** | predicate accepts any glyph at the claimed position |
| Under-counting markers (missing detections) | **No** | predicate iterates claims, not source positions |
| Truncated traces (line stops short) | **No** | same — no negative-space search |
| Missing entire series | **No** | no series-count gate |
| Wrong absolute values (unit / multiplier errors) | **No** | predicate checks pixel geometry, not semantics |

## Conclusion

**Against its stated primary purpose** — finding extraction errors and finding what was missed — **the current replot loop is structurally limited**. Its 88-92 % corpus-wide PASS rate measures the precision of what was extracted, not the recall of what was missed; on the 5 charts with known marker/line errors, it caught 0 of 72.

The loop currently functions as:
- A **calibration sanity check** (genuinely useful, drives the structural predicates' value)
- A **human-eye diagnostic surface** (the overlay is what humans look at; the predicates themselves are not the catch)

It does NOT function as a **programmatic detector** of the marker/line extraction errors that dominate F1 on real-world corpora.

## Open follow-ups

Two new predicates would close most of the gap. Neither requires GT (so both honour [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) Principle 3).

1. **Negative-space coverage check**. For each series in `chart_metadata.json`, build a color mask from the legend swatch over `image.png`, run connected-component detection over the plot frame, compare the count of source-image components against the count of `marker_centroid` claims for that series. Flag the delta either way. **This would have caught all 72+ marker-level errors** on the 5 charts examined.

2. **Glyph-vs-line discriminator** for `marker_centroid`. The current predicate accepts any dark/colored pixel. Extending it to check "is this an isolated blob (aspect ratio ~1, surrounded by background)" vs "part of a continuous stroke (extends along an axis)" would distinguish real markers from line fragments. **This would have caught the 18 FP on el-100 and the 4 on el-94.**

Both predicates are candidates for first-class implementation in a new feedback-loop extractor branch (see [Extractor-graph-data-extraction](Extractor-graph-data-extraction) iteration history). Bringing the diagnostic into the extraction loop itself (not just into post-hoc scoring) is the design pivot.

## See also

- [Decision Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — the decision this analysis evaluates against
- [Decision Test-Harness Principles 2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — Principle 1's objective (accuracy + recall) is the bar this analysis applies
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — Phase 4 is the replot loop being assessed
- [Report owid-r6-1 eval-r1](Report-owid-r6-1-eval-r1) — the corpus run that prompted this analysis
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the current extractor whose verifier behaviour this measures
- [Analysis Feedback-Loop Off-Course 2026-06-21](Analysis-Feedback-Loop-Off-Course-2026-06-21) — the follow-up diagnosis explaining why the feedback-loop-extractor branch this analysis motivated went off the rails. Operated on output rows instead of v3 parameters
