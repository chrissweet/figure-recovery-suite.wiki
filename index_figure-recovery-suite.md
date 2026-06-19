---
type: index
up: "[[Home_figure-recovery-suite]]"
---

# Index — figure-recovery-suite

Catalog of all wiki pages, organized by category.

## Overview
- [Home](Home_figure-recovery-suite) — Project summary and navigation

## Methodology
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — The reference methodology for chart digitization. Five phases (image → calibrate → extract → re-plot → deliver), with the close-the-loop validation step in Phase 4 as the definition of "done." Documents what the method covers vs. its four named failure modes
- [Scoring Rubric](Scoring-Rubric) — Greedy nearest-neighbor TP/FN/FP matching with per-axis tolerances, per-series and corpus-level Precision / Recall / F1 / Jaccard. Tolerance defaults per chart, plus widened x_tol for grouped bar charts where bars sit offset from tick centers
- [Calibration Schema v1.0](Calibration-Schema-v1) — Schema for the `calibration.json` files every extractor emits. Leads with `plot_frame_box.offset / .size` and `pixels_per_coordinate_unit` so a downstream consumer needs no calibration math. Includes a `worked_example` block as a built-in unit test

## Corpora
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — 8 charts from a paper on *Aedes aegypti* parity and longevity. 251 ground-truth data points across 8 charts (line plots, scatters, grouped bar charts, grayscale shape scatters, scatters with same-color fit curves). Documents known label-mismatch quirks and the three series where current extractors hit documented failure modes

## Extractors
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — Pure-vision (OpenCV + matplotlib) Claude Code skill from upstream `AI_skills`. Project-local install at `.claude/skills/graph-data-extraction/`. F1 = 0.90 on `aedes-aegypti-2014` (five of eight charts perfect); errors concentrate in three charts hitting documented failure modes

## Reports
- [Report aedes-2014 eval-r3](Report-aedes-2014-eval-r3) — pass-3 narrower scoring report for graph-data-extraction on aedes-aegypti-2014. Per-chart per-series TP/FN/FP, corpus totals (220/31/19, F1 = 0.898), per-chart epsilon table, plot-frame pixel-coordinate table, match-tightness distribution on the 220 TP pairs (median 0.22, mean 0.28, 89.6 % within ε / 2). `docs/aedes-2014_eval_r3.pdf`
- [Report aedes-2014 eval-r4](Report-aedes-2014-eval-r4) — successor to r3, covering everything done on the project repo's `image-matching-extraction` branch. Adds matched-frame overlays per chart, the per-element verifier results (439/476 = 92.2 % pass, el-94 at 1.00), the methodology evolution narrative (r3 → v4 path through three phases), and the el-94 defect-closure step-by-step. **Combined F1 0.898 (r3) → 0.912 (v4)**; no remaining open extraction defects on the corpus. `docs/aedes-2014_eval_r4.pdf`
- [Report aedes-2014 full report](Report-aedes-2014-full-report) — broader sibling: same per-chart content plus Part 1 iteration history (Pass 1 → v1→v2 → Pass 2 → v2→v3 → Pass 3, with the two Phase-4-caught bugs narrated) and Part 2 methodology summary. `docs/aedes-2014_full_report.pdf`

## Audits & analyses
- [Phase-4 Audit 2026-06-18](Phase-4-Audit-2026-06-18) — Workflow-driven retrospective on whether Phase 4 actually drove refinement on the corpus run. **Finding:** methodology is iterative on paper but was run as one-shot in practice; 5 of 8 charts have severity-high mismatches (missing trend lines, missing fit curves, missing error bars, bar-x drift). 12 concrete action items ranked by leverage. Raw audit JSON at `docs/audits/phase4-audit-2026-06-18.json` in the project repo. Project-root summary at `TODOS.md`
- [Phase-4 Close-The-Loop 2026-06-18](Phase-4-Close-The-Loop-2026-06-18) — follow-up pass acting on the audit's action items. Per-chart fixes in `extractors/graph-data-extraction/results-v2/`, plus `scoring/phase4_check.py` enforcing the gating assertion. Gate state 4/8 → 7/8 PASS. The eighth (el-94 27 °C squares on the solid fit curve) is documented failure-mode #1 and was deferred. F1 0.898 → 0.883 — above the 0.88 floor, traded for closing the visual gaps

## Decisions
- [Decision: Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — Phase 4's closed-loop check moves from "render fresh matplotlib `replot.png` and compare side by side with `image.png`" to "draw each detected pixel-space artifact (axes, ticks, markers, lines, curves, error caps, legend box) on a copy of `image.png` as `overlay.png` and check per-element coincidence within an epsilon." Side-by-side only verified element existence; pixel-frame overlay catches calibration drift, classification, and count errors and does not require ground truth. Implemented on project repo branch `image-matching-extraction`

## Skill Validation
- [TDD el-60-a 2026-06-19](TDD-el-60-a-2026-06-19) — first per-chart TDD pass under the matched-frame Phase-4 methodology. Five sequential steps (markers / tick-grid drift / marker precision / connecting lines / axis data) on a chart previously marked ✓ by eye. Surfaced three real refinements the by-eye check could not have caught: `V_max=255` to match pure-primary palettes, `§3a` now emits the line layer (validated point-to-point), and `chart_metadata.json` as a first-class deliverable. All three backported to the skill on branch `image-matching-extraction` (commit `b46b790`)
- [TDD el-88 2026-06-19](TDD-el-88-2026-06-19) — second pass, on the hardest chart (75 markers, grayscale-shape classifier). Confirms the methodology generalises. Three new refinements: `scoring/data_csv_legend_check.py` Phase-5 gate (caught 3 phantom rows the audit missed), §2b chart-family note ("open diamond" is intent, not always literal rendering — el-88's diamonds are filled with light gray), and `chart_metadata.json` `title: null` discipline when the source has no axis title. Disproves three of the audit's el-88 claims (tail diamond present; "1.5 % y-offset" not in current data; borderline disk at (25.7, 0.476) fine). Backported on branch `image-matching-extraction` (commit `9b92b1f`)
- [TDD el-94 2026-06-19](TDD-el-94-2026-06-19) — third pass, on the corpus's documented failure-mode #1 chart (filled markers fusing with same-color solid fit curve). **First chart where the audit's primary defect claim survives matched-frame testing**: 27 °C Recall = 0.56 confirmed (~11 source gray squares without ringed overlays + 6 of 14 extracted with biased centroids). Three new refinements: §3 curve-trace continuity at crossings (fix for the chaos at x ≈ 23-30), §2b diamond-pixel-probe generalised from "do this on el-88" to mandatory (el-94's diamonds are truly open vs el-88's light-gray-filled), and `Spline Chart` layer in `data.csv` parallel to el-60-a's `Line Graph`. Backported on branch `image-matching-extraction` (commit `19c4dc2`). **In the same session the defect was closed** (commit `74ca3e2`): vertical opening (3×1) + 2×2 dilation in §3b recovers 27 °C from 14 → 25 markers, matching audit's expected truth count. The corpus has no remaining open extraction defects.
- **v3 corpus sweep** (2026-06-19, branch `image-matching-extraction` commit `7d15987`) — applied the cumulative TDD lessons to the remaining five charts. Layered `data.csv` (Scatter Plot + Line Graph / Spline Chart layers) + `chart_metadata.json` + `calibration.json` per chart; layer-aware `score_data.py` to grade each layer separately. **Combined F1 0.630 (baseline) → 0.879 (v2) → 0.912 (v3)**, a +0.282 cumulative lift across all backports. Legend-hit gate clean (6 PASS, 2 SKIP for charts without legend exclusion, 0 FAIL).
- **Per-element image-matching verifier** (2026-06-19, commits `7550ac5` + `8ebd10c`) — `scoring/verify_artifacts.py` consolidates the methodology the three TDD passes exercised by hand into one driver. Derives the per-element artifact list from calibration + layered `data.csv` + `chart_metadata.json`, runs a type-specific predicate per artifact against `image.png` within a per-type epsilon tolerance, emits `verification.json` + `verify_overlay.png`. After one predicate refinement (widen the grouped-bar column search window to ±70 px so the predicate finds the actual bar position rather than the tick centre): **439/476 = 92.2 %** PASS across the corpus; **el-94 reaches 1.00** (the full-TDD chart). The bar-search fix lifted el-62 from 0.64 → 0.82 and el-80 from 0.43 → 0.75.

## Reference / Meta
- [SCHEMA figure-recovery-suite](SCHEMA_figure-recovery-suite) — Wiki conventions: page format, frontmatter, naming, cross-referencing, edges-as-interface-operations, inline body annotations (Variant 1), log entry attribution, and the ingest / query / lint operations
- [Edge Types](Edge-Types) — Canonical 16-predicate vocabulary for typed edges (`extends`, `supports`, `criticizes`, `partOf`, `dependsOn`, `defines`, `resolvedBy`, `incorporatedInto`, `outOfScopeFor`, `precedes`, `feedsInto`, `concept`, `related`, `mentions`, `source`, `up`). Anchor target for inline `[*predicate*](Edge-Types#predicate)` carrier links

<!-- Add pages here as the wiki grows -->
