# Free-rein extraction trajectory — aedes-aegypti-2014__el-94

## Initial read (metadata + full image)
- chart_type: "Combo", title "Probability of daily survival (p)".
- x axis: "Age of females in days", y axis: "Probability of daily survival (p)".
- Caption: survival probability of Aedes aegypti females at 24, 27, 30 °C plotted vs age.
- Image is 965x660 RGB.

## Visual structure hypothesis (from full image)
Combo chart with SIX layers:
- Scatter 24 °C: filled black circles
- Scatter 27 °C: gray filled squares
- Scatter 30 °C: open diamonds (white fill, black outline)
- Line "p curve for 24°C": DASHED black curve (rising from ~0.935 at x=1)
- Line "p curve for 27°C": SOLID black curve (highest at left, ~0.961 at x=1, flattens ~0.976)
- Line "p curve for 30°C": DOTTED black curve (lowest at left, steepest)
- Legend box on right side (x ~ 850-965) — must exclude from plotting area.

Y axis ticks (European comma decimals): 0,93 0,94 0,95 0,96 0,97 0,98
X axis ticks: 0 10 20 30 40 50

Plan:
1. Find plot frame + tick pixel positions -> calibration.
2. Segment markers by shape/color: black circles, gray squares, open diamonds.
3. Trace the 3 curves (dashed/solid/dotted) by line style along x.
4. Mask out the legend region.

## Calibration (work/03_calib.py) — LOCKED
- X labels 0,10,20,30,40,50 at px centers 56.0,234.8,410.2,587.3,763.8,940.6.
- Y labels 0.98..0.93 at px centers 74.1,176.8,280.6,383.7,486.9,589.7.
- Fit: x_px = 17.677*day + 56.85 (sub-px residuals except x=0 which is -0.85, single-digit centroid).
- Fit: y_px = -10318.29*p + 10185.93 (residuals <0.4px). So 103.18 px per 0.01 in p, 17.68 px per day.
- Legend box to exclude: x_px >= ~815, y_px in [175,470].

## Markers
- CIRCLES (24C, filled black): disk matched-filter (work/08) beats naive CC (needed because
  circles touch the dashed curve & merge in convergence). 30 raw incl. 1 legend dot at x_px=819
  (drop it). Final 29 circles, days 9-37 continuous, y 0.9559 -> 0.9731.
- SQUARES (27C, gray fill ~190-218, darker outline, sit ON the solid curve): hardest centroid
  because the solid line runs through them and circles rise into the band at convergence.
  Final method (work/13): per integer day 14-38, take TOPMOST gray-fill run per column (square is
  top marker) then median. Clean monotonic Y for most; gaps at days 17,22,26,33 (heavy overlap) ->
  interpolate on the smooth curve. ~25 squares days 14-38, y 0.9699 -> 0.9742.
- DIAMONDS (30C, open, white center + thin outline): template match (work/07) gave 10 clean
  days 19-28 (y 0.9639 rising to 0.9695). Hole-fill detection FAILED (thin outlines leak to bg).
  Convergence: verified by eye (z_conv3, z_topdia) diamonds at day29 (566,163), day31 (602,145),
  day32 (619,144) sit on top of circles; day30 hidden behind a circle (omit); beyond day32 markers
  are solid circles only (low-threshold template hits at days 33-36 are FALSE = bright gaps).
  Final 13 diamonds days 19-29,31,32.

## Curves (fitted lines) — left region z_curveleft confirms y-order top->bottom:
  SOLID 27C (highest p ~0.961@x1), DASHED 24C (mid, ~0.935@x1), DOTTED 30C (lowest, steepest).
  Curves are smooth & monotonic, cross near x=33-45 top-right. Tracing next.

## Curve tracing (work/14, work/15)
- 3-track column tracer with marker-region exclusion (disks r=7-8 around every detected
  circle/square/diamond) + legend box excluded. Dark<110, thin runs (<=7px) only.
- SOLID (27C): continuous, traced clean end-to-end day 1->51 (0.9635@d1.9 -> 0.9756@d50).
  Kept as direct trace (PCHIP-interp to integer days).
- DASHED (24C) & DOTTED (30C): intermittent; tracer loses them in the convergence marker cloud.
  Clean segments: dashed day 1-23 + 38-51; dotted day 3-21 + 38-51. They CROSS the solid near
  day 33-37 and re-separate at top-right with order flipped (dotted>dashed>solid).
  Confirmed via right-column scan: legend line-samples at y350-458 correctly excluded.
- Big central gaps (dashed ~d24-37, dotted ~d22-37) filled by fitting exponential-approach model
  p = Pinf - A*exp(-k*day) to the clean segments (scipy curve_fit):
    dashed Pinf=0.9773 A=0.0397 k=0.0797 (rms 0.0013)
    dotted Pinf=0.9808 A=0.0570 k=0.0672 (rms 0.0009)
  overlay_curvefit + overlay_final confirm the model threads both clean segments and the gap
  through where the faint curves run among the markers.

## Final assembly (work/16) -> data.csv, overlay_final.png
- 220 rows: circles(24C)=29 days9-37, squares(27C)=25 days14-38 (4 overlap-gap days 17/22/26/33
  PCHIP-interpolated; day26 raw was contaminated by a lower marker, dropped+interp),
  diamonds(30C)=13 (days19-29,31,32; day30 hidden behind a circle, omitted),
  3 curves x 51 pts each (integer days 1-51). No error bars in chart -> 5-col schema.
- overlay_final: all crosses centered on their markers; curve samples lie on their lines.

## Honest weak spots
1. Dashed/dotted curve mid-gap (day ~22-37) is MODEL-interpolated, not directly measured
   (curves hidden in marker cloud). Values there are smooth-fit estimates, ~+-0.001-0.002 p.
2. Square Y in convergence contaminated by the solid line + rising circles; topmost-run mitigates
   but residual ~+-0.0005. 4 gap days interpolated.
3. Diamond convergence (days 29+): only 3 recovered, centers +-2px; day30 omitted; markers merge
   into circles beyond day32 so any 30C scatter there is unrecoverable and NOT fabricated.
4. Square x reported at integer-day grid (sub-pixel drift ~0.2 day) rather than measured centroid.
