---
type: experiment
up: "[[index_figure-recovery-suite]]"
extends:
  - "[[Experiment-Free-Rein-vs-Structured-2026-08-05]]"
supports:
  - "[[Analysis-Graph-Type-Characterization-2026-08-05]]"
derived_from:
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-owid-r6-1]]"
  - "[[Corpus-synthetic-r4-1]]"
related:
  - "[[Scoring-Rubric]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [experiment, free-rein, transcript-review, per-type-metric, matching-layer, improvement-levers, cv_oracle, methodology]
---

# Experiment: Free-Rein Transcript Review, 4 Charts (2026-08-06)

## Question

Free-rein extraction (ask the current model, no prescribed recipe, no tools) won
the [Experiment: Free-Rein vs Structured 2026-08-05](Experiment-Free-Rein-vs-Structured-2026-08-05)
comparison. If the winning method is "just ask the LLM," **where is the lever to
improve it?** Run one free-rein pass on 4 charts spanning the corpus's known
failure modes, score each, then **mine the transcripts** for the reusable
structure hidden inside free-rein.

## Method

Four charts, one free-rein subagent each (Python/opencv; image + metadata only,
inputs staged in isolation so no agent could read ground truth). Each agent kept
a verbatim `trajectory.md` and preserved every script. Each output scored with
`scoring/per_type_score.py` (type-routed metric). Charts, chosen to span the
named failure modes:

- `aedes-aegypti-2014/el-94` — grayscale-fusion combo (the project's deep-dived hardest chart)
- `owid-r6-1/life-expectancy-vs-gdp-per-capita` — dense bubble scatter (the "97-marker gap" chart)
- `owid-r6-1/annual-co2-emissions-per-country` — 7-series time-series line, large dynamic range
- `synthetic-r4-1/03-grouped-bar-errbars` — grouped bar with error bars

**Methodology caveat (honest):** the OWID metadata leaked the exact GT row count
via an `n_gt_rows` field the input-staging strip missed (it only removed
`n_points`, which the aedes/synthetic charts use). Both OWID agents nonetheless
**under-shot** the known count (132/165, 894/1393) and reported the gap rather
than gaming to it, so the leak did not inflate results; the transcript *behaviour*
(what the harness did) is unaffected by a count hint. The aedes and synthetic runs
had no count leak.

## Results

Real `per_type_score.py` output (`assets/freerein-transcript-2026-08-06/scores.json`):

| chart (corpus) | type | primary metric | score | reading |
|---|---|---|---|---|
| el-94 (aedes-aegypti-2014) | grayscale-fusion combo | position F1 | **0.93** (R 0.88, P 0.99) | real; hardest chart, solid |
| life-expectancy-vs-gdp (owid-r6-1) | dense bubble | density corr | **0.94** (count ratio 0.80) | real; positions F1 0.79 |
| annual-co2 (owid-r6-1) | multi-line | curve fidelity F1 | **0.34** (R 0.21, P 1.0) | **mostly a scorer artifact** + 21% real drop |
| 03-grouped-bar-errbars (synthetic-r4-1) | grouped bar | bar-value F1 | **1.00** | perfect; **error bars unscorable** |

Three of four extractions are verified-correct against source pixels by the
agents' own overlays (below). Two scores are **not** what the number says
(see Findings 4-5).

## Finding 1 — free-rein runs the same 6-step skeleton on every type

Across four different chart types, with no prompting, every trajectory followed
an identical implicit skeleton:

1. Read metadata + eyeball full image → hypothesise structure (type, series, layers, colours)
2. **Calibrate axes** by detecting gridlines / tick-label pixels → linear or log fit, residual-checked to <0.1 px (deterministic, identical every run)
3. Build a per-type detector (colour mask / matched filter / template / distance-transform)
4. Iterate the detector against contaminants (Finding 2)
5. **Verify** by overlaying extracted points on the original, then zoom only the residual-ambiguous regions
6. Honestly flag unrecoverable regions

This confirms and extends [Analysis: Graph-Type Characterization 2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05):
the model builds a per-graph tool *and* re-derives the same calibration + verify
scaffolding from scratch each time. Zoom fired only at local ambiguities, never
as a whole-chart mode (also as that analysis found).

## Finding 2 — the same 4 contaminant classes bite every run, rediscovered from scratch

The detector-iteration in step 4 was the same four failure classes each time:

| contaminant | which chart (corpus) | cost when missed |
|---|---|---|
| legend swatch / dot leaks into data | grouped-bar (synthetic-r4-1), el-94 (aedes) | bogus bar top (value 105), phantom point |
| colored text labels inside plot | life-exp (owid-r6-1) | 319 false blobs → eroded to 132 |
| antialiased edge = colour collision | annual-co2 (owid-r6-1), **5 tracer iterations** | one series "steals" another's line (UK took China's 12B) |
| detection threshold vs fill brightness | grouped-bar (synthetic-r4-1) | green fill (82.7) < dark<90 killed all lower error caps |

Each was solved competently but **from zero**, costing iterations (el-94: 52
scripts, ~24 min, 1.4M tokens) and, when a run failed to catch one, costing
accuracy directly.

## Finding 3 — where free-rein actually loses (real vs artifact)

- **Real, recoverable** — annual-co2 (owid-r6-1) drops faint low-value early line
  segments below its saturation threshold (China pre-1940, etc.). Quantified:
  **21% of GT (291/1393 points)** lie before each series' traced start, an
  automatic false-negative cleanly attributable to "traced the easy part, gave up
  on the faint early part."
- **Real, structural** — life-exp (owid-r6-1) dots occluded under big population
  bubbles are unrecoverable from the PNG.
- **Artifact** — see Findings 4-5.

## Finding 4 — annual-co2 F1=0.34 is dominated by the measurement layer, not extraction

The curve-fidelity score is R 0.21 with **P 1.0** and **0 false positives**:
289 GT points matched, 1104 missed, none wrong. A trace the overlay confirms
follows every one of the 7 lines cannot be 79% wrong at extraction. The miss
decomposes as 21% out-of-range truncation (Finding 3, real) plus a large residual
from the scorer's tolerance model for a large-dynamic-range multi-series line
chart and its out-of-range=FN rule. This **reproduces concretely** the open gap
named in [Experiment: Free-Rein vs Structured 2026-08-05](Experiment-Free-Rein-vs-Structured-2026-08-05):
a robust, automated matching layer does not yet exist. (owid-r6-1)

## Finding 5 — the grouped-bar error-bar recovery is unmeasurable in the current benchmark

The agent extracted all 15 bar values (F1 1.0) **and** all 30 error-bar caps
(y_lo/y_hi). But the ground-truth file for `03-grouped-bar-errbars` has columns
`layer_idx,layer_type,series,x,y` — **no error columns at all** — so
`per_type_score.py` reports `errbar_completeness: {gt_errbars: 0, extracted: 0}`.
The benchmark cannot score error-bar recovery on this chart.

This **qualifies** a claim in [Experiment: Free-Rein vs Structured 2026-08-05](Experiment-Free-Rein-vs-Structured-2026-08-05),
which called dropped-component recovery (error bars, 0 → 30/30 caps) "the one
place structure-arming reliably adds data." That recovery is real in the
extraction but **currently unverifiable by the harness** because the GT lacks
error-bar values. (synthetic-r4-1)

## Verification overlays (agent self-verification, the transcript made visual)

Each agent's own overlay of its extraction on the source image, in
`assets/freerein-transcript-2026-08-06/`:

- ![el-94 overlay](assets/freerein-transcript-2026-08-06/el-94_overlay.png) — crosses centered on markers, curve samples on the fitted lines
- ![life-exp overlay](assets/freerein-transcript-2026-08-06/life-exp-vs-gdp_overlay.png) — one center per bubble, none on colored label text
- ![annual-co2 overlay](assets/freerein-transcript-2026-08-06/annual-co2_overlay.png) — every series followed onto its line (yet the scorer says 0.34)
- ![grouped-bar overlay](assets/freerein-transcript-2026-08-06/grouped-bar_overlay.png) — bar tops and error caps land on the drawn marks

Full trajectories and extracted CSVs are in the same asset directory
(`*_trajectory.md`, `*_data.csv`).

## Conclusion — the improvement architecture

Free-rein looks unimprovable only if treated as a monolith. The transcripts show
it is a **fixed 6-step skeleton failing in a fixed set of 4 contaminant classes +
1 coverage class** — a very improvable target. Three levers, in dependency order:

1. **Measurement first.** 2 of 4 scores are scorer/GT artifacts (Findings 4-5).
   Harden the matching layer (band-aware tolerance, out-of-range handling, series
   alignment) and backfill error-bar ground truth. Until then, extraction gains
   are invisible and "free-rein is already ~0.94" is partly a mismeasurement.
2. **Seed the scaffolding as optional tools, not a recipe.** Provide
   calibration-from-gridlines and the 4 contaminant-removal steps as tools the
   agent *may* call, pre-seeded with the pitfalls it currently rediscovers (the
   [cv_oracle](Extractor-graph-data-extraction) direction). Kills the el-94 thrash
   and the contaminant-class misses, without removing the model's freedom to
   override. Prescribing a recipe is rejected (it lost in the 2026-08-05 run); this
   arms the free agent instead.
3. **Targeted coverage-critic second pass.** The earlier untargeted recall step
   (v5/v6) failed. The transcripts show exactly where to target: per-line
   axis-extent coverage and sub-threshold bands. A critic that overlays extraction
   on the image and asks "which plausible marks/segments have no nearby extracted
   point?" then re-traces just those recovers the 21% annual-co2 early-drop.

## Caveats

- **n = 1 pass per chart**, 4 charts; characterised, not a benchmark. Per-chart
  single-run variance applies (the 2026-08-05 run noted deltas ≤0.05 are noise).
- **GT count leaked** to the 2 OWID runs via `n_gt_rows` (see Method); did not
  inflate results but is a staging bug to fix before any clean re-run.
- The 4-chart scores are per-type matched scoring (prototype), not a hardened
  benchmark, same status as the 2026-08-05 corpus means.
- annual-co2's "mostly measurement" attribution rests on P 1.0 / 0 FP against an
  overlay-verified trace; the exact real-vs-artifact split awaits the hardened
  matcher of Lever 1.

## See also

- [Experiment: Free-Rein vs Structured 2026-08-05](Experiment-Free-Rein-vs-Structured-2026-08-05) — the corpus-wide comparison this drills into; this page extends its "matching layer is the open gap" and qualifies its error-bar-recovery claim
- [Analysis: Graph-Type Characterization 2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05) — the per-graph-tool + surgical-zoom findings this transcript review confirms and extends into the 6-step skeleton
- [Scoring Rubric](Scoring-Rubric) — the rubric whose matching layer Findings 4-5 show is the highest-leverage fix (out-of-range curve FN; missing error-bar GT)
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the skill/cv_oracle whose tool surface Lever 2 would seed with the 4 contaminant fixes
- [Analysis: Attention-Map Visualization 2026-08-12](Analysis-Attention-Map-Visualization-2026-08-12) — reconstructs this run's saved zoom crops into an attention heatmap/box map, making the 6-step-skeleton + surgical-zoom finding visual (el-94 attention concentrates on the fusion zone)
- [Analysis: Difficulty Taxonomy from Transcript Mining 2026-08-13](Analysis-Difficulty-Taxonomy-From-Transcripts-2026-08-13) — mines these transcripts for difficulty; the "4 contaminant classes" here become its Perception rows, split from Structural (unrecoverable) and Semantic (convention) difficulty
