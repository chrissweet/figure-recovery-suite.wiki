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

## Update: smarter gated V5 (same day)

A second V5 variant (`recover_chart(..., gated=True)`) recovers ONLY the layer buckets the GT-free gate flags as declared-but-dropped, leaving already-populated layers untouched. (Also fixed a lossy rewrite that had been dropping v4's `y_lo`/`y_hi` error-bar columns.)

| Corpus | v4 F1 (FP) | V5 dumb (FP) | V5g gated (FP) |
|---|---|---|---|
| aedes | 0.858 (27) | 0.749 (167) | 0.858 (27) |
| synthetic | 0.819 (10) | 0.811 (19) | 0.819 (10) |
| owid | 0.775 (0) | 0.775 (0) | 0.775 (0) |

**V5g lands exactly at v4 on every corpus.** Gating removes the false-positive harm but yields no gain: the gate-flagged "missing point layers" turn out to be **typing disagreements** (metadata declares `marker_shape`; GT types the series as `Line Graph`; the forward pass emitted lines correctly), so recovered points fall into empty GT scatter layers and neither score nor penalize. This is a refinement of the gate finding: a gate FAIL is not always a real recall gap — some are metadata-vs-GT type mismatches.

**Final verdict: a post-extraction recall step does not beat the forward pass on this corpus.** Dumb recovery hurts (imports FP); gated recovery is neutral (=v4). Same verdict [re-plot->compare](Analysis-Replot-Loop-Efficacy-2026-06-20) earned. The leverage is in the forward pass itself; cv_oracle's value is as a GT-free *reporting* gate (`cv_oracle/gate.py`), not an auto-merge.

## Update: v6 = calibrate-first canvas + peel-loop (the subtractive close-the-loop)

A third recall mechanism, built to test the user's "subtract what you found, look at what's left" idea. `cv_oracle/prepare_canvas.py` whites out everything outside the plot frame + the legend box (deterministic, from calibration `detection_internals`); `cv_oracle/peel.py` erases the forward pass's markers from that canvas and detects the residual -- residual ink = misses. GT-free, no matplotlib render.

    re-plot  :  source ≈ render(extraction)   → needs faithful render ✗ (matplotlib)
    peel     :  source − extraction ≈ empty   → needs faithful ERASE  ✓ (deterministic)

| Corpus | v4 (FP) | v6 peel (FP) | recall v4 → v6 |
|---|---|---|---|
| aedes | 0.858 (27) | 0.848 (56) | **0.800 → 0.837 (+15 true points)** |
| synthetic | 0.819 (10) | 0.799 (33) | 0.707 → 0.707 |
| owid | 0.775 (0) | 0.775 (0) | 0.633 → 0.633 |

**Peel is the first recall step to recover REAL points** (the el-94 fused 27 °C squares — invisible to the layer-presence gate because the points layer is present-but-*undercounted*). The completeness property holds: synthetic-01 (v4 already complete) yields **zero residual**, and `prepare_canvas` removes the legend false-positives V5 imported.

**But residual-detector false positives still outweigh the gain on net F1** (aedes 0.858→0.848; synthetic misses are CURVES, which peel-points can't help, so its residual detections there are pure noise).

**Verdict:** the subtract-and-recheck *concept* works — the only mechanism that moved real recall, and it validates "zero residual = complete recall" without a render. The bottleneck is now the residual detector's *precision* (grayscale noise, open-marker rings), not the peel idea. Next levers: shape/solidity-gated residual detection, and curve-peel for the synthetic curve misses — either could flip net F1 positive.

## Update: v7 / v8 / v9 -- the synthesis

The investigation continued past the recovery-merge question into "what actually
helps the forward pass." Full ledger with numbers: `extractors/graph-data-extraction/VERSIONS.md`.

- **v7 calibrate-first** (fresh calibration -> verify -> extract on a normalized canvas): pilot lands ≈ or below v4. Fresh-calibration variance + canvas clipping axis-adjacent points cost more than the FP removal saves. Insight: masking and calibrating are the *same detection*, so calibration is a cheap deterministic scan + reading tick numbers, not a precious reused artifact.
- **v8 template-matching markers** (WPD's primary tool, auto-seeded): isolated win el-94 27C fused squares **25/25** (blob 9, MLLM 15), but the corpus arm only TIES v4 on color-separable markers and FAILS on grayscale (aedes F1 0.594), because black markers and black dotted/dashed curve-dots share intensity -> curve-dots match as markers. A shape/context problem no local detector solves.
- **v9 armed forward pass** (MLLM + the [pitfalls field guide](Methodology-Five-Phase-Workflow) `references/pitfalls-and-recipes.md` + `cv_oracle.cli` tools): on the pitfall-heavy chart it WINS -- **el-94 0.818 -> 0.856** (cli template recovered 27C 15->25; the MLLM *reasoned* about dotted-curve dots instead of extracting them), nearly matching the full v3 pipeline in one armed pass. Neutral on clean charts.

**Overall conclusion:** no post-hoc recovery step beats the forward pass when it is
already decent (re-plot->compare, reconcile-merge, gated, peel-merge all import
false positives or stay neutral). The payoff of the CV work was not a better
extractor but the **field guide + deterministic tools that arm the MLLM** -- which
plays to its semantic judgment on the one hard case (dotted-curve-vs-marker) that
defeats every deterministic method. The GT-free `cv_oracle.gate` remains the most
useful standalone artifact: a pixel-confirmed, ground-truth-free recall report for
targeting fine-tuning.
