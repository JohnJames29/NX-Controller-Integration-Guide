# SPDX-License-Identifier: BSD-3-Clause
"""Transparent cutout of a dark object photographed on seamless white (Pillow + NumPy only).

Background = near-white pixels connected to the image border (flood fill). Edge pixels within `band` px of the
boundary get alpha = (255 - I) / (255 - F), with F a local foreground estimate, and are un-premultiplied so no white
fringe remains. Interior pixels keep alpha 255, so light details inside the object (labels, highlights) survive.

Usage: python tools/cutout_white.py in.jpg out.png [--thresh 238] [--band 3]
"""
import argparse

import numpy as np
from PIL import Image, ImageDraw, ImageFilter


def _morph(im, flt, n):
    for _ in range(n):
        im = im.filter(flt(3))
    return im


def cutout(src, thresh=238, band=3):
    """Return an RGBA cutout of the PIL image `src`."""
    img = np.asarray(src.convert("RGB")).astype(np.float32)
    h, w, _ = img.shape
    light = Image.fromarray(((img.min(axis=2) >= thresh) * 255).astype(np.uint8), "L")
    # A 1 px light frame lets one flood fill reach every border-connected light region.
    pad = Image.new("L", (w + 2, h + 2), 255)
    pad.paste(light, (1, 1))
    ImageDraw.floodfill(pad, (0, 0), 128)
    bg = np.asarray(pad)[1:-1, 1:-1] == 128
    fg = ~bg
    fg_img = Image.fromarray((fg * 255).astype(np.uint8), "L")
    inner = np.asarray(_morph(fg_img, ImageFilter.MinFilter, band)) > 0
    outer = np.asarray(_morph(fg_img, ImageFilter.MaxFilter, band)) > 0
    edge = outer & ~inner

    r = band + 4
    den = np.asarray(Image.fromarray((inner * 255).astype(np.uint8), "L").filter(ImageFilter.BoxBlur(r)))
    den = den.astype(np.float32)[..., None] / 255
    num = np.stack([np.asarray(Image.fromarray((img[..., c] * inner).astype(np.uint8)).filter(ImageFilter.BoxBlur(r)))
                    for c in range(3)], -1).astype(np.float32)
    fore = np.where(den > 0.02, num / np.maximum(den, 0.02), 60.0)

    white = 255.0
    est = ((white - img) / np.maximum(white - fore, 8.0)).mean(axis=2)
    alpha = np.where(fg, 1.0, 0.0)
    alpha = np.where(edge, np.clip(est, 0, 1), alpha)
    alpha = np.where(inner, 1.0, alpha)
    rgb = np.clip((img - (1 - alpha[..., None]) * white) / np.maximum(alpha, 1e-3)[..., None], 0, 255)
    rgb = np.where(alpha[..., None] > 0, rgb, 0)
    return Image.fromarray(np.dstack([rgb, alpha * 255]).round().astype(np.uint8), "RGBA")


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("src")
    ap.add_argument("dst")
    ap.add_argument("--thresh", type=int, default=238, help="min channel value counted as background white")
    ap.add_argument("--band", type=int, default=3, help="edge band width in px for soft alpha")
    a = ap.parse_args()
    im = cutout(Image.open(a.src), a.thresh, a.band)
    bbox = im.getchannel("A").point(lambda v: 255 if v >= 8 else 0).getbbox()
    im.save(a.dst, optimize=True)
    print(a.dst, im.size, "visible bbox", bbox)


if __name__ == "__main__":
    main()
