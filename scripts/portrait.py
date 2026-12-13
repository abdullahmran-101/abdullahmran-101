#!/usr/bin/env python3
"""ASCII portrait. If ./portrait.jpg|png exists it is converted; otherwise a shaded head-and-shoulders silhouette is drawn."""
import math, random
from pathlib import Path
import numpy as np
from PIL import Image, ImageOps
ROOT = Path(__file__).resolve().parent.parent
RAMP = " .:-=+*#%@"
COLS, ROWS = 50, 33

def from_photo(p):
    from PIL import ImageFilter
    im = ImageOps.grayscale(Image.open(p))
    w, h = im.size
    im = im.crop((int(w * .03), 0, int(w * .97), int(h * .9)))
    im = im.resize((COLS * 6, ROWS * 6), Image.LANCZOS)
    im = im.filter(ImageFilter.UnsharpMask(radius=5, percent=260, threshold=1))
    im = im.resize((COLS, ROWS), Image.BOX)
    lum = np.asarray(im, dtype=float) / 255
    mask = lum < 0.88
    ink = 1 - lum
    lo, hi = np.percentile(ink[mask], 5), np.percentile(ink[mask], 99)
    d = np.clip((ink - lo) / (hi - lo), 0, 1) ** 0.7
    return np.where(mask, np.maximum(d, .22), 0)

def silhouette():
    random.seed(7)
    a = np.zeros((ROWS, COLS))
    for r in range(ROWS):
        for c in range(COLS):
            x, y = c + .5, (r + .5) * 2           # square-ish units
            v, inside = 0, False
            # head
            hx, hy, rx, ry = COLS / 2, 22, 10.5, 14
            d = ((x - hx) / rx) ** 2 + ((y - hy) / ry) ** 2
            if d < 1:
                inside = True; z = math.sqrt(1 - d); nx, ny = (x - hx) / rx, (y - hy) / ry
                v = max(0, -.5 * nx - .55 * ny + .75 * z) 
            # neck
            elif abs(x - hx) < 5 and 34 <= y <= 48:
                inside = True; v = .25 + .15 * (1 - abs(x - hx) / 5)
            # shoulders
            sd = ((x - hx) / 38) ** 2 + ((y - 74) / 30) ** 2
            if sd < 1 and y > 42 and not (d < 1):
                inside = True; z = math.sqrt(1 - sd); v = max(0, -.35 * (x - hx) / 38 - .5 * (y - 74) / 30 + .6 * z) * .8
            if inside: a[r, c] = min(1, max(.06, v + random.uniform(-.06, .06)))
    return a

def ascii_rows():
    for ext in ("jpg", "jpeg", "png"):
        p = ROOT / f"portrait.{ext}"
        if p.exists(): a = from_photo(p); break
    else: a = silhouette()
    return ["".join(RAMP[int(v * (len(RAMP) - 1))] for v in row).rstrip() for row in a]

if __name__ == "__main__": print("\n".join(ascii_rows()))
