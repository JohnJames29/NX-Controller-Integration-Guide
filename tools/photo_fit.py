# SPDX-License-Identifier: BSD-3-Clause
"""Fit a controller photograph into a replacement texture by its control landmarks, and render it.

The photo's control centres (A, B, the sticks, ...) are mapped onto the control positions of the texture being
replaced (measured on the original or on a console-verified earlier replacement), so the game's fixed callouts still
point at the right controls. Models:

* `similarity` (default): one uniform scale, one rotation and one offset. The photo is not distorted.
* `affine`: six parameters (adds unequal scale and shear). It approximates a change of camera elevation for the
  faceplate, and distorts parts that stand out of it.
* `similarity-inside`: as `similarity`, but scaled down and shifted so the whole controller fits `keep_inside`
  (the scale with the lowest control error is kept, or the largest that fits with `"inside_scale": "largest"`).
* `homography`: a perspective re-projection fitted to near-planar faceplate points (`homography_points`). Use it only
  where the result is small or the view change is mild: parts that stand out of the faceplate (sticks, grips,
  shoulders) are re-projected as if they were flat.

Rendering is premultiplied and supersampled (warp at `ss` times the canvas, then a box reduction), so edges keep no
fringe. Every output gets a residual table (target vs achieved, in canvas px) and an optional overlay preview.

Usage: python tools/photo_fit.py spec.json [--only NAME]
Spec: see examples/controller-diagram/photo_views.example.json.
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw


def fit_similarity(src, dst, w):
    """Weighted least squares for dst = s R src + t. Returns a 3x3 matrix."""
    src, dst, w = np.asarray(src, float), np.asarray(dst, float), np.asarray(w, float)
    ws = w.sum()
    ms, md = (src * w[:, None]).sum(0) / ws, (dst * w[:, None]).sum(0) / ws
    a, b = src - ms, dst - md
    zs, zd = a[:, 0] + 1j * a[:, 1], b[:, 0] + 1j * b[:, 1]
    k = (w * np.conj(zs) * zd).sum() / (w * np.abs(zs) ** 2).sum()  # complex scale*rotation
    s, th = abs(k), math.atan2(k.imag, k.real)
    c, si = s * math.cos(th), s * math.sin(th)
    t = md - np.array([c * ms[0] - si * ms[1], si * ms[0] + c * ms[1]])
    return np.array([[c, -si, t[0]], [si, c, t[1]], [0, 0, 1.0]])


def fit_affine(src, dst, w):
    """Weighted least squares for a general 2D affine map (6 parameters)."""
    src, dst, w = np.asarray(src, float), np.asarray(dst, float), np.sqrt(np.asarray(w, float))
    a = np.c_[src, np.ones(len(src))] * w[:, None]
    sol = np.linalg.lstsq(a, dst * w[:, None], rcond=None)[0]  # 3x2
    return np.r_[sol.T, [[0, 0, 1.0]]]


def fit_homography(src, dst, w):
    """Weighted DLT (normalised). Needs 4+ points, not all collinear."""
    src, dst, w = np.asarray(src, float), np.asarray(dst, float), np.asarray(w, float)

    def norm(p):
        m = p.mean(0)
        d = np.sqrt(((p - m) ** 2).sum(1)).mean() or 1.0
        s = math.sqrt(2) / d
        return np.array([[s, 0, -s * m[0]], [0, s, -s * m[1]], [0, 0, 1]])

    ts, td = norm(src), norm(dst)
    ps = (ts @ np.c_[src, np.ones(len(src))].T).T
    pd = (td @ np.c_[dst, np.ones(len(dst))].T).T
    rows = []
    for (x, y, _), (u, v, _), wi in zip(ps, pd, np.sqrt(w)):
        rows.append(wi * np.array([-x, -y, -1, 0, 0, 0, u * x, u * y, u]))
        rows.append(wi * np.array([0, 0, 0, -x, -y, -1, v * x, v * y, v]))
    h = np.linalg.svd(np.array(rows))[2][-1].reshape(3, 3)
    m = np.linalg.inv(td) @ h @ ts
    return m / m[2, 2]


def opaque_points(src, step=6):
    a = np.asarray(src.getchannel('A'))[::step, ::step]
    ys, xs = np.nonzero(a >= 8)
    return np.c_[xs * step, ys * step].astype(float)


def extent(m, src):
    """Bounding box of the whole (unclipped) warped controller, in canvas px."""
    p = apply(m, opaque_points(src))
    return [float(p[:, 0].min()), float(p[:, 1].min()), float(p[:, 0].max()), float(p[:, 1].max())]


def fit_inside(m0, src, s_pts, d_pts, w, box, largest=False):
    """The fitted similarity m0, scaled down (never up) and shifted so the whole controller fits `box`. The scale is
    searched between 60 % and 100 % of the largest that fits, keeping the one with the lowest weighted error."""
    l, t, r, b = extent(m0, src)
    kmax = min(1.0, (box[2] - box[0]) / (r - l), (box[3] - box[1]) / (b - t))
    d = np.asarray(d_pts, float)
    best = None
    for k in ([kmax] if largest else np.linspace(0.6 * kmax, kmax, 41)):
        m = np.diag([k, k, 1.0]) @ m0
        off = np.average(d - apply(m, s_pts), axis=0, weights=w)
        l, t, r, b = extent(m, src)
        off[0] = min(max(off[0], box[0] - l), box[2] - r)
        off[1] = min(max(off[1], box[1] - t), box[3] - b)
        m = np.array([[1, 0, off[0]], [0, 1, off[1]], [0, 0, 1]]) @ m
        err = np.average(((apply(m, s_pts) - d) ** 2).sum(1), weights=w)
        if best is None or err < best[0] - 1e-9:
            best = (err, m)
    return best[1]


def apply(m, pts):
    p = np.c_[np.asarray(pts, float), np.ones(len(pts))] @ np.asarray(m, float).T
    return p[:, :2] / p[:, 2:3]


def load_source(spec, base):
    im = Image.open(os.path.join(base, spec['source'])).convert('RGBA')
    if spec.get('rotate180'):
        im = im.rotate(180)
    return im


def render(src, m, canvas, ss=8):
    """Warp the RGBA `src` by m (source px -> canvas px), premultiplied, supersampled ss times."""
    w, h = canvas
    a = np.asarray(src).astype(np.float32)
    pre = np.dstack([a[..., :3] * (a[..., 3:4] / 255.0), a[..., 3]])
    scale_up = np.diag([ss, ss, 1.0])
    inv = np.linalg.inv(scale_up @ m)  # big-canvas px -> source px
    inv = inv / inv[2, 2]
    coeffs = tuple(inv.flatten()[:8])
    chans = []
    for c in range(4):
        ch = Image.fromarray(np.ascontiguousarray(pre[..., c]), 'F')
        big = ch.transform((w * ss, h * ss), Image.PERSPECTIVE, coeffs, Image.BICUBIC)
        arr = np.asarray(big, np.float32).reshape(h, ss, w, ss).mean(axis=(1, 3))
        chans.append(arr)
    alpha = np.clip(chans[3], 0, 255)
    cov = np.maximum(alpha / 255.0, 1e-6)
    rgb = np.clip(np.dstack(chans[:3]) / cov[..., None], 0, 255)
    rgb[alpha < 1] = 0
    return Image.fromarray(np.dstack([rgb, alpha]).round().astype(np.uint8), 'RGBA')


def visible_box(im, thresh=8):
    return im.getchannel('A').point(lambda v: 255 if v >= thresh else 0).getbbox()


def run_output(out, landmarks, src, base):
    names = [n for n in out['targets'] if n in landmarks]
    weights = out.get('weights', {})
    w = [weights.get(n, 1.0) for n in names]
    s_pts = [landmarks[n] for n in names]
    d_pts = [out['targets'][n] for n in names]
    model = out.get('model', 'similarity')
    if model == 'homography':
        hp = out.get('homography_points', names)
        idx = [names.index(n) for n in hp if n in names]
        m = fit_homography([s_pts[i] for i in idx], [d_pts[i] for i in idx], [w[i] for i in idx])
    elif model == 'affine':
        m = fit_affine(s_pts, d_pts, w)
    elif model == 'similarity-inside':
        # Undistorted, and the whole controller inside keep_inside: the fitted rotation, the largest scale <= the
        # fitted one that fits, then the offset that best matches the controls while staying inside.
        m0 = fit_similarity(s_pts, d_pts, w)
        m = fit_inside(m0, src, s_pts, d_pts, w, out.get('keep_inside', [0, 0] + list(out['canvas'])),
                       out.get('inside_scale') == 'largest')
    else:
        m = fit_similarity(s_pts, d_pts, w)
    if out.get('scale'):  # uniform zoom about the fitted control centroid (e.g. a refinement like CUSTOMISE_FIT)
        z, (cx, cy) = out['scale'], np.average(np.asarray(d_pts, float), axis=0, weights=w)
        m = np.array([[z, 0, cx * (1 - z)], [0, z, cy * (1 - z)], [0, 0, 1]]) @ m
    if out.get('offset'):
        m = np.array([[1, 0, out['offset'][0]], [0, 1, out['offset'][1]], [0, 0, 1]]) @ m
    im = render(src, m, tuple(out['canvas']), out.get('ss', 8))
    got = apply(m, s_pts)
    err = np.sqrt(((got - np.asarray(d_pts, float)) ** 2).sum(1))
    box = visible_box(im)
    report = {'name': out['name'], 'model': model, 'matrix': np.round(m, 6).tolist(),
              'visible_box': box, 'rms_px': round(float(np.sqrt(np.average(err ** 2, weights=w))), 2),
              'max_px': round(float(err.max()), 2),
              'points': [{'name': n, 'target': d, 'achieved': [round(float(g[0]), 1), round(float(g[1]), 1)],
                          'error_px': round(float(e), 2), 'weight': wi}
                         for n, d, g, e, wi in zip(names, d_pts, got, err, w)]}
    report['extent'] = [round(v, 1) for v in extent(m, src)]
    if model.startswith('similarity'):
        report['scale'] = round(math.hypot(m[0, 0], m[1, 0]), 6)
        report['rotation_deg'] = round(math.degrees(math.atan2(m[1, 0], m[0, 0])), 3)
    clip = out.get('keep_inside')
    if clip:
        e = report['extent']
        report['inside'] = e[0] >= clip[0] - 0.5 and e[1] >= clip[1] - 0.5 and e[2] <= clip[2] + 0.5 and e[3] <= clip[3] + 0.5
    path = os.path.join(base, out['out'])
    os.makedirs(os.path.dirname(path), exist_ok=True)
    im.save(path, optimize=True)
    if out.get('preview'):
        k = out.get('preview_scale', 3)
        bg = Image.new('RGBA', im.size, tuple(out.get('preview_bg', [32, 48, 72, 255])))
        bg.alpha_composite(im)
        pv = bg.resize((im.width * k, im.height * k), Image.NEAREST)
        d = ImageDraw.Draw(pv)
        for p in report['points']:
            tx, ty = p['target'][0] * k, p['target'][1] * k
            ax, ay = p['achieved'][0] * k, p['achieved'][1] * k
            d.line([(tx - 6, ty), (tx + 6, ty)], fill=(255, 210, 0), width=2)
            d.line([(tx, ty - 6), (tx, ty + 6)], fill=(255, 210, 0), width=2)
            d.ellipse([ax - 4, ay - 4, ax + 4, ay + 4], outline=(0, 255, 140), width=2)
            d.text((tx + 7, ty - 14), p['name'], fill=(255, 255, 255))
        pv.save(os.path.join(base, out['preview']), optimize=True)
    return report


def _gray(im, bg=128):
    """Luminance of an RGBA image composited over mid-grey (so alpha edges count as structure)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    rgb = a[..., :3] * (a[..., 3:4] / 255) + bg * (1 - a[..., 3:4] / 255)
    return rgb @ np.array([0.299, 0.587, 0.114], np.float32)


def match_offsets(reference, candidate, points, radius=9, search=12):
    """For each named point (x, y) of `reference`, where does the same patch appear in `candidate`?
    Normalised cross-correlation over integer shifts within +-search px, refined to sub-pixel by a parabola.
    Returns {name: (dx, dy, score)}: the control is drawn at (x + dx, y + dy) in the candidate."""
    ref, can = _gray(reference), _gray(candidate)
    h, w = ref.shape
    out = {}
    for name, (x, y) in points.items():
        x, y = int(round(x)), int(round(y))
        if not (radius <= x < w - radius and radius <= y < h - radius):
            continue
        p = ref[y - radius:y + radius + 1, x - radius:x + radius + 1]
        p = p - p.mean()
        pn = np.sqrt((p * p).sum()) or 1.0
        best, scores = None, {}
        for dy in range(-search, search + 1):
            for dx in range(-search, search + 1):
                yy, xx = y + dy, x + dx
                if not (radius <= xx < w - radius and radius <= yy < h - radius):
                    continue
                q = can[yy - radius:yy + radius + 1, xx - radius:xx + radius + 1]
                q = q - q.mean()
                sc = float((p * q).sum() / (pn * (np.sqrt((q * q).sum()) or 1.0)))
                scores[(dx, dy)] = sc
                if best is None or sc > best[2]:
                    best = (dx, dy, sc)
        dx, dy, sc = best

        def para(m, c, pl):
            den = m - 2 * c + pl
            return 0.0 if den == 0 else 0.5 * (m - pl) / den
        fx = para(scores.get((dx - 1, dy), sc), sc, scores.get((dx + 1, dy), sc))
        fy = para(scores.get((dx, dy - 1), sc), sc, scores.get((dx, dy + 1), sc))
        out[name] = (dx + fx, dy + fy, sc)
    return out


def report_text(rep):
    lines = [f"### {rep['name']} ({rep['model']})", '',
             f"RMS {rep['rms_px']} px, max {rep['max_px']} px; visible box {rep['visible_box']}; "
             f"unclipped extent {rep['extent']}"
             + (f"; scale {rep['scale']}, rotation {rep['rotation_deg']} deg" if 'scale' in rep else '')
             + (f"; inside keep box: {rep['inside']}" if 'inside' in rep else ''), '',
             '| Control | Target | Achieved | Error px | Weight |', '|---|---|---|---|---|']
    for p in rep['points']:
        lines.append(f"| {p['name']} | {tuple(p['target'])} | {tuple(p['achieved'])} | {p['error_px']} | {p['weight']} |")
    return '\n'.join(lines) + '\n'


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('spec')
    ap.add_argument('--only')
    ap.add_argument('--report', help='write a markdown residual report here')
    a = ap.parse_args()
    spec = json.load(open(a.spec, encoding='utf-8'))
    base = os.path.join(os.path.dirname(os.path.abspath(a.spec)), spec.get('base', '.'))
    reports = []
    for view in spec['views']:
        src = load_source(view, base)
        for out in view['outputs']:
            if a.only and out['name'] != a.only:
                continue
            rep = run_output(out, view['landmarks'], src, base)
            reports.append(rep)
            print(f"{rep['name']}: {rep['model']} rms {rep['rms_px']} max {rep['max_px']} box {rep['visible_box']}"
                  + (f" inside={rep['inside']}" if 'inside' in rep else ''))
    if a.report:
        with open(a.report, 'w', encoding='utf-8', newline='\n') as f:
            f.write('\n'.join(report_text(r) for r in reports))
    return 0


if __name__ == '__main__':
    sys.exit(main())
