---
type: index
up: "[[Home_figure-recovery-suite]]"
---

# Log — figure-recovery-suite

Chronological record of wiki activity.

## [2026-06-18] ingest | aedes-2014 pass-3 reports (eval_r3 + full_report)
- by: Chris Sweet via claude-code
- Ingested two source PDFs from `docs/`:
  - [Report-aedes-2014-eval-r3](Report-aedes-2014-eval-r3): pass-3 narrower scoring report (9 pp). Per-chart per-series TP/FN/FP, corpus totals, per-chart epsilon table (4 - 25 % of axis span), match-tightness distribution on the 220 TP pairs (median 0.22, mean 0.28, max 0.96, 89.6 % within ε / 2)
  - [Report-aedes-2014-full-report](Report-aedes-2014-full-report): full report (12 pp). Adds Pass 1 baseline + v1→v2 + Pass 2 + v2→v3 + Pass 3 iteration history, Part 2 methodology summary with the per-chart-type recipe assignments, known-limits section with the four documented failure modes, and the artifact tree
- **Stale-claim correction** (honest reporting): the existing [Corpus-aedes-aegypti-2014](Corpus-aedes-aegypti-2014) and [Extractor-graph-data-extraction](Extractor-graph-data-extraction) pages reported `TP/FN/FP = 221/30/18, P=0.925, R=0.880, F1=0.902, Jaccard=0.822`. Both pass-3 reports (eval_r3 page 1 + full_report page 9) report the actual measured `TP/FN/FP = 220/31/19, P=0.921, R=0.876, F1=0.898, Jaccard=0.815`. Off by one TP and counter-balancing FN/FP. The wiki was wrong. Updated both pages to match the reports; headline rounded F1 = 0.90 still holds, so Index and Home entries did not need touching for the rounded number
- Added Methodology and Scoring-Rubric See also entries pointing into the reports: Methodology → full_report Part 2 + Pass-3 bugs; Scoring-Rubric → eval_r3 match-tightness distribution (which validates the per-chart epsilon defaults)
- Added a new "Reports" top-level category to [index_figure-recovery-suite](index_figure-recovery-suite) and to [Home_figure-recovery-suite](Home_figure-recovery-suite) (mirrors the Index per SCHEMA's home-update rule for new top-level categories)

## [2026-06-18] lint | Home up-link, index gaps for Reference / Meta
- by: Chris Sweet via claude-code
- Removed dead `up: "[[WIKI-INDEX]]"` from [Home_figure-recovery-suite](Home_figure-recovery-suite); the home page is the wiki root and had a leftover template parent that pointed at a non-existent target
- Added a "Reference / Meta" category to [index_figure-recovery-suite](index_figure-recovery-suite) and listed the two previously-uncatalogued meta pages: [SCHEMA_figure-recovery-suite](SCHEMA_figure-recovery-suite) and [Edge-Types](Edge-Types)
- No content pages were edited; no metrics were changed. Two known-by-design exceptions left as-is: `Home.md` has no frontmatter (it's the GitHub-wiki redirect file SCHEMA explicitly marks as never edited), and the "Reference / Meta" section is a new top-level category on Index but is not promoted onto Home's curated nav (Home represents the working surface; meta-docs are reachable via the Index + the existing "See SCHEMA…" footer link)

## [2026-06-18] create | Initial methodology + corpus + extractor pages
- by: Chris Sweet via claude-code
- Ingested the methodology and first benchmark entries from the project repo. Four pages created:
  - [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow): the reference methodology any extractor in this suite is expected to follow. Five phases (image → calibrate → extract → re-plot → deliver) with Phase 4's close-the-loop validation called out as the definition of "done." Documents what the method covers vs. its four named failure modes (filled-marker-on-solid-curve, dotted-curve-with-marker-height-spacing, steep curves, crossing curves)
  - [Calibration Schema v1.0](Calibration-Schema-v1): the JSON format every extractor emits next to its `data.csv`. Leads with `plot_frame_box.offset / .size` and `pixels_per_coordinate_unit` so a downstream consumer needs no calibration math. Includes `data_to_pixel_formula` (closed-form `col=`, `row=` strings) and a `worked_example` block as a built-in unit test. Documents why this schema was chosen over the data-extent-only alternative
  - [Scoring Rubric](Scoring-Rubric): greedy nearest-neighbor pairing with Chebyshev distance normalized by per-axis tolerances; per-series TP/FN/FP and corpus-level Precision / Recall / F1 / Jaccard. Defaults documented per chart with widened x_tol on grouped bar charts. Explains why naked recall, squared error on matched pairs, and curve-based metrics were rejected
  - [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014): the first corpus (8 charts, 251 GT points). Documents provenance (paper-atomizer), known label-mismatch quirks (Series 1/2/3 in el-60-b, pooled "Data Points" in el-75, fit-curve points in el-94 / el-100), and the three series that hit documented failure modes (el-94 27°C, el-100 27°C, el-100 24°C)
  - [Extractor graph-data-extraction](Extractor-graph-data-extraction): the first extractor (pure-vision OpenCV + matplotlib Claude Code skill from upstream `chrissweet/AI_skills`). Project-local install at `.claude/skills/graph-data-extraction/`. Headline F1 = 0.90 on aedes-aegypti-2014, with five of eight charts F1 = 1.00. Iteration history (three passes against the corpus, two bugs caught at Phase 4)
- Updated [index_figure-recovery-suite](index_figure-recovery-suite) with three category sections (Methodology / Corpora / Extractors) and updated [Home_figure-recovery-suite](Home_figure-recovery-suite) with the same categories as a curated nav surface
- The methodology page deliberately cross-references the corpus and extractor pages — the failure modes documented in the methodology are validated by specific series in the corpus, so the cross-references go both ways and a future reader can trace a methodology claim to its evidence

## [2026-06-18] create | Wiki initialized
- by: Chris Sweet via claude-code
- Created wiki structure with namespaced navigation files
- Ready for first ingest
