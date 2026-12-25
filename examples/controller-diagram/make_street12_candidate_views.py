# SPDX-License-Identifier: BSD-3-Clause
"""Build the Street12-NX screen views from Evan-Amos's public-domain Pro Controller photographs.

Input (public domain; one of the eight full-resolution files shipped in the Photo-Masters release asset and the
Private package, not in git or the Public Candidate; see docs/asset-distribution.md):
  assets/controllers/candidates/commons-evan-amos/pro_controller_br_cutout.png
    (tools/cutout_white.py of File:Nintendo-Switch-Pro-Controller-BR.jpg, --thresh 250 --band 2)
Outputs: assets/controllers/candidates/generated/ (Public Candidate content; the two full-resolution masters ship in
  the Photo-Masters release asset, like the cutout)

Views and the Street12-NX screens they correspond to:
  * angled "top edge" view (camera on the shoulder-button side, above the faceplate): the loading-screen controller
    diagram (texture c5c5aa5b2918104c and its .manual/.advanced variants) and the Customise Controls / pause Controls
    diagram (91c12ac7ab9c27f8). Photographic: rotation and uniform scale only.
  * front view: the Select Sides player icon (475c92245ee8ea73), the player's colour strip under it
    (49d1a59ed6fe3db0, cut from the icon's outline by tools/highlight_strip.py) and the empty-place silhouette
    (9d297de2f1e68c6e). A perspective re-projection (homography) of the same photo's faceplate onto a straight-on
    layout. Placement as in Street12-NX v1.0.0.

Target positions are the control centres of Street12-NX's console-verified textures, so the residual tables show how
far each control lands from where the game's callouts point.

Run: python examples/controller-diagram/make_street12_candidate_views.py
"""
import json
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
import highlight_strip as hstrip  # noqa: E402
import photo_fit as pf  # noqa: E402

CAND = os.path.join(ROOT, 'assets', 'controllers', 'candidates')
OUT = os.path.join(CAND, 'generated')
SRC = os.path.join(CAND, 'commons-evan-amos', 'pro_controller_br_cutout.png')

# Control centres in the 180-degree-rotated BR photo (4500x3500), measured on zoomed grids (about +-15 px).
PHOTO = {'A': [3627, 1869], 'B': [3318, 2033], 'X': [3420, 1612], 'Y': [3113, 1754], 'Dpad': [1786, 1979],
         'Minus': [2069, 1328], 'Plus': [2952, 1476], 'Home': [2690, 1679], 'LS': [1478, 1540], 'RS': [2775, 2200],
         'L': [1417, 758], 'R': [3420, 1050]}

# Street12-NX loading-card diagram c5c5aa5b2918104c (512x256): control centres measured on the decoded texture.
LOADING = {'A': [353, 147], 'B': [319, 168], 'X': [320, 132], 'Y': [286, 150], 'Dpad': [138, 188],
           'Minus': [149, 125], 'Plus': [257, 124], 'Home': [236, 147], 'LS': [83, 148], 'RS': [260, 191],
           'L': [82, 67], 'R': [325, 66], 'ZL': [78, 31], 'ZR': [329, 31], 'Capture': [173, 150]}
# Customise Controls 91c12ac7ab9c27f8: the same picture placed by CUSTOMISE_FIT = DIAGRAM_FIT then a uniform 1.015
# about (198, 120) and a move of (4, -2.5), i.e. x' = 1.015 x + 1.03, y' = 1.015 y - 4.3.
SETTINGS = {k: [round(1.015 * x + 1.03, 1), round(1.015 * y - 4.3, 1)] for k, (x, y) in LOADING.items()}
# Street12-NX's front photo (1200x896): control centres, used only as the straight-on layout to re-project onto.
FRONT_LAYOUT = {'Y': [801, 337], 'X': [886, 261], 'A': [971, 335], 'B': [887, 410], 'Dpad': [427, 484],
                'Minus': [464, 252], 'Plus': [729, 252], 'Home': [677, 335], 'LS': [291, 335], 'RS': [750, 480]}
PLANAR = ['Y', 'X', 'A', 'B', 'Dpad', 'Minus', 'Plus', 'Home']  # on the faceplate; the sticks stand out of it
# Select Sides icon 475c92245ee8ea73 (256x128): the front layout mapped by Street12-NX's placement of its front photo
# (uniform 0.09565 from the cutout's visible box origin (56, 108), to (12, 5)).
ICON = {k: [round(0.09565 * (x - 56) + 12, 1), round(0.09565 * (y - 108) + 5, 1)] for k, (x, y) in FRONT_LAYOUT.items()}
# Select Sides in Street12-NX v1.0.0 (measured behaviour, see street12_targets.json): the icon's box moved 9 rows down,
# same size, so its belly sits on the strip quad's top row; the empty place's box 7 rows down. The colour strip
# (128x32) is a second quad: strip texel (u, v) at icon texel (STRIP_X + STRIP_S * u, STRIP_Y + STRIP_S * v).
ICON_BOX, ICON_SHIFT = (5, 14, 124, 96), 9
EMPTY_BOX = (0, 7, 92, 71)
STRIP_X, STRIP_Y, STRIP_S, STRIP_FLOOR, STRIP_TOP = 22.1, 63.5, 0.985, 82.0, 56.0
WEIGHTS = {'Minus': 0.3, 'Plus': 0.3, 'Home': 0.3, 'L': 0.5, 'R': 0.5}


def crop_to_content(m, src, margin):
    """Translate m so the warped controller sits `margin` px inside a canvas just big enough for it."""
    l, t, r, b = pf.extent(m, src)
    m = np.array([[1, 0, margin - l], [0, 1, margin - t], [0, 0, 1]]) @ m
    return m, (int(np.ceil(r - l + 2 * margin)), int(np.ceil(b - t + 2 * margin)))


def master(src, m, margin, name):
    m, canvas = crop_to_content(m, src, margin)
    im = pf.render(src, m, canvas, ss=1)
    im.save(os.path.join(OUT, name), optimize=True)
    pts = {k: [round(float(x), 1), round(float(y), 1)] for k, (x, y) in zip(PHOTO, pf.apply(m, list(PHOTO.values())))}
    return im, m, pts


def anchors(rep, extra=None):
    d = {'canvas_px': True, 'visible_box': rep['visible_box'],
         'controls': {p['name']: p['achieved'] for p in rep['points']}}
    d.update(extra or {})
    return d


def box_fit(im, size, box, zoom=1.0, valign=0.0, pts=None, src=None, pre=None):
    """`im` scaled uniformly into `box` (times zoom), centred across it, valign down its free height, resampled
    premultiplied: the placement rule Street12-NX used for its Select Sides textures. With `src` and `pre` (the
    master's own matrix), it renders straight from the source photo, so there is one resampling, not two.
    Returns (image, mapped pts)."""
    l, t, r, b = pf.visible_box(im, 1)
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / (r - l), (y1 - y0) / (b - t)) * zoom
    w, h = max(1, round((r - l) * s)), max(1, round((b - t) * s))
    ox, oy = round(x0 + ((x1 - x0) - w) / 2), round(y0 + ((y1 - y0) - h) * valign)
    m = np.array([[w / (r - l), 0, ox - l * w / (r - l)], [0, h / (b - t), oy - t * h / (b - t)], [0, 0, 1.0]])
    out = pf.render(src, m @ pre, size, ss=8) if src is not None else pf.render(im, m, size, ss=8)
    mapped = None
    if pts:
        mapped = {k: [round(float(x), 1), round(float(y), 1)] for k, (x, y) in zip(pts, pf.apply(m, list(pts.values())))}
    return out, mapped


def box_fit_alpha(im, size, box, zoom=1.0, valign=0.0):
    """The alpha of `im` scaled uniformly into `box` (times zoom), centred across it, valign down its free height:
    the placement rule Street12-NX used for its Select Sides textures."""
    im = im.crop(pf.visible_box(im, 1))
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / im.width, (y1 - y0) / im.height) * zoom
    w, h = max(1, round(im.width * s)), max(1, round(im.height * s))
    a = im.getchannel('A').resize((w, h), Image.LANCZOS)
    out = Image.new('L', size, 0)
    out.paste(a, (round(x0 + ((x1 - x0) - w) / 2), round(y0 + ((y1 - y0) - h) * valign)))
    return np.asarray(out).astype(np.float32)


def silhouette(front):
    """The Select Sides empty place (128x64): the front view's outline in light grey with a faint grain, plus the
    soft light bar the game draws beside it (measured on the game's own texture: grey about 176, alpha about 130,
    edge to 170; bar x 92-128, rows 38-57, colour 247)."""
    a = box_fit_alpha(front, (128, 64), EMPTY_BOX, zoom=0.88)
    edge = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.float32)
    rng = np.random.default_rng(12)
    out = np.zeros((64, 128, 4), np.float32)
    grain = rng.normal(0, 6, (64, 128))
    for c, base in enumerate((176, 179, 176)):
        out[..., c] = np.clip(base + grain, 0, 255)
    out[..., 3] = np.clip(a / 255 * 130 + edge / 255 * 40, 0, 172)
    bar = [2, 8, 15, 22, 32, 40, 49, 54, 57, 61, 62, 63, 62, 60, 58, 54, 46, 32, 17, 4]
    for i, al in enumerate(bar):
        out[38 + i, 92:, :3] = 247
        out[38 + i, 92:, 3] = al
    out[..., :3][out[..., 3] < 1] = 0
    return Image.fromarray(np.round(out).astype(np.uint8), 'RGBA')


def contact_sheet():
    """A public-safe preview: only the candidate images (no Street12-NX or game art), each named by its screen."""
    items = [('pro_controller_angled_top_edge_master.png', 'Angled master (loading screen / settings angle)'),
             ('pro_controller_front_rectified_master.png', 'Front master (Select Sides angle, re-projected)'),
             ('loading_screen_c5c5aa5b2918104c.png', 'Loading screen 512x256'),
             ('controller_settings_91c12ac7ab9c27f8.png', 'Customise Controls 512x256'),
             ('select_sides_icon_475c92245ee8ea73.png', 'Select Sides icon 256x128'),
             ('select_sides_empty_9d297de2f1e68c6e.png', 'Select Sides empty place 128x64'),
             ('select_sides_strip_49d1a59ed6fe3db0.png', 'Select Sides colour strip 128x32 (near white, tinted)'),
             ('preview_select_sides_strip.png', 'Select Sides: icon over its strip, four tints')]
    cell_w, cell_h = 520, 300
    sheet = Image.new('RGBA', (cell_w * 2, cell_h * 4), (32, 48, 72, 255))
    d = ImageDraw.Draw(sheet)
    for i, (name, label) in enumerate(items):
        im = Image.open(os.path.join(OUT, name))
        k = min((cell_w - 20) / im.width, (cell_h - 40) / im.height)
        k = min(k, 2.0) if im.width <= 512 else k
        im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
        x, y = (i % 2) * cell_w + 10, (i // 2) * cell_h + 10
        d.rectangle([x - 2, y - 2, x + im.width + 1, y + im.height + 1], outline=(70, 90, 120, 255))
        sheet.alpha_composite(im, (x, y))
        d.text((x, (i // 2) * cell_h + cell_h - 24), label, fill=(235, 235, 235, 255))
    sheet.save(os.path.join(OUT, 'preview_candidates_public_safe.png'), optimize=True)


def main():
    if not os.path.isfile(SRC):
        sys.exit(f'missing input {os.path.relpath(SRC, ROOT)}: extract NX-Controller-Guide-v<version>-Photo-Masters.zip '
                 '(the release asset with the eight full-resolution files; docs/asset-distribution.md), or rebuild it '
                 'with tools/cutout_white.py from Nintendo-Switch-Pro-Controller-BR.jpg (--thresh 250 --band 2)')
    os.makedirs(OUT, exist_ok=True)
    src = Image.open(SRC).convert('RGBA').rotate(180)
    reports, anchor_out = [], {}

    # 1. Angled master: the photo levelled (the rotation the loading-card fit asks for), full resolution.
    shared = [k for k in LOADING if k in PHOTO]
    m0 = pf.fit_similarity([PHOTO[k] for k in shared], [LOADING[k] for k in shared],
                           [WEIGHTS.get(k, 1.0) for k in shared])
    th = np.arctan2(m0[1, 0], m0[0, 0])
    rot = np.array([[np.cos(th), -np.sin(th), 0], [np.sin(th), np.cos(th), 0], [0, 0, 1.0]])
    ang, _, ang_pts = master(src, rot, 40, 'pro_controller_angled_top_edge_master.png')
    photo_pts = dict(PHOTO)
    anchor_out['pro_controller_angled_top_edge_master.png'] = {'controls': ang_pts, 'size': ang.size,
                                                               'rotation_deg': round(float(np.degrees(th)), 3)}

    # 2. Front master: the faceplate re-projected onto the straight-on layout, at 3x that layout's scale.
    tgt = {k: [3 * x, 3 * y] for k, (x, y) in FRONT_LAYOUT.items()}
    h = pf.fit_homography([PHOTO[k] for k in PLANAR], [tgt[k] for k in PLANAR], [1.0] * len(PLANAR))
    front, front_m, front_pts = master(src, h, 40, 'pro_controller_front_rectified_master.png')
    front_pts = {k: v for k, v in front_pts.items() if k in FRONT_LAYOUT}
    anchor_out['pro_controller_front_rectified_master.png'] = {'controls': front_pts, 'size': front.size}

    # 3. Screen textures.
    outs = [
        # Rendered from the source photo itself (one resampling); the fit levels it as the master is levelled.
        ('loading_screen_c5c5aa5b2918104c.png', src, photo_pts, LOADING, [1, 4, 408, 254], 'Loading-screen diagram'),
        ('controller_settings_91c12ac7ab9c27f8.png', src, photo_pts, SETTINGS, [1, 4, 410, 254], 'Customise Controls'),
    ]
    for fname, im, pts, targets, keep, title in outs:
        canvas = [256, 128] if 'icon' in fname else [512, 256]
        rep = pf.run_output({'name': f'{title} ({fname})', 'canvas': canvas, 'targets': targets,
                             'weights': WEIGHTS, 'model': 'similarity-inside', 'keep_inside': keep,
                             'inside_scale': 'largest',  # Street12-NX's visual size; callouts need leaders anyway
                             'out': 'generated/' + fname,
                             'preview': 'generated/fit_' + fname, 'preview_scale': 3 if canvas[0] == 512 else 5},
                            pts, im, CAND)
        reports.append(rep)
        anchor_out[fname] = anchors(rep)

    # Select Sides icon: no callouts point at it, so it follows Street12-NX's own rule (ICON_BOX, zoom 0.88,
    # top-aligned), which keeps its on-screen size; the controls' positions are reported against Street12-NX's icon.
    icon, icon_pts = box_fit(front, (256, 128), ICON_BOX, zoom=0.88, valign=0.0, pts=front_pts,
                             src=src, pre=front_m)
    icon.save(os.path.join(OUT, 'select_sides_icon_475c92245ee8ea73.png'), optimize=True)
    err = {k: round(float(np.hypot(icon_pts[k][0] - ICON[k][0], icon_pts[k][1] - ICON[k][1] - ICON_SHIFT)), 2)
           for k in ICON}
    anchor_out['select_sides_icon_475c92245ee8ea73.png'] = {'visible_box': pf.visible_box(icon),
                                                             'controls': icon_pts, 'offset_from_street12_px': err}
    print('Select Sides icon: box', pf.visible_box(icon), 'max offset vs Street12 icon', max(err.values()))

    # The player's colour strip: cut from this icon's own outline, so it meets the grips with no gap.
    origin = (STRIP_X, STRIP_Y)
    strip = hstrip.cut_strip(icon, (128, 32), origin, STRIP_S, STRIP_FLOOR, top=STRIP_TOP, pad=2.0)
    strip.save(os.path.join(OUT, 'select_sides_strip_49d1a59ed6fe3db0.png'), optimize=True)
    gap = hstrip.max_gap(icon, strip, origin, STRIP_S, STRIP_FLOOR)
    anchor_out['select_sides_strip_49d1a59ed6fe3db0.png'] = {'visible_box': pf.visible_box(strip),
                                                              'placement': {'origin': list(origin), 'scale': STRIP_S},
                                                              'max_gap_texels': gap}
    hstrip.preview(icon, strip, origin, STRIP_S, os.path.join(OUT, 'preview_select_sides_strip.png'))
    print('Select Sides strip: box', pf.visible_box(strip), 'max gap', gap)

    sil = silhouette(front)
    sil.save(os.path.join(OUT, 'select_sides_empty_9d297de2f1e68c6e.png'), optimize=True)
    anchor_out['select_sides_empty_9d297de2f1e68c6e.png'] = {'visible_box': pf.visible_box(sil)}

    with open(os.path.join(OUT, 'anchors.json'), 'w', encoding='utf-8', newline='\n') as f:
        text = json.dumps(anchor_out, indent=1)
        f.write(re.sub(r'\[\s*(-?[\d.]+),\s*(-?[\d.]+)(?:,\s*(-?[\d.]+),\s*(-?[\d.]+))?\s*\]',
                       lambda m: '[' + ', '.join(g for g in m.groups() if g is not None) + ']', text) + '\n')
    contact_sheet()
    with open(os.path.join(OUT, 'fit_report.md'), 'w', encoding='utf-8', newline='\n') as f:
        f.write('# Fit of the candidate views to Street12-NX control positions\n\n'
                'Targets: control centres of Street12-NX\'s console-verified textures. Achieved: where the candidate '
                'puts the same control. Model `similarity-inside` at the largest scale that fits: no distortion, the '
                'whole controller inside the box Street12-NX used, at Street12-NX\'s visual size.\n\n')
        f.write('\n'.join(pf.report_text(r) for r in reports))
    for r in reports:
        print(f"{r['name']}: rms {r['rms_px']} max {r['max_px']} box {r['visible_box']} inside={r.get('inside')}")


if __name__ == '__main__':
    main()
