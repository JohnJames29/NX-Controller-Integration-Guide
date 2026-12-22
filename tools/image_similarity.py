# SPDX-License-Identifier: BSD-3-Clause
"""Similarity measurements between two cut-out controller images, for provenance reviews.

These numbers describe how alike two pictures are. They are evidence for a human reviewer, **not a legal test** of
copying or derivation: two honest photographs of the same product from the same angle also score high.

Measurements (each image cropped to its visible box and scaled uniformly to the same width, no distortion):
* `aspect_ratio_a/b`: visible-box width / height;
* `silhouette_iou`: overlap of the two alpha masks (intersection / union), boxes aligned at their centres;
* `grey_ncc`: normalised cross-correlation of luminance where both are opaque (1 = identical shading);
* `edge_ncc`: the same on gradient magnitude (structure: outlines, button rims, printed lines);
* `dhash_distance`: Hamming distance of 64-bit difference hashes (0 = same at thumbnail scale, ~32 = unrelated);
* `layout_rms_pct` (if landmarks are given): RMS distance between the two images' control layouts after the best
  similarity transform, as % of the left-stick-to-A span. 0 = the same geometry.

Usage: python tools/image_similarity.py a.png b.png [--landmarks-a A.json:View --landmarks-b B.json:View]
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import photo_fit as pf  # noqa: E402

WIDTH = 640


def normalise(im, width=WIDTH):
    im = im.convert('RGBA')
    im = im.crop(im.getchannel('A').point(lambda v: 255 if v >= 128 else 0).getbbox())
    h = max(1, round(im.height * width / im.width))
    return im.resize((width, h), Image.LANCZOS)


def _pad_to(a, h):
    out = np.zeros((h,) + a.shape[1:], a.dtype)
    top = (h - a.shape[0]) // 2
    out[top:top + a.shape[0]] = a
    return out


def _ncc(x, y):
    x, y = x - x.mean(), y - y.mean()
    d = math.sqrt(float((x * x).sum() * (y * y).sum()))
    return float((x * y).sum() / d) if d else 0.0


def _grad(lum):
    gx = np.zeros_like(lum)
    gy = np.zeros_like(lum)
    gx[:, 1:-1] = lum[:, 2:] - lum[:, :-2]
    gy[1:-1] = lum[2:] - lum[:-2]
    return np.hypot(gx, gy)


def dhash(im, size=8):
    g = im.convert('RGBA')
    bg = Image.new('RGBA', g.size, (255, 255, 255, 255))
    bg.alpha_composite(g)
    a = np.asarray(bg.convert('L').resize((size + 1, size), Image.LANCZOS), np.float32)
    return (a[:, 1:] > a[:, :-1]).flatten()


def layout_rms_pct(la, lb):
    names = [n for n in la if n in lb]
    if len(names) < 3:
        return None
    m = pf.fit_similarity([la[n] for n in names], [lb[n] for n in names], [1.0] * len(names))
    got = pf.apply(m, [la[n] for n in names])
    err = np.sqrt(((got - np.asarray([lb[n] for n in names], float)) ** 2).sum(1))
    span = math.dist(lb['LS'], lb['A']) if 'LS' in lb and 'A' in lb else 1.0
    return round(float(np.sqrt((err ** 2).mean()) / span * 100), 2)


def compare(a, b, la=None, lb=None):
    na, nb = normalise(a), normalise(b)
    h = max(na.height, nb.height)
    A, B = _pad_to(np.asarray(na).astype(np.float32), h), _pad_to(np.asarray(nb).astype(np.float32), h)
    ma, mb = A[..., 3] >= 128, B[..., 3] >= 128
    both = (A[..., 3] > 200) & (B[..., 3] > 200)
    lum_a, lum_b = A[..., :3] @ np.float32([.299, .587, .114]), B[..., :3] @ np.float32([.299, .587, .114])
    ea, eb = _grad(lum_a), _grad(lum_b)
    inner = np.zeros_like(both)
    inner[2:-2, 2:-2] = both[2:-2, 2:-2]
    res = {'aspect_ratio_a': round(na.width / na.height, 3), 'aspect_ratio_b': round(nb.width / nb.height, 3),
           'silhouette_iou': round(float((ma & mb).sum() / max(1, (ma | mb).sum())), 3),
           'grey_ncc': round(_ncc(lum_a[both], lum_b[both]), 3),
           'edge_ncc': round(_ncc(ea[inner], eb[inner]), 3),
           'dhash_distance': int((dhash(a) != dhash(b)).sum())}
    if la and lb:
        res['layout_rms_pct'] = layout_rms_pct(la, lb)
    return res


def _landmarks(spec):
    if not spec:
        return None
    path, view = spec.rsplit(':', 1)
    return json.load(open(path, encoding='utf-8'))['views'][view]['controls']


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('a')
    ap.add_argument('b')
    ap.add_argument('--rotate-b', type=int, default=0, help='rotate b by this many degrees first (90 steps)')
    ap.add_argument('--landmarks-a')
    ap.add_argument('--landmarks-b')
    a = ap.parse_args(argv)
    b = Image.open(a.b)
    if a.rotate_b:
        b = b.rotate(a.rotate_b, expand=True)
    print(json.dumps(compare(Image.open(a.a), b, _landmarks(a.landmarks_a), _landmarks(a.landmarks_b))))


if __name__ == '__main__':
    main()
