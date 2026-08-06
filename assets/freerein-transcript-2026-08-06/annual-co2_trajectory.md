# Trajectory: owid-r6-1 annual CO2 emissions per country

Free-rein extraction. Inputs: image.png (850x600 RGBA), metadata.json.

## Initial read (metadata + eyeball)

- Title: "Annual CO2 emissions". Subtitle: CO2 from fossil fuels and industry.
- chart_type: multi-series line, time series, large dynamic range.
- 7 series (from metadata + legend): Brazil, China, France, Germany, India, United Kingdom, United States.
- Y axis title: "Annual CO2 emissions", unit t. Ticks visible: 0 t, 2, 4, 6, 8, 10, 12 billion t.
- X axis: Year. Ticks visible: 1750, 1800, 1850, 1900, 1950, 2000, 2024.
- Legend is at line endpoints on the right (OWID style), not a separate box.
- Eyeballed colors/positions at the right endpoint:
  - China = dark navy blue, top (~12B, still rising steeply).
  - United States = brown/tan (~5B end, peak ~6B near 2005-2007).
  - India = dark red/maroon (~3B end, rising).
  - Germany = red/orange (~0.7B).
  - Brazil = gray (~0.5B).
  - United Kingdom = purple (~0.3B).
  - France = green (~0.3B).
- n_gt_rows = 1393 (hidden; just context that data is dense).

## Plan
1. Find plot frame pixels + tick pixels for calibration (read tick label positions).
2. Identify each series color precisely by sampling near the labeled endpoints.
3. Trace each color across x, convert px->data. Y axis is linear (not log) despite large dynamic range.
4. Write data.csv.

## Calibration (final)
- Y: value_tonnes = -2.79302e7 * row_px + 1.48479e10. From gridlines rows [102,173.5,245,317,388.5,460,531.5] = [12,10,8,6,4,2,0] billion t. Residuals < 6e6 t.
- X: year = 0.434783 * col_px + 1714.57. From interior ticks 1800..2000 at cols [196.5,311.5,426.5,541.5,656.5] (perfect linear fit). Data spans col 81.5 (1750) to 711.7 (2024).
- NOTE: outer x labels 1750 & 2024 are shifted inward (~16px) to avoid clipping; I used ONLY interior ticks for the fit. This was a self-correction: naive use of all 7 label centers gave inconsistent spacing (99px for 1750->1800 vs 115px elsewhere).

## Series core colors (sampled from line cores at cols 680/695/705, well-separated region)
- China          (0,41,91)   navy
- United States  (156,113,63) tan/brown
- India          (136,48,57)  maroon
- Germany        (178,55,12)  vermilion/orange-red
- Brazil         (109,62,145) purple
- United Kingdom (76,106,156) steel blue
- France         (44,132,101) green
Confirmed each against its legend-label text hue (labels colored to match lines).
China vs UK both blue but well separated (navy vs steel). India/Germany/US all warm but separable in RGB (India b=57, Germany b=12, US high green).

## Tracer plan
Per pixel column (cols 82..712), classify each non-gray non-white pixel to nearest reference color within distance threshold; per series take median row of matched pixels; convert to data. Weak spots anticipated: 1750-1950 where US/India/Germany/Brazil/UK/France are crammed in 0-1B band and cross.

## Tracer iterations (self-corrections)
- v1 (nearest-color + core<30): BUG - "United Kingdom" reported max 12.25B, end 12.25B. It stole China's top line. Root cause: China's anti-aliased edge against white is a light steel-blue (e.g. [95,121,152]) genuinely ~25 units from UK's true colour (76,106,156) and only ~138 from navy. Pure nearest-colour cannot separate them. Also US end was wrong (0.58B).
- v2: added rule "accepted cluster must contain a core pixel dist<30". Fixed US end (->4.90B) but UK still 12.25B because some China-edge pixels are within 30 of UK.
- v3: trace China first (tight navy dist<20), blacklist rows within +-4 of China core for all other series. UK dropped to max 2.45B but 3 residual spikes at 1972/1980/1988 = China's own values those years (China core dist was 22 in those steep columns, just above the 20 blacklist cutoff, so China was "missed" and its edge leaked to UK).
- v4: loosened China blacklist to dist<32. UK max -> 1.50B, one spike left at 1980.
- v5 (final): China detected in only 159 of ~366 columns (steep+thin line). Built a CONTINUOUS interpolated China row-profile (Pass 0) and added the interpolated China position to the per-column blacklist. UK max -> 0.66B (the correct historical UK peak ~1971), end 0.30B. All spikes gone.

## Verification
Overlaid all extracted points on the original (work/overlay.png): every trace sits on its line. China(red) hugs navy to 12.3B; US(magenta) peaks ~6B ~2005; India(green) rises to ~3.2B; Germany(black) plateau ~1.1B late-1970s; UK(orange)/Brazil(cyan)/France(pink) in the 0-0.7B band. Zoom crops of the 0-1B band (work/zoom_bottom.png, work/zoom_early.png) confirm UK is the earliest/dominant line pre-1900 (historically correct) and low series are followed through crossings.

## Final output
data.csv: 894 rows, annual binning (median of ~2 samples/yr), negatives clipped to 0.
Per-series point counts / year spans:
  Brazil 61 (1936-2022), China 77 (1940-2024), France 111 (1870-2020),
  Germany 111 (1880-2023), India 120 (1858-2024), UK 198 (1778-2023), US 216 (1800-2023).
Endpoint sanity vs known real values: China 12.28B, US 4.90B, India 3.17B, Germany 0.58B,
  Brazil 0.46B, UK 0.30B, France 0.27B -- all match real-world 2023/24 CO2 magnitudes.

## Weak spots (honest)
- China start: detected only from ~1940. Real OWID China series starts ~1899, but 1899-1939 values (<0.1B) sit in the crammed baseline band below the saturation threshold and could not be reliably separated. China early history is under-sampled.
- 0-1B baseline band 1900-1960 (WWII dip ~1945): UK/Germany/US/Brazil/France cross and merge; per-column classification is least reliable here, some local row error where lines touch.
- China vs UK separation drove 4 tracer iterations; resolved via interpolated-China blacklist but this is the structurally weakest colour pair (navy edge == steel-blue).
- Sub-year resolution impossible: 2.3 px/year, so annual is the finest honest sampling.
