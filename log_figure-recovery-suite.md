---
type: index
up: "[[Home_figure-recovery-suite]]"
---

# Log — figure-recovery-suite

Chronological record of wiki activity.

## [2026-06-18] ingest | Phase-4 close-the-loop pass: acted on the audit (gate + results-v2)
- by: Chris Sweet via claude-code
- Filed [Phase-4-Close-The-Loop-2026-06-18](Phase-4-Close-The-Loop-2026-06-18) as a `type: analysis` page closing loops from the morning's [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18). Records the follow-up pass that acted on the audit's twelve ranked action items
- **What changed in the project repo** (not the wiki, but the source-of-truth for this page): `scoring/phase4_check.py` implements the gating assertion (refuses to mark a chart done while `run_meta.json` carries `"not extracted"` (case-insensitive) in any string field, has a top-level `known_undercount` field, or declares/renders different series counts). `extractors/graph-data-extraction/results-v2/aedes-aegypti-2014/<chart>/` holds re-extracted outputs for all 8 charts plus honest `run_meta.json` declarations. The original `results/` is untouched as the audit-time baseline
- **Per-chart visual fixes** in v2: el-60-b black trend line (per-column RANSAC), el-75 red trend line (per-column red mask), el-80 stem-gated upper-cap detection + categorical x + hatched GC2, el-94 three fit curves (per-column dark-cluster), el-100 three IF curves (per-column color mask + two-pass relaxed blue filter to recover the 24°C undercount on the dashed fit line), el-62 mirrored lower error caps with `mirrored_lower_cap` provenance flag. Visual judgement: 8/8 ✓ against `image.png`
- **Gate state 4/8 → 7/8 PASS** between `results/` and `results-v2/`. Smoke test against `results/` correctly reproduces the audit's four-FAIL set (el-60-b, el-62, el-94, el-100); v2 leaves only el-94 failing because the 27°C-squares-on-solid-curve undercount is the extractor's documented failure-mode #1 and was deferred per the user's "next steps" call. F1 0.898 → 0.883 (above the 0.88 floor stated in `TODOS.md`); the dip is the deliberate trade in el-100 (relaxed blue filter over-counts by +2 markers, in exchange for clearing the `known_undercount` flag)
- **Cross-references**: new page declares `derived_from: Phase-4-Audit-2026-06-18, Methodology-Five-Phase-Workflow, Extractor-graph-data-extraction, Corpus-aedes-aegypti-2014` and `resolvedBy: Phase-4-Audit-2026-06-18` (it operationalises the audit's action items). Updated [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) follow-ups list with what was closed and forward-linked the close-the-loop page in See also. Updated [Extractor-graph-data-extraction](Extractor-graph-data-extraction) with a 'Follow-up pass' paragraph and a See also forward link. Added the new page to [index_figure-recovery-suite](index_figure-recovery-suite) under Audits & analyses
- Honest reporting on the F1 dip: the v2 trade was deliberate (gate-PASS over score-preservation); the page calls this out explicitly so a future reader doesn't read 0.883 as a regression

## [2026-06-18] analysis | Phase-4 audit (workflow): is the methodology actually being run iteratively?
- by: Chris Sweet via claude-code
- Filed [Phase-4-Audit-2026-06-18](Phase-4-Audit-2026-06-18) as a `type: analysis` page in response to the question "Is the re-plot compared to the original for refinement?" — driven by a Workflow that fanned out 8 chart-audit agents (one per chart in `aedes-aegypti-2014`) and synthesized findings. Raw audit JSON persisted at `docs/audits/phase4-audit-2026-06-18.json` in the project repo
- **Headline finding**: methodology is iterative on paper ("Repeat Phase 3 fix → Phase 4 re-plot until the reconstruction matches"), but the current shipped artifacts show it acting as a *one-shot reporting step*. Multiple `run3_meta.json` files self-report defects ("trend line NOT extracted", "Lower error caps NOT extracted", "blue markers on the dashed line classify as dash fragments") and ship anyway. A truly iterative Phase 4 would refuse to terminate while metadata acknowledges a missing series or known undercount
- **Per-chart verdict**: 3 of 8 read as faithful to the original (el-60-a, el-62, el-88); the other 5 (el-60-b, el-75, el-80, el-94, el-100) carry severity-high mismatches — most commonly trend/fit curves declared in ground truth but absent from replot, error bars missing or one-sided, bar x-positions on continuous pixel calibration not snapped to categorical ticks
- **Highest-leverage action**: a Phase-4 gating assertion that refuses to mark a chart done while `run_meta.json` contains `"NOT extracted"`, `"known_undercount"`, or `declared_layer_count != rendered_series_count`. Single check would have force-looped 5 of 8 charts back into Phase 3. Implement as `scoring/phase4_check.py` and run as the last step of every extractor's pipeline. Full action list with 12 ranked items at `TODOS.md` (project root) and in the analysis page's "Open follow-ups" section
- **Cross-references**: page declared `derived_from: Methodology-Five-Phase-Workflow, Extractor-graph-data-extraction, Corpus-aedes-aegypti-2014`. The methodology page is unchanged (the methodology is correct), but [Extractor-graph-data-extraction](Extractor-graph-data-extraction) and the project's `CLAUDE.md` were updated to forward-link to the audit so future sessions discover it on entry
- Added an "Audits & analyses" section to [index_figure-recovery-suite](index_figure-recovery-suite) with the new page as its first entry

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
