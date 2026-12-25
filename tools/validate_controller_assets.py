# SPDX-License-Identifier: BSD-3-Clause
"""Validate controller masters and texture candidates before they go into a port.

Checks (each one PASS/FAIL, exit status 1 on any FAIL):
* masters: the size matches the landmark file; real RGBA; a single opaque component (no stray pixels); no alpha
  noise (1..3); no pinholes inside the controller; no light or dark halo (the outermost edge ring's luminance
  within `--halo` of the next ring in); every landmark inside the image and on the controller;
* orientation (catches mirrored or rotated images from the landmarks): A right of Y, X above B, the left stick left
  of the right stick, - left of +, ZL left of ZR, L left of R, the D-pad left of the right stick;
* textures: the expected size for their Street12-NX texture hash, RGBA, controller inside the canvas, every anchor
  inside the canvas; a matching .dds has the same size; a matching .dxt5.dds is DXT5 with one mip level and the
  exact length, and decodes (Pillow) to at least MIN_PSNR dB on visible colour;
* originals: unchanged against recorded SHA-256 values, when given.

Usage: python tools/validate_controller_assets.py --landmarks L.json --masters DIR [--textures DIR]
       [--anchors anchors.json] [--originals DIR --sha NAME=HEX ...]
"""
import argparse
import hashlib
import json
import os
import struct
import sys

import numpy as np
from PIL import Image, ImageFilter

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from clean_alpha import components  # noqa: E402

TEXTURE_SIZES = {'c5c5aa5b2918104c': (512, 256), '91c12ac7ab9c27f8': (512, 256), '475c92245ee8ea73': (256, 128),
                 '9d297de2f1e68c6e': (128, 64), '49d1a59ed6fe3db0': (128, 32)}
MIN_PSNR = 32.0  # DXT5 decode quality floor for visible colour
ORIENTATION = [('A', 'Y', 'x', '>'), ('X', 'B', 'y', '<'), ('LS', 'RS', 'x', '<'), ('Minus', 'Plus', 'x', '<'),
               ('ZL', 'ZR', 'x', '<'), ('L', 'R', 'x', '<'), ('Dpad', 'RS', 'x', '<'), ('X', 'A', 'y', '<'),
               ('ZL', 'L', 'y', '<'), ('ZR', 'R', 'y', '<')]


def orientation_errors(controls):
    """Relations a correctly oriented (not mirrored, not upside-down) Pro Controller image satisfies."""
    bad = []
    for a, b, axis, op in ORIENTATION:
        if a in controls and b in controls:
            i = 0 if axis == 'x' else 1
            ok = controls[a][i] > controls[b][i] if op == '>' else controls[a][i] < controls[b][i]
            if not ok:
                bad.append(f'{a} {op} {b} on {axis}')
    return bad


def halo(im):
    """Luminance of the outermost opaque ring minus the next ring in (positive = lighter edge)."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    lum = a[..., :3].mean(2)
    m0 = Image.fromarray(((a[..., 3] >= 128) * 255).astype(np.uint8))
    m1 = m0.filter(ImageFilter.MinFilter(3))
    m2 = m1.filter(ImageFilter.MinFilter(3))
    r0 = (np.asarray(m0) > 0) & ~(np.asarray(m1) > 0)
    r1 = (np.asarray(m1) > 0) & ~(np.asarray(m2) > 0)
    return float(lum[r0].mean() - lum[r1].mean()) if r0.any() and r1.any() else 0.0


def alpha_checks(im):
    al = np.asarray(im.convert('RGBA'))[..., 3]
    _, sizes = components(al > 0)
    holes, hs = components(al < 255)
    border = set(np.unique(np.concatenate([holes[0], holes[-1], holes[:, 0], holes[:, -1]])).tolist())
    enclosed = int(sum(1 for i in range(1, len(hs)) if hs[i] and i not in border))
    return {'opaque_components': int((sizes > 0).sum()), 'alpha_noise_px': int(((al > 0) & (al < 4)).sum()),
            'enclosed_holes': enclosed, 'partial_alpha_px': int(((al > 0) & (al < 255)).sum())}


class Report:
    def __init__(self):
        self.rows, self.failed = [], 0

    def check(self, what, ok, detail=''):
        self.rows.append(('PASS' if ok else 'FAIL', what, detail))
        self.failed += 0 if ok else 1

    def text(self):
        return '\n'.join(f'{s}  {w}' + (f'  ({d})' if d else '') for s, w, d in self.rows)


def validate_master(rep, path, view, halo_limit=12.0):
    name = os.path.basename(path)
    im = Image.open(path)
    rep.check(f'{name}: RGBA', im.mode == 'RGBA', im.mode)
    rep.check(f'{name}: size {tuple(view["size"])}', tuple(im.size) == tuple(view['size']), str(im.size))
    ac = alpha_checks(im)
    rep.check(f'{name}: one opaque component (no stray pixels)', ac['opaque_components'] == 1,
              f"{ac['opaque_components']} components")
    rep.check(f'{name}: no alpha noise 1..3', ac['alpha_noise_px'] == 0, f"{ac['alpha_noise_px']} px")
    rep.check(f'{name}: no pinholes inside the controller', ac['enclosed_holes'] == 0, f"{ac['enclosed_holes']}")
    h = halo(im)
    rep.check(f'{name}: no edge halo (|ring0 - ring1| <= {halo_limit})', abs(h) <= halo_limit, f'{h:+.1f}')
    al = np.asarray(im.convert('RGBA'))[..., 3]
    outside = [k for k, (x, y) in view['controls'].items()
               if not (0 <= x < im.width and 0 <= y < im.height) or al[int(y), int(x)] < 128]
    rep.check(f'{name}: every landmark on the controller', not outside, ', '.join(outside))
    bad = orientation_errors(view['controls'])
    rep.check(f'{name}: orientation (not mirrored / rotated)', not bad, '; '.join(bad))


def validate_texture(rep, path, anchors=None):
    name = os.path.basename(path)
    key = next((k for k in TEXTURE_SIZES if k in name), None)
    im = Image.open(path)
    if key:
        rep.check(f'{name}: size {TEXTURE_SIZES[key]} for {key}', im.size == TEXTURE_SIZES[key], str(im.size))
    rep.check(f'{name}: RGBA', im.mode == 'RGBA', im.mode)
    box = im.getchannel('A').getbbox()
    rep.check(f'{name}: has a visible controller inside the canvas', box is not None, str(box))
    if anchors and name in anchors:
        pts = anchors[name].get('controls', {})
        out = [k for k, (x, y) in pts.items() if not (0 <= x < im.width and 0 <= y < im.height)]
        rep.check(f'{name}: anchors inside the canvas', not out, ', '.join(out))
        bad = orientation_errors(pts)
        rep.check(f'{name}: orientation of anchors', not bad, '; '.join(bad))
    dds = os.path.splitext(path)[0] + '.dds'
    if os.path.exists(dds):
        with open(dds, 'rb') as f:
            head = f.read(20)
        ok = head[:4] == b'DDS ' and struct.unpack('<II', head[12:20]) == (im.height, im.width)
        rep.check(f'{os.path.basename(dds)}: DDS header size matches the PNG', ok)
    bc3 = os.path.splitext(path)[0] + '.dxt5.dds'
    if os.path.exists(bc3):
        raw = open(bc3, 'rb').read()
        w, h = im.size
        linear = max(1, (w + 3) // 4) * max(1, (h + 3) // 4) * 16
        hdr_ok = (raw[:4] == b'DDS ' and struct.unpack('<II', raw[12:20]) == (h, w) and raw[84:88] == b'DXT5'
                  and struct.unpack('<I', raw[28:32])[0] == 1 and len(raw) == 128 + linear)
        rep.check(f'{os.path.basename(bc3)}: DXT5, {w}x{h}, one mip, length {128 + linear}', hdr_ok)
        try:
            dec = np.asarray(Image.open(bc3).convert('RGBA')).astype(np.float64)
            src = np.asarray(im.convert('RGBA')).astype(np.float64)
            vis = src[..., 3] >= 128
            mse = ((dec[..., :3] - src[..., :3]) ** 2)[vis].mean() if vis.any() else 0.0
            p = 99.0 if mse == 0 else 10 * np.log10(255 ** 2 / mse)
            rep.check(f'{os.path.basename(bc3)}: decodes (Pillow) with visible-colour PSNR >= {MIN_PSNR} dB', p >= MIN_PSNR,
                      f'{p:.1f} dB')
        except Exception as e:  # noqa: BLE001
            rep.check(f'{os.path.basename(bc3)}: decodes (Pillow)', False, str(e))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--landmarks', required=True)
    ap.add_argument('--masters', required=True)
    ap.add_argument('--textures')
    ap.add_argument('--anchors')
    ap.add_argument('--originals')
    ap.add_argument('--sha', nargs='*', default=[], help='NAME=SHA256 of an original that must be unchanged')
    ap.add_argument('--halo', type=float, default=12.0)
    a = ap.parse_args(argv)
    rep = Report()
    views = json.load(open(a.landmarks, encoding='utf-8'))['views']
    for v, view in views.items():
        p = os.path.join(a.masters, view['file'])
        rep.check(f"{view['file']}: present", os.path.exists(p))
        if os.path.exists(p):
            validate_master(rep, p, view, a.halo)
    if a.textures:
        anchors = json.load(open(a.anchors, encoding='utf-8')) if a.anchors else None
        for f in sorted(os.listdir(a.textures)):
            if f.endswith('.png') and any(k in f for k in TEXTURE_SIZES):
                validate_texture(rep, os.path.join(a.textures, f), anchors)
    for item in a.sha:
        n, digest = item.split('=', 1)
        got = hashlib.sha256(open(os.path.join(a.originals, n), 'rb').read()).hexdigest()
        rep.check(f'{n}: original unchanged', got == digest, got[:16])
    print(rep.text())
    print(f'{len(rep.rows) - rep.failed} passed, {rep.failed} failed')
    return 1 if rep.failed else 0


if __name__ == '__main__':
    sys.exit(main())
