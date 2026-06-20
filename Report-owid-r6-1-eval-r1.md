---
type: source-summary
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Corpus-owid-r6-1]]"
  - "[[Report-eval-r5]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Scoring-Rubric]]"
tags: [report, owid, r6-1, no-patches, contract-layer, honest-reporting]
---

# Report: owid-r6-1 Evaluation Report (r1)

First evaluation of the `graph-data-extraction` skill against [Corpus-owid-r6-1](Corpus-owid-r6-1). Lives at `docs/owid-r6-1_eval_r1.pdf` (markdown source `docs/owid-r6-1_eval_r1.md`). 19 pp.

**No pipeline patches were made during or after the extraction run.** This report is the honest output of pointing the v4 skill at a fresh real-world corpus with the existing scorer / verifier defaults. Per the user directive at run-time.

## Headline

\

| metric | value | meaning |
|---|---|---|
| Scorer combined F1 | **0.048** | 202 TP / 7942 FN / 0 FP across 8,144 GT rows |
| Per-element verifier | **88.6 %** (729/823) | extracted artifacts agree with `image.png` |

\

**The 18× gap between the two metrics IS the finding.** The vision pipeline produces extractions that match `image.png` for ~89 % of per-element checks (similar to aedes 92 % and synthetic 88 %), but the scorer's pair-matching fails because the default tolerance `y_tol = 0.05` (calibrated for survival fractions on aedes) is wildly tight for y values that span billions of tonnes, percent points, dollars, or millions of people. Without per-chart tolerance entries for owid chart IDs in `DEFAULT_TOLS`, every chart fell through.

## Five honest gaps named

1. **No per-chart tolerance entries for owid charts** in `scoring/score_data.py` `DEFAULT_TOLS`. The same gap surfaced on synthetic-r4-1 at r5 and was closed by adding entries; owid would need the same. The deeper fix is a tolerance-inference fallback that computes a default from each chart's y-range.
2. **Scatter series-name model mismatch**: for `life-expectancy-vs-gdp-per-capita`, the extractor labeled markers by continent (Africa, Asia, ...) using the legend swatch colors; GT pooled all to a single `Country` series. Both reasonable; neither canonical. `map_series` cannot pair the two. The SKILL.md doesn't yet specify which interpretation the extractor should choose.
3. **File-naming drift in 2 of 10 extractor outputs**: `population/` had no `chart_metadata.json`; `gdp-per-capita-worldbank/` used `metadata.json` / `reconstruction.png` / `extraction_info.json` instead of the SKILL.md-named files. Both ran the scorer fine; verifier coverage suffered. A sixth `data.csv` convention (file naming) is the implied addition.
4. **Resolution limit on extreme-dynamic-range charts**: `population` 0 to 8 billion on one axis; Oceania's 46 M (2023) reads as 0 because it's sub-pixel against the y-range. Not fixable in the extractor — the chart itself doesn't have the resolution.
5. **The `share-electricity-low-carbon` brief was wrong about a broken axis**. The subagent measured gridline pixel positions directly (uniform 77 px / 20 pp) and **correctly contradicted the brief** in its `calibration.json`. The visible "gap" between 60-80 % is empty data space, not an axis discontinuity.

## Per-chart F1 + verifier

\

| chart | scorer F1 | verifier | dominant issue |
|---|---|---|---|
| life-expectancy | 0.029 | 36/50 (72 %) | y_tol vs 0-80 yr range |
| annual-co2-emissions-per-country | 0.000 | 46/49 (94 %) | y_tol vs billions of tonnes |
| global-primary-energy | **0.256** | 59/67 (88 %) | thin top-bands land within tol |
| life-expectancy-vs-gdp-per-capita | 0.000 | 123/134 (92 %) | series-name mismatch (Gap 2) |
| share-of-individuals-using-the-internet | 0.058 | 52/59 (88 %) | y_tol vs 0-100 % range |
| child-mortality | 0.000 | 3/12 (25 %) | y_tol + sparse chart_metadata |
| population | 0.000 | 2/7 (29 %) | y_tol + missing chart_metadata.json |
| share-electricity-low-carbon | **0.380** | 48/62 (77 %) | flat regions land within tol |
| co2-emissions-per-capita | 0.000 | 3/11 (27 %) | y_tol + sparse chart_metadata |
| gdp-per-capita-worldbank | 0.000 | 357/362 (99 %) | y_tol vs $0-$80,000 range |
| **TOTAL** | **0.048** | **729/823 (88.6 %)** | |

## Methodology framing earned

The two-corpus pattern from r5 (synthetic catches algorithm correctness, real catches parameter assumptions, together catch contract drift) extends with owid-r6-1: **a second real-world corpus catches contract gaps the first real-world corpus doesn't, because the first corpus's tolerances are over-fit to its own conventions.** The aedes tolerance entries hid the lack-of-defaults problem; pointing the same scorer at owid reveals it immediately. The fix should be a *generic* default (range-based heuristic), not another curated set of entries.

## Provenance

- **Source**: `docs/owid-r6-1_eval_r1.pdf` + `.md` on project repo branch `main`, commit `f9fe20c`
- **Side-by-side composites**: `docs/figs/owid_*_compare.png` via `docs/build_compare_figs_owid.py` (parallel to aedes + synthetic builders)
- **Render**: pandoc + xelatex, mainfont "Arial Unicode MS"

## What this report does NOT do

Per the user directive: **no fixes applied**. The report's "What's next" section lists what a follow-up run could change, with the speculative F1 lift each fix would deliver. Those fixes were deliberately deferred so the gap-vs-fix comparison can be measured cleanly in a subsequent run.

## See also

- [Corpus owid-r6-1](Corpus-owid-r6-1) — the corpus this evaluates
- [Report eval-r5](Report-eval-r5) — predecessor report that named owid as the next leverage point
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the first real-world corpus
- [Corpus synthetic-r4-1](Corpus-synthetic-r4-1) — the synthetic corpus whose contract-layer cleanup at r5 didn't transfer to owid
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor, v4 conventions
- [Decision Test-Harness Principles 2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — the principles this report prompted: the headline F1 = 0.048 conflated extraction quality with output-format choices; future runs rationalise pre-scoring or skip-and-flag rather than zeroing
