---
type: entity
up: "[[index_figure-recovery-suite]]"
related:
  - "[[Corpus-aedes-aegypti-2014]]"
  - "[[Corpus-synthetic-r4-1]]"
  - "[[Extractor-graph-data-extraction]]"
  - "[[Report-owid-r6-1-eval-r1]]"
tags: [corpus, ground-truth, owid, real-world, second-corpus]
---

# Corpus: owid-r6-1

A 10-chart real-world second corpus (2026-06-20) assembled from [Our World in Data](https://ourworldindata.org/) to test chart types the original [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) does not exercise: stacked area, log-x scatter, percent y-axis, SI-suffix tick labels, BCE x-axis, dollar tick labels, many-crossing line plots. Complementary to [Corpus-synthetic-r4-1](Corpus-synthetic-r4-1) which has exact GT via matplotlib transforms; owid-r6-1 has GT downloaded directly from OWID's CSV API (no human transcription).

Total: **10 charts, 8144 ground-truth data rows across the visible series.**

## Location

`corpora/owid-r6-1/charts/<chart-slug>/` per chart:

- `image.png` — chart rendered by OWID's grapher (`{slug}.png?tab=chart`)
- `ground_truth_raw.csv` — raw filtered CSV from OWID (`{slug}.csv?csvType=filtered&tab=chart`)
- `ground_truth.csv` — reformatted to the layered `layer_idx, layer_type, series, x, y` schema
- `metadata.json` — chart_id, source URL, chart type, feature stressed, axis titles/units, series list

Generator at `corpora/owid-r6-1/build_corpus.py` — handles three CSV patterns (long single-value, wide multi-value with one entity, scatter with single-year multi-value). The image and raw CSV are downloaded with `curl`; the build script reformats GT only.

## Charts

| slug | type / stressed feature | GT rows | series |
|---|---|---|---|
| life-expectancy | multi-series line, regional time series | 473 | 6 |
| annual-co2-emissions-per-country | line, SI-suffix tick labels ("12 billion t") | 1393 | 7 |
| global-primary-energy | **stacked area, 10 sources** | 770 | 10 |
| life-expectancy-vs-gdp-per-capita | **scatter, log-x**, marker-size encoded | 165 | 1 |
| share-of-individuals-using-the-internet | line, percent y | 168 | 8 |
| child-mortality | line, percent y, noisy early data | 1044 | 7 |
| population | line, BCE x-axis, extreme dynamic range | 1827 | 7 |
| share-electricity-low-carbon | line, percent y | 328 | 8 |
| co2-emissions-per-capita | line, **many crossings** | 1626 | 9 |
| gdp-per-capita-worldbank | line, dollar tick labels | 350 | 10 |

## Provenance

- **Generated:** 2026-06-20 in project repo branch `main`, commit `f9fe20c`
- **Source:** OWID's grapher endpoint, image PNG and filtered CSV per chart (see chart URLs in each `metadata.json`)
- **Reproducibility:** `python3 corpora/owid-r6-1/build_corpus.py` re-runs the GT reformat from the raw CSVs; re-downloading the raw files via the OWID URLs in metadata regenerates the corpus from scratch
- **License:** OWID charts and data are CC BY; this corpus is for benchmark / research use, citing OWID

## Why this corpus

Named in the [r5 report's open-work section](Report-eval-r5) as the next leverage point: "a second real-world corpus, ideally with chart types aedes doesn't have (dual-y, log scales, stacked bars). The synthetic corpus has rehearsed every recipe section for those types; pointing them at real charts is the test." owid-r6-1 IS that test.

## First-pass result (no patches)

See [Report-owid-r6-1-eval-r1](Report-owid-r6-1-eval-r1) for the full evaluation. Headline: **scorer combined F1 = 0.048**, but **per-element verifier = 88.6 %**. The 18× gap is the finding: the vision pipeline works on a fresh real-world corpus; the contract layer (scorer's per-chart tolerance entries) does not yet exist for owid chart IDs, so every chart falls through to a default `y_tol = 0.05` calibrated for survival fractions, which is wildly tight against y values in billions of tonnes / percent points / dollars. **No patches were applied for the r1 evaluation per user directive — the gap is named, not closed.**

## See also

- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — the first real-world corpus, hand-transcribed GT
- [Corpus synthetic-r4-1](Corpus-synthetic-r4-1) — the synthetic corpus with exact GT via matplotlib transforms
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — the extractor; r6-1 was the first corpus to test the v4 conventions outside of synthetic
- [Report owid-r6-1 eval-r1](Report-owid-r6-1-eval-r1) — the first-pass evaluation, no patches
- [Report eval-r5](Report-eval-r5) — predecessor report that named the second-corpus follow-up as next leverage point
- [Decision-Test-Harness-Principles-2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — the test-harness rules; the r1 mis-reading of this corpus's F1 = 0.048 is what prompted them
- [Experiment-Free-Rein-Transcript-Review-2026-08-06](Experiment-Free-Rein-Transcript-Review-2026-08-06) — free-rein transcript review; this corpus's annual-co2 (multi-line) and life-expectancy-vs-gdp (dense bubble) drove both measurement-artifact findings (curve-metric out-of-range FN; the 21% early-segment drop)
