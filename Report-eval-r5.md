---
type: source-summary
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Report-aedes-2014-eval-r4]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Scoring-Rubric]]"
  - "[[TDD-el-94-2026-06-19]]"
  - "[[Decision-Pixel-Frame-Verification-2026-06-18]]"
tags: [report, r5, aedes-2014, synthetic-r4-1, scoring, per-chart, conventions, contract-layer]
---

# Report: r5 Evaluation Report (eval_r5)

Successor to the [r4 report](Report-aedes-2014-eval-r4), covering the [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) plus the new [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) at the r5 release point. Lives at `docs/eval_r5.pdf` (committed alongside the markdown source `docs/eval_r5.md`). 27 pp.

**Per-chart treatment for both corpora**: each chart gets its own section with source-image / reconstruction side-by-side composite at the same scale, what it stresses, and per-chart F1 + verifier numbers. Per-chart composites in `docs/figs/{el-*,synth_*}_compare.png` via `docs/build_compare_figs.py` (aedes) and `docs/build_compare_figs_synthetic.py` (synthetic).

## Headline

\

| corpus | TP | FN | FP | combined F1 | verifier |
|---|---|---|---|---|---|
| synthetic-r4-1 (10 charts) | 527 | 5 | 0 | **0.995** | 301/341 (88.3 %) |
| aedes-aegypti-2014 (8 charts) | 443 | 77 | 23 | **0.899** | 439/476 (92.2 %) |
| **combined** | **970** | **82** | **23** | **0.949** | **740/827 (89.5 %)** |

\

The aedes 0.912 (r4) → 0.899 (r5) is **not** a regression in extraction quality. It reflects the new `map_series` (exact-match-first, longer-substring fallback) no longer crediting substring collisions as series matches. The vision pipeline is unchanged; the scorer is stricter. The per-element verifier on aedes is unchanged at 439/476 = 92.2 %.

The synthetic 0.995 splits as 9 charts at F1 = 1.000 and chart 04 at F1 = 0.979 (5 of 120 GT samples missed at the very-low-x end of the power-law trace).

## What's new since r4

| change | impact |
|---|---|
| [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) (10 matplotlib-generated charts) | Exact GT via `ax.transData.transform()`. Each chart engineered to stress one extractor recipe section / verifier predicate. Complements aedes-aegypti-2014 by separating algorithm correctness from convention drift |
| `trace_with_continuity()` in `.claude/skills/graph-data-extraction/scripts/trace_curves.py` | Unique-pair assignment + clean-slope window + per-curve seed-col guard. Validated on synthetic chart 10 (mean &#124;Δy&#124; 1.54 → 0.014, ~110× over per-column-median) and on real corpus el-94 ([TDD-el-94-2026-06-19](TDD-el-94-2026-06-19)) |
| Scorer three-bucket routing (`scoring/score_data.py`) | Rows split by `layer_type` into points / curves / errbars buckets. `score_errbars_layer` accepts both legacy `y_lo` / `y_hi` columns (aedes) AND ErrorBarLayer rows (synthetic), pooling cap-direction series |
| Verifier schema patches (`scoring/verify_artifacts.py`) | Categorical-x calibration (chart 5), dual y-axes (chart 7), legend dict-vs-list (chart 9). Every chart in both corpora now verifiable end-to-end |
| Per-chart tolerances for all 10 synthetic chart IDs | Chart 4 y_tol = 15 (relative-error budget for y-on-log-scale spanning 5 decades); chart 8 y_tol = 1e5 (y-in-millions on sci-notation axis); charts 3 + 5 x_tol = 1.5 (categorical-x 0 vs 1-indexed convention slack) |
| `map_series` rewrite | Pass 1 exact match wins with `used_gt` tracking; pass 2 substring match prefers longer GT key. Fixes the `tunedjit` → `tuned` collision on chart 3 |
| Skill v3 → v4 conventions backport (post-r5, commit `2c0fbff`) | Five `data.csv` schema conventions added to SKILL.md Phase 5 with parallel recipe call-outs. Each convention ties to the synthetic chart that surfaced it. Future extractions on a new corpus inherit the matching contract by construction |

## Synthetic-r4-1 per-chart F1

\

| chart | scatter | curves | errbars | combined | verifier |
|---|---|---|---|---|---|
| 01 linear scatter | 1.000 | – | – | **1.000** | 52/54 |
| 02 simple bar | 1.000 | – | – | **1.000** | 20/22 |
| 03 grouped bar + errbars | 1.000 | – | 1.000 | **1.000** | 54/55 |
| 04 log-y line | – | 0.989 | – | **0.979** | 27/27 |
| 05 stacked bar | 1.000 | – | – | **1.000** | 10/34 |
| 06 scatter asym errbars | 1.000 | – | 1.000 | **1.000** | 43/59 |
| 07 dual y-axes | – | 1.000 | – | **1.000** | 21/21 |
| 08 percent + sci-notation | – | 1.000 | – | **1.000** | 17/17 |
| 09 open markers + fit | 1.000 | 1.000 | – | **1.000** | 33/35 |
| 10 crossing curves | – | 1.000 | – | **1.000** | 24/27 |

## Methodology framing — the two-corpus pattern

Synthetic catches algorithm correctness; real catches parameter assumptions; together they catch contract drift. r5's pipeline-machinery cleanup was almost entirely driven by the synthetic corpus, because the gaps it surfaces (cat-x calibration, dual-y, asym caps, log-y) are gaps aedes simply doesn't exercise. The skill backport (5 conventions to SKILL.md Phase 5) propagates those lessons forward so the next corpus inherits the matching contract by construction.

## Open work named in the report

- **Log-aware scorer tolerance** (chart 04 still uses an inflated absolute y_tol = 15 as a stand-in for a relative-error tolerance)
- **bar_top predicate that handles stacked-segment cumulative tops natively** (chart 5 verifier bars 1/24)
- **Chart-type-aware tick spacing** (verifier tick predicate misses ~half the synthetic ticks where the step isn't an integer / power of 10)
- **A second real-world corpus** — ideally with chart types aedes doesn't have (dual-y, log scales, stacked bars). Synthetic has rehearsed every recipe section for those; pointing them at real charts is the test

## Provenance

- **Source** — `docs/eval_r5.pdf` and `docs/eval_r5.md` on project repo branch `main`, commit `a2e6901` (post-r5 tag). Side-by-side composites in `docs/figs/synth_*_compare.png` via `docs/build_compare_figs_synthetic.py`.
- **Render** — pandoc + xelatex, mainfont "Arial Unicode MS" (matches r3 / r4 to preserve glyph coverage)
- **Render command** — `cd docs && pandoc eval_r5.md -o eval_r5.pdf --pdf-engine=xelatex`

## See also

- [Report aedes-2014 eval-r4](Report-aedes-2014-eval-r4) — predecessor; r4 corpus state with the matched-frame TDD passes and per-element verifier
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the real corpus, hand-transcribed GT
- [Corpus synthetic-r4-1](Corpus-synthetic-r4-1) — the new synthetic corpus, exact GT via matplotlib transforms
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor; iteration history extended with the v3 → v4 conventions backport
- [TDD el-94 2026-06-19](TDD-el-94-2026-06-19) — where `trace_with_continuity()` was validated end-to-end on a real chart
- [Decision Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — the matched-frame methodology r5 operationalises across both corpora
