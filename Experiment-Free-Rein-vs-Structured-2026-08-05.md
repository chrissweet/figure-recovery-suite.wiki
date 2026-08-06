---
type: experiment
up: "[[index_figure-recovery-suite]]"
derived_from:
  - "[[Analysis-Graph-Type-Characterization-2026-08-05]]"
  - "[[Analysis-V4-V5-Recall-Step-2026-06-24]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-owid-r6-1]]"
related:
  - "[[Scoring-Rubric]]"
  - "[[Extractor-graph-data-extraction]]"
tags: [experiment, free-rein, structured-pipeline, per-type-metric, matching-layer, full-corpus, methodology]
---

# Experiment: Free-Rein vs Structured Extraction, Full Corpus (2026-08-05)

## Question

Is an unconstrained "free-rein" extraction (current model, *"extract however you
judge best"*) better than (a) the v4 prescribed-recipe forward pass, and (b) a
"reined" structured pipeline that first determines the graph type + components by
vision and feeds them to the extractor? And does determining the graph type help
extraction at all? Run across the full 28-chart corpus, scored with the per-type
metric (not uniform TP/FN) plus an automated series/convention **matching layer**.

## Method

Three extraction arms, one output per chart:
- **v4**: the skill's forward pass (Phases 1-3), prescribed recipe, run June 2026 (`results-v4/`); exists for 26 of 28 charts.
- **free-rein**: current model, no method prescribed, no structure hints. Same inputs (image + calibration + metadata).
- **reined (structure-armed)**: current model, but handed the vision-detected base type + components (error bars, legend location, gridlines, log/percent axis) up front.

All three scored through one **matched scorer**: route the metric by graph type
(position P/R for separable scatter, count+density for dense/overlapping scatter,
curve-fidelity for lines, value for bars/stacked, marker+curve for combo), with
**overlap-based series alignment** (name-independent) and convention normalization
(cumulative-vs-segment, categorical x-index). Scores are recall / fidelity unless
noted; all figures are real script outputs.

## Results

**v4 vs free-rein** (26 charts with v4, same scorer):
- **mean v4 = 0.891, free-rein = 0.940 (Δ +0.050)**. Free-rein better on 8, v4 better on 0, ~equal on 18.
- Free-rein wins concentrated on the hard charts: annual-co2 line 0.44->0.76 (+0.32), 10-crossing-curves 0.71->1.00 (+0.29), el-75 combo 0.75->1.00 (+0.25), el-94 combo 0.69->0.93 (+0.24).

**free-rein vs reined** (28 charts):
- **mean free-rein = 0.925, reined = 0.911 — a wash** (reined slightly lower). Reined better on 3, worse on 3, ~equal on 22.
- Only clear reined win: child-mortality line 0.71->0.84. Clear reined losses (partly single-run variance on high-variance charts): el-60-b curve, el-94, gdp-per-capita.

## Findings

1. **Free-rein beats the v4 prescribed recipe** (+0.05, 8-0), precisely where v4 was weak — crossing/same-color lines and fused-marker combos. The free model builds a per-graph tool that the fixed recipe could not. (Confound: the v4 gap bundles model version June->Aug *and* method prescribed->free; not attributable to one.)

2. **Determining the graph type does NOT improve extraction.** Reined ~= free-rein. The reason: **free-rein already determines the type itself** — every free-rein agent's first act was to classify the chart, then build the matching method. Feeding the type back is redundant.

3. **Type-determination's real value is routing the METRIC, not the extraction.** The per-type metric is the actual lever, and it *requires* the type: the dense-bubble chart scores **0.58 as position P/R vs 0.91 as density** — same extraction, the type decides which number is honest.

4. **Component-awareness is a completeness check, not an accuracy lift.** Free-rein sometimes drops a whole layer (03-grouped-bar: 0 error bars). Telling it "error bars present, extract them" recovered **0 -> 30/30 caps**. This is the one place structure-arming reliably adds data.

5. **The matching layer is co-equal with extraction and still a prototype.** Raw `score_data`/naive scores were false-catastrophic three times this arc (numeric series labels -> 0.00, `"IF 24C"` vs `"IF for 24C"` -> 0.06, `CPU` vs `CPU_value` + x-index -> 0.22). The automated matched scorer itself needed two mid-run patches (categorical-x, value-based alignment). Trustworthy hands-off GT scoring does not yet exist.

6. **Vision determines type/components reliably.** Type classification agreed with the (cleaned) metadata on 28/28 and refined it into the distinctions that route the metric (stacked vs bar, dense vs sparse scatter, combo). Metadata's own `chart_type` field is inconsistent free-text and not usable directly.

## Conclusion

The simplest arm wins on accuracy: **current-model free-rein extraction**, no
prescribed recipe and no structure hints, at ~0.94 mean over the corpus. The
extensive "determine type -> arm the extractor" work produced **small-to-no gains
for extraction** but is **load-bearing for evaluation** (per-type metric routing)
and a **useful completeness check** (dropped-component recovery). The open gap is
not the extractor; it is a robust, automated **matching layer** so GT scores can
be trusted without hand-normalization.

## Caveats

- **Confounded comparisons**: v4-vs-free-rein bundles model version + method + (historically) scoring; the +0.05 is not attributable to any single cause. A clean model-vs-method isolation (current model, prescribed vs free) was not run.
- **Prototype scorer**: all corpus means are "per-type matched scoring, prototype + hand-verified," not a hardened benchmark.
- **Single-run variance**: deltas <=0.05 are within the measured noise floor (el-94 markers once swung 11->34 across identical reruns). Only >=0.1 deltas are meaningful.
- **Metric artifacts, not extraction failures**: el-60-a 0.62 (line-with-markers scored as a curve) and population 0.45 (pathological near-vertical spike) are scoring/chart pathologies.
- **Coverage**: v4 absent for gdp-per-capita and population (2 owid).

## Artifacts

- `cv_oracle/chart_area.py` — vision-primary + CV-snap chart-area recovery (spine detect, border reject, legend-location handling).
- `scoring/per_type_score.py` — per-type metric router + density metric the base rubric lacks.
- The matched-scorer prototype (overlap series alignment + convention normalization) — the piece to harden next.

## See also

- [Analysis: Graph-Type Characterization 2026-08-05](Analysis-Graph-Type-Characterization-2026-08-05) — the per-type map + metric that this experiment operationalized
- [Scoring Rubric](Scoring-Rubric) — the uniform TP/FN rubric this experiment shows is type-insufficient and needs the matching layer
- [Analysis: V4/V5 Recall Step 2026-06-24](Analysis-V4-V5-Recall-Step-2026-06-24) — the v4 forward pass this experiment benchmarks against
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the skill whose prescribed recipe (v4) free-rein outperforms
- [Experiment: Free-Rein Transcript Review 2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — drills into this result's transcripts on 4 charts; reproduces the "matching layer is the open gap" concretely (annual-co2 289 TP / 0 FP against a verified trace) and qualifies the error-bar-recovery claim (the GT has no error columns, so 0→30/30 is currently unverifiable)
