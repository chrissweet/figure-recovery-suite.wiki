---
type: analysis
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Analysis-Replot-Loop-Efficacy-2026-06-20]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Corpus-owid-r6-1]]"
related:
  - "[[Methodology-Five-Phase-Workflow]]"
---

# Analysis: does a post-extraction recall step earn its place? (v4 / V5, 2026-06-24)

Controlled test of whether a recall step *after* extraction improves accuracy. Two new versions were run on the current model (opus-4-8), scored against ground truth by `scoring/score_data.py` over the 26 charts that carry `chart_metadata.json` (2 owid charts excluded). Calibration was **reused from v3** (the MLLM Phase-2 fit); the only thing varied is the extraction/recall step.

- **v4** = forward pass only (Phases 1-3, **no Phase 4** re-plot/compare). Fresh extraction via one agent per chart.
- **V5** = v4 + the [cv_oracle](Extractor-graph-data-extraction) recall recovery (`cv_oracle/recover.py`): GT-free, points-only merge of detections the forward pass missed. This is the intended replacement for re-plot->compare.

## Results (combined F1, vs ground truth)

| Corpus | v3 (full pipeline, June) | v4 (fwd-only, today) | V5 (v4 + cv_oracle) |
|---|---|---|---|
| aedes-aegypti-2014 | 0.864 (P .933 R .804) | 0.858 (P .923 R .800) | **0.727** (P .662 R .805) |
| synthetic-r4-1 | 0.904 (P 1.00 R .825) | 0.819 (P .974 R .707) | 0.811 (P .952 R .707) |
| owid-r6-1 | 0.487 (P 1.00 R .322) | **0.775** (P 1.00 R .633) | 0.775 (no change) |

Raw scores and run metadata: `extractors/graph-data-extraction/results-v4/` and `results-v5/` (`EXPERIMENT-v4-v5-2026-06-24.md`, `RUN_META.json`).

## Findings

1. **The cv_oracle recall-merge does not earn its place when the forward pass is already decent.** The clean comparison is v4->V5 (same model, same base). aedes F1 0.858->0.727: cv_oracle added **+2 TP for +140 FP**, collapsing precision 0.92->0.66 (the achromatic/grayscale point detector firing on noise). synthetic +0 TP / +9 FP. owid unchanged. The v4->V5 delta is **negative**, against re-plot->compare's v2->v3 delta of **+0.016** on aedes. This corroborates [Analysis-Replot-Loop-Efficacy-2026-06-20](Analysis-Replot-Loop-Efficacy-2026-06-20): post-hoc recall steps struggle to beat the forward pass, and merging detections imports false positives.

2. **cv_oracle helps only when a whole layer was dropped.** On a *v3-owid* base (forward pass had emitted 0 scatter) the same recovery lifted combined recall 0.236->0.322. On v4 (points already present) it only adds FP. This motivates a confidence-gated V5 that recovers a **missing layer/series**, not extra points — the case the [GT-free gate](Extractor-graph-data-extraction) (`cv_oracle/gate.py`, pixel-confirmed) already isolates.

3. **Forward-pass-only (today) ~= June's full pipeline, and doubles owid recall — but this is confounded.** v4 matches v3 on aedes and beats it badly on owid (R 0.633 vs 0.322). v4 = today's model, v3 = June's, so this mixes Phase-4-removal with model-version. Read it as "today's forward pass alone ~= last June's full pipeline," **not** "Phase 4 is worthless." A clean Phase-4 ablation would need v3-with-Phase-4 re-run on today's model.

## Caveats

- The aedes V5 false-positive blowup is specifically the grayscale point detector, a weakness of the current recovery heuristic, not proof that no recall step can help.
- 05-stacked-bar and 07-dual-y-axes hit calibration-schema edge cases in `recover.py` and fell back to v4=V5.
- Reported over 26 of 28 charts; the 2 excluded owid charts lack `chart_metadata.json`.
