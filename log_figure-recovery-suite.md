---
type: index
up: "[[Home_figure-recovery-suite]]"
---

# Log — figure-recovery-suite

Chronological record of wiki activity.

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
