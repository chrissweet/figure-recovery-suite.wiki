# Trajectory — synthetic-r4-1 / 03-grouped-bar-errbars

## Task
Free-rein extraction of a grouped bar chart WITH error bars.
- 5 groups (Q1..Q5), 3 series each (Baseline #1f77b4 blue, Tuned #ff7f0e orange, Tuned+JIT #2ca02c green).
- Need bar top value + upper/lower error cap per bar = 15 bars.
- Output columns: layer_idx,layer_type,series,x,y,y_lo,y_hi

## Initial read of metadata (context only, not GT)
- y axis title Throughput (kops/s), x axis Benchmark window.
- Colors known from legend: blue/orange/green.
- capsize ~4px per metadata note.

## Frame + calibration (script 02, 03)
- Plot spines: left x=71, right x=785, top y=37, bottom y=392 (all frac~1.0 dark).
- Y tick rows (dark marks left of spine): 70,134,198,263,327,392.
- 6 ticks map to labels 100,80,60,40,20,0 (top->bottom). Spacing ~64.4px/20 units, consistent.
- Baseline y=392 -> value 0. Calibration via least-squares fit row->value below.

## Bar segmentation (scripts 04,06,08)
- Color masks tol=40 (sum abs diff) for blue/orange/green.
- PITFALL: legend swatches (x84-110, y52-102) merged with Q1 Baseline bar -> bogus top=52 val=105.
  Fix: blank legend band x[80-115] y[45-110] before segmenting. Also require fill near baseline (row385-391) to reject stray swatches.
- Result: 15 bars, clean. Bar width ~33px. Group spacing ~137px.
- Group centers (Tuned cx): Q1=154 Q2=291 Q3=428 Q4=564.5 Q5=701.
- Series offsets in px: Baseline=-34, Tuned=0, JIT=+34.5 -> matches data offsets -0.25/0/+0.25 (137px=1.0).
- Bar tops (val): Baseline 41.8/44.6/48.7/50.8/53.6; Tuned 57.7/62.6/66.7/69.8/73.8; JIT 70.7/77.8/81.6/84.7/88.7.

## Plan
1. Find plot axes pixel frame by detecting gridlines / tick labels.
2. Calibrate y: read y tick labels 0,20,40,60,80,100 pixel rows.
3. Segment bars by color, find each bar column span + top row.
4. Find error caps: horizontal strokes (short ~4px black) above/below bar tops within each bar's column.
5. Convert to data coords.

## Error-cap detection (scripts 09-12)
- Zoomed Q1 Baseline (crop_q1_baseline.png): confirmed T-caps. Upper cap in white bg above bar top; whisker (1px) down; bar-top edge (full width ~33px, black); lower cap (~11-13px wide) INSIDE the colored bar.
- Cap width ~11-13px (capsize=4). Whisker=1px, bar-top edge=~33px. So caps = dark horizontal run width in [6,20]; bar edge excluded as >25 (use half-window 22 -> window 44 wide).
- PITFALL: first pass used dark=gray<90. Green fill (44,160,44) has mean 82.7 < 90, so the whole green bar read as "dark" and green LOWER caps vanished (ncaps=1 for all 5 JIT bars).
  Fix: threshold gray<70. Darkest fill is green(82.7), all fills >70, black caps (~0-50) separate cleanly. Verified script 11: green Q1 lower cap span 11-13 at row ~181.
- Re-run (script 12): all 15 bars ncaps=2. Every bar value falls between its y_lo and y_hi. Errors mildly asymmetric (e.g. JIT Q1 +4.35/-5.28).

## X calibration
- Group spacing 137px = 1.0 data unit. Tuned(middle) bars ARE group centers: Q1..Q5 px 154,291,428,564.5,701.
- Series pixel offsets Baseline -34, Tuned 0, JIT +34.5 => data offsets -0.25/0/+0.25 (match metadata). x = group_index(0..4) + offset.

## Verification (script 14, overlay.png)
- Overlaid magenta bar-top lines + red upper-cap + blue lower-cap markers on original.
- Red upper-cap markers land exactly on drawn error caps; magenta on bar tops. Extraction visually correct.

## Final output
- data.csv: 15 rows, columns layer_idx,layer_type,series,x,y,y_lo,y_hi. layer_type=Bar Chart.
- layer_idx 0/1/2 = Baseline/Tuned/JIT.

## Honest weaknesses
- Bar tops taken at topmost colored fill row; matplotlib bar edge line (~1-2px, edgecolor) sits just above fill, so values may read ~0.3 units low (sub-pixel). y-fit residual tiny (row392->-0.10 vs 0).
- Cap centers are cluster means of a 2-3px-thick stroke; +-1px => +-0.3 units.
- x values assigned from nominal group offsets, not per-bar pixel centroids (pixel centroids agreed to <0.01, so nominal is cleaner).
- Counts: 6 zoom/analysis crops+probes, ~9 code runs (scripts 01-14).

