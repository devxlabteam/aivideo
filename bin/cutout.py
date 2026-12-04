#!/usr/bin/env python3
"""Key a high-key subject off its white background and write a cropped RGBA PNG.

For subjects generated with the "cutout" style of cover_image.py. The alpha model
behind `hyperframes remove-background` is the right tool for a person, but it
returns a near-empty alpha, with no error, for an object on a dark plate; this
keys on luminance instead, which needs the subject to have been born on white.

Background is every bright neutral pixel CONNECTED TO THE BORDER. That connection
is the whole point: it keeps the white parts inside the subject — the pages of a
book, the hole in a wrench — which a plain threshold would punch through.

    python3 cutout.py <src.png> <dest.png> [threshold] [tolerance]
"""
import sys
from pathlib import Path

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage

THRESHOLD = 150      # a background pixel is at least this bright in every channel
TOLERANCE = 38       # ...and this close to the measured background colour
FEATHER = 1.2        # px of blur on the alpha edge, to avoid a cut-out-with-scissors look


def cutout(src, dest, threshold=THRESHOLD, tolerance=TOLERANCE):
    rgb = np.asarray(Image.open(src).convert("RGB")).astype(int)
    # Measure the background instead of assuming it is neutral white. A high-key
    # plate out of SDXL is usually a warm cream, and testing for grey rejects it
    # by a couple of points, which silently keys the whole frame as subject.
    edges = np.concatenate([rgb[0], rgb[-1], rgb[:, 0], rgb[:, -1]])
    paper = np.median(edges, axis=0)
    bright = rgb.min(axis=2) > threshold
    close = np.abs(rgb - paper).max(axis=2) < tolerance
    candidate = bright & close

    labels, count = ndimage.label(candidate)
    border = set(labels[0]) | set(labels[-1]) | set(labels[:, 0]) | set(labels[:, -1])
    border.discard(0)
    background = np.isin(labels, list(border))

    solid = ndimage.binary_closing(~background, structure=np.ones((5, 5)))
    alpha = Image.fromarray((solid * 255).astype(np.uint8)).filter(ImageFilter.GaussianBlur(FEATHER))

    out = Image.open(src).convert("RGBA")
    out.putalpha(alpha)
    box = out.getbbox()
    out = out.crop(box)
    Path(dest).parent.mkdir(parents=True, exist_ok=True)
    out.save(dest)
    w, h = out.size
    covered = 100 * solid.sum() / solid.size
    print(f"{dest}: {w}x{h} · fondo medido RGB {paper.astype(int)} · "
          f"el sujeto ocupa {covered:.0f}% del cuadro original")
    return covered


if __name__ == "__main__":
    if len(sys.argv) < 3:
        sys.exit(__doc__)
    filled = cutout(sys.argv[1], sys.argv[2],
                    int(sys.argv[3]) if len(sys.argv) > 3 else THRESHOLD,
                    int(sys.argv[4]) if len(sys.argv) > 4 else TOLERANCE)
    if filled > 92:
        print("  AVISO: casi todo el cuadro quedo opaco, el fondo no era blanco o el umbral es muy alto")
