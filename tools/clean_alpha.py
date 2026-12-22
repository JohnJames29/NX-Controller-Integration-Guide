# SPDX-License-Identifier: BSD-3-Clause
"""Clean the transparency of a cut-out controller image without touching its pixels' look or size.

Steps (each reported):
1. **Stray islands**: opaque components that are not the controller (smaller than `--min-island` of the largest
   component) are made fully transparent.
2. **Pinholes**: fully enclosed transparent or semi-transparent specks inside the controller, smaller than
   `--max-hole` px, are made opaque. Their colour comes from the surrounding pixels.
3. **Alpha snapping**: alpha <= `--snap` becomes 0, and alpha >= 255 - `--snap` becomes 255. This removes invisible
   noise left by background removal.
4. **Edge colour decontamination**: semi-transparent edge pixels keep their alpha but take the colour of the nearest
   opaque controller pixels, so no halo of the old background shows on any backdrop. Fully transparent pixels get
   the same colour bleed (RGB only), so mipmaps and bilinear filtering do not pull dark or white fringes in.

Geometry, resolution and opaque pixels are unchanged. Usage:
  python tools/clean_alpha.py in.png out.png [--min-island 0.002] [--max-hole 400] [--snap 3] [--report r.json]
"""
import argparse
import json

import numpy as np
from PIL import Image, ImageFilter


def components(mask):
    """8-connected components of a boolean mask, by run-length union-find. Returns (labels, sizes)."""
    h, w = mask.shape
    parent = []

    def find(i):
        while parent[i] != i:
            parent[i] = parent[parent[i]]
            i = parent[i]
        return i

    runs_prev, all_runs = [], []
    padded = np.zeros((h, w + 2), bool)
    padded[:, 1:-1] = mask
    for y in range(h):
        d = np.diff(padded[y].astype(np.int8))
        starts, ends = np.nonzero(d == 1)[0], np.nonzero(d == -1)[0]  # [start, end)
        runs = []
        j = 0
        for s, e in zip(starts, ends):
            lab = len(parent)
            parent.append(lab)
            while j < len(runs_prev) and runs_prev[j][1] < s:  # previous runs ending before s-1 cannot touch
                j += 1
            k = j
            while k < len(runs_prev) and runs_prev[k][0] <= e:  # 8-connectivity: [s-1, e] overlaps
                if runs_prev[k][1] >= s:
                    a, b = find(lab), find(runs_prev[k][2])
                    if a != b:
                        parent[max(a, b)] = min(a, b)
                k += 1
            runs.append((s, e, lab))
        all_runs.append(runs)
        runs_prev = runs
    roots = {}
    labels = np.zeros((h, w), np.int32)
    for y, runs in enumerate(all_runs):
        for s, e, lab in runs:
            r = find(lab)
            labels[y, s:e] = roots.setdefault(r, len(roots) + 1)
    sizes = np.bincount(labels.ravel(), minlength=len(roots) + 1)
    sizes[0] = 0
    return labels, sizes


def _box3(x):
    """3x3 neighbourhood sum (zero outside the image)."""
    p = np.pad(x, [(1, 1), (1, 1)] + [(0, 0)] * (x.ndim - 2))
    h, w = x.shape[:2]
    return sum(p[dy:dy + h, dx:dx + w] for dy in range(3) for dx in range(3))


def bleed(rgb, known, iterations=48):
    """Fill RGB where `known` is False from the average of known neighbours, growing outwards one pixel per step.
    Pixels still unreached after `iterations` take the mean colour of the known pixels."""
    rgb = rgb.astype(np.float32).copy()
    known = known.copy()
    mean = rgb[known].mean(0) if known.any() else np.zeros(3, np.float32)
    for _ in range(iterations):
        kf = known.astype(np.float32)
        cnt = _box3(kf)
        new = (cnt > 0) & ~known
        if not new.any():
            break
        s = _box3(rgb * kf[..., None])
        rgb[new] = s[new] / cnt[new][:, None]
        known = known | new
    rgb[~known] = mean
    return rgb


def clean(im, min_island=0.002, max_hole=400, snap=3):
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb, al = a[..., :3], a[..., 3].copy()
    rep = {'size': list(im.size)}

    labels, sizes = components(al > snap)
    main = int(np.argmax(sizes))
    keep = sizes >= max(1, min_island * sizes[main])
    keep[0] = False
    stray = (labels > 0) & ~keep[labels]
    rep['islands_total'] = int((sizes > 0).sum())
    rep['islands_removed'] = int(((sizes > 0) & ~keep).sum())
    rep['island_px_removed'] = int(stray.sum())
    al[stray] = 0

    holes_l, hsizes = components(al < 255 - snap)
    h, w = al.shape
    border = np.unique(np.concatenate([holes_l[0], holes_l[-1], holes_l[:, 0], holes_l[:, -1]]))
    small = (hsizes <= max_hole) & (hsizes > 0)
    small[border] = False
    fill = small[holes_l]
    rep['pinholes_filled'] = int(small.sum())
    rep['pinhole_px'] = int(fill.sum())
    al[fill] = 255

    snapped = int(((al > 0) & (al <= snap)).sum() + ((al < 255) & (al >= 255 - snap)).sum())
    al[al <= snap] = 0
    al[al >= 255 - snap] = 255
    rep['alpha_snapped_px'] = snapped

    opaque = al >= 255
    # Pixels whose colour is trusted: opaque and not on the edge ring (where background colour can be mixed in).
    core = np.asarray(Image.fromarray((opaque & ~fill) * np.uint8(255)).filter(ImageFilter.MinFilter(3))) > 0
    fixed = bleed(rgb, core)
    edge = (al > 0) & ~core
    rep['edge_px_recoloured'] = int(edge.sum())
    out_rgb = np.where(core[..., None], rgb, fixed)
    out = np.dstack([np.clip(out_rgb, 0, 255), al]).round().astype(np.uint8)
    rep['partial_alpha_px'] = int(((al > 0) & (al < 255)).sum())
    rep['visible_box'] = list(Image.fromarray(out[..., 3]).point(lambda v: 255 if v >= 8 else 0).getbbox() or [])
    return Image.fromarray(out, 'RGBA'), rep


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('src')
    ap.add_argument('dst')
    ap.add_argument('--min-island', type=float, default=0.002)
    ap.add_argument('--max-hole', type=int, default=400)
    ap.add_argument('--snap', type=int, default=3)
    ap.add_argument('--report')
    a = ap.parse_args()
    out, rep = clean(Image.open(a.src), a.min_island, a.max_hole, a.snap)
    out.save(a.dst, optimize=True)
    print(a.dst, json.dumps(rep))
    if a.report:
        json.dump(rep, open(a.report, 'w', encoding='utf-8'), indent=1)


if __name__ == '__main__':
    main()
