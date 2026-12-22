#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Place a replacement controller picture so the ORIGINAL callouts (arrows, lines, markers drawn by the game at fixed
positions) still point at the right physical controls, without stretching the picture.

The method generalises Street12-NX's DIAGRAM_FIT: one uniform scale s and offset (tx, ty) are fitted by weighted least
squares so every control of the new picture lands as close as possible to where the original pad had its counterpart
(by POSITION: the Switch's bottom face button on the Xbox's bottom face button, ZL on LT, ...). A uniform scale keeps
the picture's proportions; whatever cannot be reached within tolerance is reported, so you add a leader line or a
variant texture for that callout instead of distorting the controller.

  python tools/diagram_fit.py spec.json [--render out.png] [--report report.md]

spec.json:
{
  "canvas": [512, 256],                       # the texture the picture goes into
  "image": "controller.png",                  # optional: the new picture (RGBA), for --render
  "image_points": {"ZL": [x, y], ...},        # control centres in the new picture's pixels
  "targets":      {"ZL": [x, y], ...},        # where the original pad had the counterpart, in canvas pixels
  "weights":      {"Minus": 0.3},             # optional, default 1 (lower = matters less)
  "keep_inside": true,                        # optional: the placed picture must stay inside the canvas
  "callouts": [ {"label": "Shoot", "marker": [x, y], "control": "A", "reach": 17.5} ],   # optional checks
  "tolerance_px": 6
}
"""
import argparse
import json
import math
import os
import sys


def fit_uniform(src, dst, weights):
    """Weighted least squares for dst ~ s * src + t (2-D, uniform s). Returns (s, tx, ty)."""
    W = sum(weights)
    sx = sum(w * p[0] for w, p in zip(weights, src)) / W
    sy = sum(w * p[1] for w, p in zip(weights, src)) / W
    dx = sum(w * q[0] for w, q in zip(weights, dst)) / W
    dy = sum(w * q[1] for w, q in zip(weights, dst)) / W
    num = sum(w * ((p[0] - sx) * (q[0] - dx) + (p[1] - sy) * (q[1] - dy)) for w, p, q in zip(weights, src, dst))
    den = sum(w * ((p[0] - sx) ** 2 + (p[1] - sy) ** 2) for w, p in zip(weights, src))
    if den == 0:
        raise ValueError('image_points must not all coincide')
    s = num / den
    return s, dx - s * sx, dy - s * sy


def constrain_inside(s, tx, ty, bbox, canvas):
    """Shrink about the fitted centre and shift so the picture's VISIBLE box (x0, y0, x1, y1) stays inside the canvas."""
    x0, y0, x1, y1 = bbox
    cw, ch = canvas
    s2 = min(s, cw / (x1 - x0), ch / (y1 - y0))
    if s2 != s:  # keep the fitted centre of the visible box where it was
        cx, cy = tx + s * (x0 + x1) / 2, ty + s * (y0 + y1) / 2
        tx, ty, s = cx - s2 * (x0 + x1) / 2, cy - s2 * (y0 + y1) / 2, s2
    tx = min(max(tx, -s * x0), cw - s * x1)
    ty = min(max(ty, -s * y0), ch - s * y1)
    return s, tx, ty


def run(spec, base_dir='.'):
    names = [n for n in spec['image_points'] if n in spec['targets']]
    if len(names) < 2:
        raise ValueError('need at least two controls present in both image_points and targets')
    weights = [float(spec.get('weights', {}).get(n, 1.0)) for n in names]
    src = [spec['image_points'][n] for n in names]
    dst = [spec['targets'][n] for n in names]
    s, tx, ty = fit_uniform(src, dst, weights)
    image = None
    if spec.get('image'):
        from PIL import Image
        image = Image.open(os.path.join(base_dir, spec['image'])).convert('RGBA')
        if spec.get('keep_inside', True):
            s, tx, ty = constrain_inside(s, tx, ty, image.getchannel('A').getbbox(), spec['canvas'])
    placed = {n: (s * p[0] + tx, s * p[1] + ty) for n, p in spec['image_points'].items()}
    residuals = {n: math.dist(placed[n], spec['targets'][n]) for n in names}
    tol = float(spec.get('tolerance_px', 6))
    callouts = []
    for c in spec.get('callouts', []):
        ctrl = placed.get(c['control'])
        if ctrl is None:
            callouts.append((c['label'], c['control'], None, 'control not in image_points'))
            continue
        gap = math.dist(c['marker'], ctrl) - float(c.get('reach', 0))
        callouts.append((c['label'], c['control'], gap, 'ok' if gap <= tol else 'NEEDS LEADER or variant'))
    return {'scale': s, 'tx': tx, 'ty': ty, 'placed': placed, 'residuals': residuals, 'callouts': callouts,
            'tolerance': tol, 'image': image}


def render(result, canvas, out_path):
    from PIL import Image, ImageDraw
    im = result['image']
    s, tx, ty = result['scale'], result['tx'], result['ty']
    size = (max(1, round(im.width * s)), max(1, round(im.height * s)))
    sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
    from prompt_fit import premultiplied_resize
    placed_im = premultiplied_resize(im, size)
    out = Image.new('RGBA', tuple(canvas), (0, 0, 0, 0))
    out.alpha_composite(placed_im, (round(tx), round(ty)))
    out.save(out_path)
    dbg = out.copy()
    d = ImageDraw.Draw(dbg)
    for n, (x, y) in result['placed'].items():
        d.ellipse([x - 2, y - 2, x + 2, y + 2], outline=(0, 255, 0, 255))
    dbg.save(os.path.splitext(out_path)[0] + '.debug.png')


def report_text(r):
    lines = [f"fit: scale {r['scale']:.4f}, offset ({r['tx']:.1f}, {r['ty']:.1f})", '', '| control | residual px |',
             '|---|---|']
    lines += [f'| {n} | {d:.1f} |' for n, d in sorted(r['residuals'].items(), key=lambda kv: -kv[1])]
    if r['callouts']:
        lines += ['', f"| callout | control | gap beyond reach px | verdict (tolerance {r['tolerance']:.0f}) |",
                  '|---|---|---|---|']
        lines += [f'| {l} | {c} | {"-" if g is None else f"{g:.1f}"} | {v} |' for l, c, g, v in r['callouts']]
    return '\n'.join(lines) + '\n'


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('spec')
    ap.add_argument('--render')
    ap.add_argument('--report')
    a = ap.parse_args(argv)
    with open(a.spec, encoding='utf-8') as f:
        spec = json.load(f)
    r = run(spec, os.path.dirname(os.path.abspath(a.spec)))
    text = report_text(r)
    print(text)
    if a.report:
        with open(a.report, 'w', encoding='utf-8') as f:
            f.write(text)
    if a.render:
        if r['image'] is None:
            ap.error('--render needs "image" in the spec')
        render(r, spec['canvas'], a.render)
    return 1 if any(v.startswith('NEEDS') for _, _, _, v in r['callouts']) else 0


if __name__ == '__main__':
    sys.exit(main())
