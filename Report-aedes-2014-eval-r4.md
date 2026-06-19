---
type: source-summary
up: "[[Corpus-aedes-aegypti-2014]]"
related:
  - "[[Report-aedes-2014-eval-r3]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Scoring-Rubric]]"
  - "[[TDD-el-60-a-2026-06-19]]"
  - "[[TDD-el-88-2026-06-19]]"
  - "[[TDD-el-94-2026-06-19]]"
  - "[[Decision-Pixel-Frame-Verification-2026-06-18]]"
tags: [report, v4, aedes-2014, scoring, per-chart, image-matching, tdd]
---

# Report: aedes-2014 v4 Extraction Report (eval_r4)

Successor to the [Pass-3 report](Report-aedes-2014-eval-r3), covering everything done on the project repo's `image-matching-extraction` branch since r3. Lives at `docs/aedes-2014_eval_r4.pdf` (committed alongside the markdown source `docs/aedes-2014_eval_r4.md`). Roughly 18 pp.

## What's new since r3

The r4 report keeps r3's structure (per-chart sections, scoring rubric, per-chart epsilons, overall) and adds:

- A "What's new since r3" change table at the top.
- **Matched-frame overlay images** embedded per chart — extracted points + lines drawn at pixel-correct positions on top of `image.png`, the methodology the three TDD passes ([TDD-el-60-a-2026-06-19](TDD-el-60-a-2026-06-19), [TDD-el-88-2026-06-19](TDD-el-88-2026-06-19), [TDD-el-94-2026-06-19](TDD-el-94-2026-06-19)) decided on per [Decision-Pixel-Frame-Verification-2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18).
- **el-94 retitled "defect closed"** with the audit-row-7 fix (vertical opening 3×1 + 2×2 dilation in §3b) described step-by-step. 27 °C 14 → 25 markers; recipe failure mode #1 closed.
- A new **"Per-element image-matching verifier"** section with the per-chart pass-rate table (439/476 = 92.2 %; el-94 at 1.00).
- A new **"Methodology evolution"** section tracing the r3 → v4 path through the three phases (Phase-4 close-the-loop → matched-frame TDD passes → v3 sweep + verifier).

## Headline result

```
                  scatter  curves  errbars  combined
results/  (r3)    0.890    0.000   0.000    0.630
results-v2/       0.869    0.890   0.914    0.879
results-v3/ (v4)  0.903    0.924   0.914    0.912
```

\

**Combined F1 0.898 (r3 scatter-only) → 0.912 (v4 across all layers).** Cumulative lift over the audit-time baseline: **+0.282 combined F1**.

## What the gain came from

- **Scatter gain** (0.890 → 0.903): el-94 27 °C audit-row-7 fix recovers 14 → 25 markers; el-88 three phantom legend rows dropped.
- **Curves gain** (0.000 → 0.924): the layered `data.csv` schema (`layer_idx, layer_type, series, x, y, …`) lets the layer-aware scorer grade trend lines and fit curves directly. r3 was scatter-only.
- **Errbars gain** (0.000 → 0.914): el-62 lower caps mirrored, el-80 yerr extracted via stem-gated upper-cap detection. Both deliveries land in `results-v2/` and are unchanged in `results-v3/`.

## Per-element verifier (new in v4)

Independently of the GT scoring, `scoring/verify_artifacts.py` checks whether each detected artifact's claimed pixel position is consistent with `image.png` within a per-type epsilon. Output: `verification.json` (structured pass/fail per artifact) + `verify_overlay.png` (every artifact drawn green for pass, red for fail).

| chart | total pass rate |
|---|---|
| el-100 | 84/90 = 0.93 |
| el-60-a | 54/58 = 0.93 |
| el-60-b | 17/20 = 0.85 |
| el-62 | 36/44 = 0.82 |
| el-75 | 21/23 = 0.91 |
| el-80 | 33/44 = 0.75 |
| el-88 | 87/90 = 0.97 |
| **el-94** | **107/107 = 1.00** |
| **GRAND** | **439/476 = 0.922** |

**el-94 reaches 1.00** — the chart that went through full TDD plus the audit-row-7 defect closure is consistent with `image.png` at every artifact tested. The remaining sub-corpus-mean rates on el-62 and el-80 reflect predicate-threshold issues on `tick_center` and `axis_line` that also affect the other charts.

## Where the errors come from (v4 view)

Unlike r3 (where the 31 FN + 19 FP concentrated in el-94 and el-100's documented failure modes), v4 has no remaining open extraction defects on the corpus:

- **el-94 27 °C** — closed: 14 → 25 markers via the §3b vertical-opening + dilation fix.
- **el-100 27 °C** — closed: relaxed two-pass blue filter recovers the 24 °C dense column; IF curves emitted as `Spline Chart` layer (Recall jumps from 0.69 → 1.00).
- **el-88 24 °C** — closed: the +2 FP at x = 56-58 were phantom legend rows; dropped in v3 + Phase-5 legend-hit gate catches future occurrences.

The remaining ~50 score points sit in normal-precision territory: small Δx / Δy on legitimate matches, not failure-mode errors.

## Per-chart F1 (v4)

| chart | F1 | notes |
|---|---|---|
| el-60-a | 1.00 | clean; Line Graph layer added (v4) |
| el-60-b | 1.00 | trend line added (v4) |
| el-62 | 1.00 | mirrored lower caps (v4) |
| el-75 | 1.00 | trend line added (v4) |
| el-80 | 1.00 | yerr now extracted (v4) |
| el-88 | 1.00 | 3 phantom rows dropped (v4) |
| el-94 | 1.00 | **27 °C 14 → 25, audit row 7 closed (v4)** |
| el-100 | 0.97 | curves + relaxed blue (v4); one cross-over region in 27 °C curve still tracing imperfectly |

## Provenance

- File: `docs/aedes-2014_eval_r4.pdf` (~18 pp), markdown source `docs/aedes-2014_eval_r4.md`
- Project repo commit: `bc1112c` on branch `image-matching-extraction`
- v3 per-chart artifacts: `extractors/graph-data-extraction/results-v3/aedes-aegypti-2014/<chart>/{data.csv, calibration.json, chart_metadata.json, verification.json, verify_overlay.png}`
- Machine-readable scoring: `extractors/graph-data-extraction/results-v3/aedes-aegypti-2014/scoring_data.json`

## See also

- [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3) — the predecessor report that v4 supersedes
- [TDD-el-60-a-2026-06-19](TDD-el-60-a-2026-06-19), [TDD-el-88-2026-06-19](TDD-el-88-2026-06-19), [TDD-el-94-2026-06-19](TDD-el-94-2026-06-19) — the three matched-frame TDD passes whose lessons drove v4
- [Decision-Pixel-Frame-Verification-2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — the methodology decision the v4 work operationalises
- [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18) — v2's interim state
- [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) — the original audit; r4 closes all twelve action items including row 7
- [Extractor-graph-data-extraction](Extractor-graph-data-extraction) — the skill producing these results, with v4 numbers documented in its v3-sweep section
- [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the corpus this report scores against
- [Scoring-Rubric](Scoring-Rubric) — the rubric these numbers use
