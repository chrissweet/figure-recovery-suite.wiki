#!/usr/bin/env python3
"""Reconstruct a free-rein extraction's ATTENTION MAP from the zoom crops the
agent saved to its work/ dir.

Idea: in a free-rein run the agent saves magnified crops (z_*, zoom_*, crop_*,
scatter_*) exactly at the regions it needed to look closely at. Those crops ARE
the attention regions. We locate each crop back onto the full chart via
multi-scale template matching (crops are integer-ish upscales of a sub-rectangle),
then render:

  <tag>_boxes.png   — every located region as a numbered rectangle, colored by
                      phase (calibrate/structure=blue, bulk survey=green,
                      ambiguity zoom=red)
  <tag>_heatmap.png — the same rectangles accumulated + Gaussian-blurred into a
                      JET heatmap over the grayscale chart: where attention
                      concentrated.

Caveat: post-hoc and lower-bound — it only sees crops the agent chose to write to
disk, and crops annotated before saving match at lower confidence (kept above a
0.45 floor, which is loose; tighten for a cleaner map).

Usage:
  python3 attention_map.py <image.png> <work_dir> <out_dir> <tag>
"""
import cv2, numpy as np, os, glob, sys

CROP_PAT = ("z_", "zoom_", "crop_", "scatter_")


def locate(img, c):
    """Best multi-scale template-match of crop c in img -> (score, loc, w, h)."""
    H, W = img.shape[:2]; best = None
    for s in np.linspace(0.15, 1.0, 52):
        cw = max(1, int(c.shape[1] * s)); ch = max(1, int(c.shape[0] * s))
        if cw >= W or ch >= H or cw < 8 or ch < 8:
            continue
        rc = cv2.resize(c, (cw, ch), interpolation=cv2.INTER_AREA)
        r = cv2.matchTemplate(img, rc, cv2.TM_CCOEFF_NORMED)
        _, mx, _, loc = cv2.minMaxLoc(r)
        if best is None or mx > best[0]:
            best = (mx, loc, cw, ch)
    return best


def phase(n):
    if any(k in n for k in ("xaxis", "yaxis", "legend")):
        return ("calibrate/structure", (230, 150, 40))   # blue
    if n.startswith("scatter_") or "curveleft" in n:
        return ("bulk survey", (70, 180, 70))            # green
    return ("ambiguity zoom", (40, 60, 230))             # red


def build(image_path, work_dir, out_dir, tag, floor=0.45):
    img = cv2.imread(image_path); H, W = img.shape[:2]
    os.makedirs(out_dir, exist_ok=True)
    boxes = []
    for f in sorted(glob.glob(os.path.join(work_dir, "*.png"))):
        n = os.path.basename(f)
        if not n.startswith(CROP_PAT):
            continue
        b = locate(img, cv2.imread(f))
        if b and b[0] > floor:
            mx, loc, cw, ch = b
            boxes.append((n, mx, loc[0], loc[1], loc[0] + cw, loc[1] + ch))

    # heatmap
    acc = np.zeros((H, W), np.float32)
    for _, _, x0, y0, x1, y1 in boxes:
        acc[y0:y1, x0:x1] += 1.0
    if acc.max() > 0:
        hm = cv2.GaussianBlur(acc, (0, 0), sigmaX=W * 0.02)
        hm = (hm / hm.max() * 255).astype(np.uint8)
        hmc = cv2.applyColorMap(hm, cv2.COLORMAP_JET)
        g = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
        cv2.imwrite(os.path.join(out_dir, f"{tag}_heatmap.png"),
                    cv2.addWeighted(g, 0.55, hmc, 0.45, 0))

    # numbered box map
    canvas = cv2.cvtColor(cv2.cvtColor(img, cv2.COLOR_BGR2GRAY), cv2.COLOR_GRAY2BGR)
    canvas = cv2.addWeighted(canvas, 0.6, np.full_like(canvas, 255), 0.4, 0)
    for i, (n, mx, x0, y0, x1, y1) in enumerate(boxes, 1):
        _, col = phase(n)
        cv2.rectangle(canvas, (x0, y0), (x1, y1), col, 2)
        cv2.putText(canvas, str(i), (x0 + 3, y0 + 18),
                    cv2.FONT_HERSHEY_SIMPLEX, 0.6, col, 2)
    cv2.imwrite(os.path.join(out_dir, f"{tag}_boxes.png"), canvas)
    return boxes


if __name__ == "__main__":
    image_path, work_dir, out_dir, tag = sys.argv[1:5]
    bx = build(image_path, work_dir, out_dir, tag)
    print(f"{tag}: {len(bx)} attention regions located")
    for i, (n, mx, x0, y0, x1, y1) in enumerate(bx, 1):
        print(f"  {i:2d}. {n:20s} {phase(n)[0]:20s} m={mx:.2f} ({x0},{y0})-({x1},{y1})")
