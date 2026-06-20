---
type: index
---

# figure-recovery-suite

Welcome to the project wiki. This is an LLM-maintained knowledge base that grows as the project evolves.

## Navigation

- **[Index](index_figure-recovery-suite)** — Full catalog of all wiki pages
- **[Log](log_figure-recovery-suite)** — Chronological record of wiki updates

## Categories

**Methodology**
- [Methodology Five-Phase Workflow](Methodology-Five-Phase-Workflow) — image → calibrate → extract → re-plot → deliver, with close-the-loop validation as the definition of "done"
- [Scoring Rubric](Scoring-Rubric) — TP/FN/FP matching with per-axis tolerances; corpus aggregates (Precision / Recall / F1 / Jaccard)
- [Calibration Schema v1.0](Calibration-Schema-v1) — JSON format every extractor emits; offset + ratios + closed-form formula + worked example

**Corpora**
- [Corpus aedes-aegypti-2014](Corpus-aedes-aegypti-2014) — 8 charts, 251 GT points; surfaces 3 documented failure modes

**Extractors**
- [Extractor graph-data-extraction](Extractor-graph-data-extraction) — pure-vision Claude Code skill; F1 = 0.90 on aedes-aegypti-2014

**Reports**
- [Report aedes-2014 eval-r3](Report-aedes-2014-eval-r3) — pass-3 per-chart scoring report for graph-data-extraction on aedes-aegypti-2014
- [Report aedes-2014 full report](Report-aedes-2014-full-report) — adds iteration history (Pass 1 / v1→v2 / Pass 2 / v2→v3 / Pass 3) and methodology summary

**Decisions**
- [Decision: Test-Harness Principles 2026-06-20](Decision-Test-Harness-Principles-2026-06-20) — objective is accuracy + recall of extracted data; replot-similarity is a diagnostic; GT format is irrelevant to extraction (rationalise pre-scoring or skip + flag); GT must never feed back into extraction
- [Decision: Pixel-Frame Verification 2026-06-18](Decision-Pixel-Frame-Verification-2026-06-18) — Phase 4's check moves from side-by-side replot to per-element pixel-frame overlay on `image.png`

## Getting Started

Ask your LLM to ingest key project documents:

> "Read the README and any key docs, then build out the wiki with concept pages, entity pages, and cross-references."

See [SCHEMA](SCHEMA_figure-recovery-suite) for wiki conventions and maintenance workflows.
