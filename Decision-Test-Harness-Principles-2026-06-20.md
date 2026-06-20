---
type: decision
up: "[[index_figure-recovery-suite]]"
decided_at: 2026-06-20
related:
  - "[[Methodology-Five-Phase-Workflow]]"
  - "[[Scoring-Rubric]]"
  - "[[Decision-Pixel-Frame-Verification-2026-06-18]]"
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Corpus-owid-r6-1]]"
tags: [decision, methodology, test-harness, principles, scoring, gt-handling]
---

# Decision: Test-Harness Principles (2026-06-20)

Operating principles for what the test harness measures, what it doesn't, and how it must treat ground truth. These were set by the user on 2026-06-20 in response to the owid-r6-1 r1 report, where the headline F1 = 0.048 was conflated with extraction quality (the real signal was lower because of contract-layer gaps, not vision-pipeline failures).

## Question

When evaluating the `graph-data-extraction` skill against a corpus, what is the test harness actually measuring, and how must it treat ground truth?

## Options considered

**A. Score extractor output verbatim against GT as supplied** — what the r1 OWID run did. Headline F1 conflates extraction quality with output-format choices (wide vs long, series-name conventions, layer_type omissions). Produces an artificially low number that hides whether the vision pipeline is working.

**B. Rationalise extractor output to GT format pre-scoring** — convert wide-form CSVs to long, fill missing `layer_type` from heuristics, etc. Score what remains. Skip charts where rationalisation is impossible.

**C. Tune the extractor (or the skill prompts) using observed GT values** — feed GT into per-chart loops to teach the extractor what to produce. Highest scores possible; not representative of real-world use.

## Decision

**B, with three named principles. Recorded here because they govern every future test run.**

### Principle 1 — The objective is accuracy AND recall of the extracted graph data

The skill's job is to recover the numbers behind a chart. The score that matters is how close the extracted (x, y) values are to the source data, across as many of the source's data points as possible. **Precision (no fabricated points) and recall (no missed points) are both first-class.**

- The replot-similarity check is a **diagnostic**, not the objective. A faithful-looking replot is evidence that the underlying numbers are right, but it is not itself the deliverable.
- F1 (or any other aggregate over per-point TP/FN/FP) is the right summary because it combines both.
- A brief report on how visually similar the replot is to the source is useful *insofar as* it helps debug or improve accuracy/recall — not as a stand-alone success metric.

### Principle 2 — Extract → replot → compare is the methodology serving Principle 1

The five-phase workflow ([Methodology-Five-Phase-Workflow](Methodology-Five-Phase-Workflow)) exists to drive accuracy/recall up. The matched-frame Phase-4 verification ([Decision-Pixel-Frame-Verification-2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18)) is part of this. The reason matched-frame matters is that it catches per-element extraction errors (mis-classified marker, dropped point, mis-calibrated tick) that would otherwise leak into the final F1.

The replot/comparison artifacts (`replot.png`, `verify_overlay.png`, `verification.json`) are **diagnostic outputs in service of Principle 1**, not the deliverable. The deliverable is the extracted `data.csv` and `calibration.json`.

### Principle 3 — GT format is irrelevant to extraction; the harness rationalises pre-scoring

Ground truth is supplied by whoever curated the corpus, in whatever format makes sense for that corpus (OWID's wide CSVs, aedes's hand-transcribed scatter rows, synthetic-r4-1's matplotlib-derived layered schema). **The extractor must produce whatever schema the SKILL.md specifies, regardless of what GT looks like.** The test harness rationalises between the two before scoring.

**Pre-extraction protocol (mandatory)**:

a) **Read the GT format and analyse it.** Identify the schema (long, wide, scatter, layered), the columns / dimensions, and the implicit conventions (units, series naming, x-axis interpretation).

b) **Determine whether the harness can rationalise the extractor's expected output (per SKILL.md Phase 5) to match the GT's representation for scoring.** Mechanical rationalisations (wide→long melt, layer_type inference, percent vs fraction unit conversion) are allowed and expected. Semantic ambiguities (e.g., scatter where color encodes a categorical: extractor labels by continent, GT pools as `Country`) may or may not be rationalisable.

c) **If a chart cannot be rationalised cleanly, skip it and flag the user.** Do NOT score it as F1 = 0 — that pollutes the headline by mixing "extraction failed" with "comparison impossible". An unscorable chart is reported as `unscorable` with the reason, separately from the F1 totals.

d) **CRITICAL — never use GT data to enhance extraction.** This includes:
   - Showing GT files to subagents during extraction (already enforced: GT files are explicitly forbidden in subagent briefs)
   - Tuning extractor parameters per chart based on what the extractor *needs to produce* to hit GT
   - Selecting which subagent approach to use based on which one happens to match GT closer
   - Iterating extractor logic on a chart until F1 reaches a target
   
   The test harness must be representative of real-world use, where GT does not exist. Any feedback from GT into the extractor breaks that representativeness and inflates scores.

### What IS allowed to read GT

The scorer and corpus tooling read GT freely; the extractor does not.

- **Scorer**: per-chart tolerance derivation from GT axis range (currently 2 % of y_range as default; see Revisit triggers below for when to tighten)
- **`map_series` fuzzy substring matching**: reading GT series names to find the corresponding extractor series name (e.g., `"24c"` extractor → `"24°C"` GT). This is rationalisation, not enhancement
- **Corpus design**: reading GT to decide which charts to include / exclude / annotate

### What is NOT allowed to read GT

- **Subagents performing extraction**: GT files are forbidden in their working set
- **The skill / recipe development loop**: extraction algorithms must be designed against the source image, not against expected GT values
- **Per-chart tolerance entries that are NOT derived from a uniform rule**: hand-tuning a chart's tolerance up because that's what makes the extraction look like a TP is fitting to GT and is forbidden. Tolerances are derived from GT *range* (a property of the data dimension, not the extractor's mistakes)

## Rejected alternatives

- **A (score verbatim)**: rejected because it conflates extraction quality with output-format conventions. The owid r1 F1 = 0.048 number is unhelpful precisely because 4 of 10 charts contributed 0 from a format mismatch, not from extraction failure.
- **C (use GT to tune extractor)**: rejected because it produces scores that don't survive contact with real-world data where GT is unavailable. The point of having aedes + synthetic + owid is that each new corpus IS a test of generalisation, not a target to be optimised against.

## Revisit triggers

- **Tolerance default (currently 2 % of y_range)**: revisit if the extractor regularly achieves < 1 % observed error on training-set charts (aedes + synthetic). When that becomes the norm, tighten the default to 1 %.
- **Relative-tolerance override (currently 1 % relative for log-y / extreme-dynamic-range charts)**: revisit when there is enough data to know what the typical relative-error budget actually is on those charts. Adjust to match observed extractor quality.
- **Rationalisation scope**: if a new corpus introduces a chart format the rationaliser cannot handle and the chart should still be scorable, extend the rationaliser; do not score F1 = 0.
- **The "unscorable" output channel**: needs to be implemented in `scoring/score_data.py`. Currently absent — charts that can't be rationalised score 0 instead.

## See also

- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — the extract → replot → compare loop these principles govern
- [Decision Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — the matched-frame check, also a diagnostic in service of Principle 1
- [Scoring Rubric](Scoring-Rubric) — the per-chart TP/FN/FP rubric that delivers the F1 these principles target
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014), [Corpus synthetic-r4-1](Corpus-synthetic-r4-1), [Corpus owid-r6-1](Corpus-owid-r6-1) — the three corpora these principles apply to
- [Report owid-r6-1 eval-r1](Report-owid-r6-1-eval-r1) — the report whose mis-reading of F1 = 0.048 prompted this decision
