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

## Reference / Meta
- [SCHEMA figure-recovery-suite](SCHEMA_figure-recovery-suite) — Wiki conventions: page format, frontmatter, naming, cross-referencing, edges-as-interface-operations, inline body annotations (Variant 1), log entry attribution, and the ingest / query / lint operations
- [Edge Types](Edge-Types) — Canonical 16-predicate vocabulary for typed edges (`extends`, `supports`, `criticizes`, `partOf`, `dependsOn`, `defines`, `resolvedBy`, `incorporatedInto`, `outOfScopeFor`, `precedes`, `feedsInto`, `concept`, `related`, `mentions`, `source`, `up`). Anchor target for inline `[*predicate*](Edge-Types#predicate)` carrier links

<!-- Add pages here as the wiki grows -->
