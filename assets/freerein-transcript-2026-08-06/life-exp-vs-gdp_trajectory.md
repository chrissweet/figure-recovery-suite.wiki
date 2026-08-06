# Free-rein extraction trajectory

Chart: Life expectancy vs GDP per capita, 2022 (Our World in Data)

## Initial read of inputs
- metadata: chart_type = "scatter, log x, marker size by population". x_scale log10, y linear.
  x-axis title GDP per capita ($), y-axis Life expectancy (years). n_gt_rows = 165.
  Series column is "Country". Marker SIZE = population, COLOR = continent.
- Visual: classic OWID scatter. Log-x from ~$1,000 to $100,000. Y from 20 to 80 years.
  Many small dots + a handful of large bubbles (China, India, US, Japan, Indonesia, Nigeria...).
  Colors encode continent (legend: N America salmon, S America dark red, Africa purple/magenta,
  Europe blue-purple, Asia teal, Oceania light teal).

## Hypotheses / plan
- This is a bubble scatter with ~165 points, MANY overlapping small dots, plus big bubbles.
- Extracting all 165 is very hard because of overlap. Strategy:
  1. Calibrate axes by finding gridlines / tick label pixel positions.
  2. Detect colored blobs (non-gray, non-white) via color segmentation.
  3. For each blob, find centroid -> pixel -> data. Big bubbles: use centroid.
  4. De-overlap where possible; accept that dense clusters will merge.
- The x-axis is log10: calibrate in log space using tick labels 1000,2000,5000,10000,20000,50000,100000.

## Calibration (LOCKED)
Detected gridlines via gray-pixel column/row sums (gray = R~G~B, 180<val<240).
- Vertical gridlines px: 130, 211.5, 319, 400.5, 482, 589.5, 671 = $1k,2k,5k,10k,20k,50k,100k.
  Log fit: px = 270.482*log10(gdp) - 681.428. Residuals < 0.1px. Excellent, confirms log-x.
  Inverse: gdp = 10^((px + 681.428)/270.482).
- Horizontal gridlines px: 151.5,203,255,307,359,411,463 = 80,70,60,50,40,30,20 yr.
  Linear fit: life = -0.19250567*py + 109.1129925. Residuals < 0.05 yr.
- Image is 850x600. Plot area approx x[130..710], y[140..465]. Legend at x>720.

## Legend swatch colors (continent anchors), sampled at x~740:
- (160,89,97) rose/red; (181,119,176) magenta/purple; (112,136,176) blue;
  (51,157,152) teal; (96,187,200) light cyan. (salmon N.America swatch near top.)
- NOTE: country LABELS are colored text inside plot -> confound for blob detection.
  Series identity not required per-country; will emit series="Country". Colors used only
  to help detect/separate markers.

## Detection pipeline (iterated)
Saturation mask: HSV S>0.20 & V>0.28 within plot box x[128..715],y[138..466].
- Raw connected components = 319 -> hopelessly conflates markers with COLORED COUNTRY LABELS
  (China/India/Nigeria labels are colored text matching continent color; cannot separate by color).
- KEY MOVE: erode with 3x3 ellipse. Text strokes are ~2px wide and vanish under erosion;
  filled marker disks (>=4px) survive. Zoom check (work/z_left.png): seeds land on dots,
  NOT on 'North Korea'/'Malawi'/'Ethiopia'/'Kenya'/'Mali' letters. Text removal confirmed clean.
- Erode+CC gave 111 seeds. Switched to morphological OPEN (erode->dilate, text-free full-size
  markers) + L2 distance transform + local-maxima peak finding to split touching dots.
  - size=5 maxfilter, dist>=1.2, 4px min-sep: 120 peaks (work/peaks.png).
  - Zoom top-right band (work/z_topband.png) showed ~5 distinct small dots suppressed by the
    4px min-sep in the dense Europe/Asia cluster.
  - Relaxed: size=3 maxfilter, dist>=1.0, min-sep 3px for small (d<3) / 4px for big (d>=3)
    blobs so big single-country bubbles (China/US/India) still yield ONE center: 132 peaks.
- Verified full overlay on BRIGHT image (work/FINAL_overlay.png): crosses sit on markers,
  no crosses on label text, big bubbles get one center each.

## Result
- 132 points written to data.csv. Calibration: gdp=10^((px+681.428)/270.482), life=-0.19251*py+109.113.
- Data ranges: GDP $1000..$103,480 ; life 54.1..82.4 yr. Ground truth n=165 (from metadata).

## Honest weaknesses
- Recall ~132/165 (~80%). The missing ~33 are structurally unrecoverable from the PNG:
  (a) small dots fully OCCLUDED beneath big population bubbles (China/India/US/Indonesia/Nigeria);
  (b) the dense diagonal band $15k-50k / 76-82yr where many high-income countries pile up and
      merge into indistinguishable overlaps;
  (c) a few faint/tiny markers below the saturation threshold.
- Overlapping bubbles are the main error source. A big bubble = one country (correct as one point),
  but any dot hidden under it is lost, and same-size touching dots in clusters may merge to one peak
  or, conversely, a slightly relaxed min-sep could over-split (guarded, but not perfect).
- x/y of each detected point is the blob CENTROID/distance-peak; for isolated dots this is accurate
  (calibration residuals <0.1px / <0.05yr), but for centroids pulled by an overlapping neighbor the
  position can drift a few px (~a few % in GDP, <1 yr in life).
- No per-country identity assigned; series='Country' for all rows (identity not required, and only
  ~25 countries are labeled anyway).
- Crops/zooms used: 6 (xaxis, yaxis, mask_vis, z_left, z_bigcluster, z_topband x2, top-band recheck).
  Code runs: ~9.
