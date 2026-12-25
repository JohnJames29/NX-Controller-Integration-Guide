# SPDX-License-Identifier: BSD-3-Clause
"""Build the guide's photographic loading-card example (README / docs figure) with a callout for every gameplay
button.

  python examples/controller-diagram/make_photo_loading_card.py            # card only (from the public picture)
  python examples/controller-diagram/make_photo_loading_card.py --publish  # also re-derive the public picture

Picture: assets/controllers/pro-controller-angled/pro_controller_angled.png, the maintainer-approved Gemini View1
(made from Evan-Amos's public-domain photographs only), halved from the git-ignored
candidates/gemini-pd-cleaned/View1_clean.png by --publish, which also paints out the Nintendo Switch logo and
wordmark (paint_out). Its control centres are in anchors.json beside it.
Output: assets/previews/loading_screen_example.png and assets/previews/loading_screen_example.callouts.json.

Every leader stops at its control's rim and must cross no other control and no other leader (checked: the script
stops otherwise); a leader that cannot run straight is an elbow (along its row, then straight to the control). Home and Capture are system buttons
and get no callout. Labels are placeholders.
"""
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools')]
import make_assets as ma  # noqa: E402
import photo_fit as pf  # noqa: E402

PIC_DIR = os.path.join(ROOT, 'assets', 'controllers', 'pro-controller-angled')
PIC = os.path.join(PIC_DIR, 'pro_controller_angled.png')
MASTER = os.path.join(ROOT, 'assets', 'controllers', 'candidates', 'gemini-pd-cleaned', 'View1_clean.png')
LANDMARKS = os.path.join(HERE, 'gemini_pd_landmarks.json')
OUT = os.path.join(ROOT, 'assets', 'previews', 'loading_screen_example.png')

W, H = 1280, 720
BOX = (380, 180, 900, 640)       # the controller's visible box is fitted inside this, uniformly
MARKER_X = {'left': 350, 'right': 930}
ROW_GAP = 46                     # minimum distance between two rows on one side (40 px glyphs)
# (label, control, side, Kenney glyph, row y on the card, elbow). Each row names the physical button that performs
# it. Plus and Y sit behind other controls seen from the right, so their leaders run along a row above the face
# buttons, then straight down (Plus's corridor above Y's, so they never cross).
CALLOUTS = [
    ('Street Ball Control', 'ZL', 'left', 'switch_button_zl', 240, False),
    ('Call for Pass', 'L', 'left', 'switch_button_l', 320, False),
    ('Change Camera', 'Minus', 'left', 'switch_button_minus', 366, False),
    ('Move Player', 'LS', 'left', 'switch_stick_l', 430, False),
    ('Tactics', 'Dpad', 'left', 'switch_dpad_left', 510, False),
    ('Pause', 'Plus', 'right', 'switch_button_plus', 180, True),
    ('Lob Pass', 'Y', 'right', 'switch_button_y', 226, True),
    ('Sprint', 'ZR', 'right', 'switch_button_zr', 272, False),
    ('Trick Modifier', 'R', 'right', 'switch_button_r', 318, False),
    ('Through Pass', 'X', 'right', 'switch_button_x', 364, False),
    ('Shoot', 'A', 'right', 'switch_button_a', 420, False),
    ('Pass', 'B', 'right', 'switch_button_b', 466, False),
    ('Skill Moves', 'RS', 'right', 'switch_stick_r', 512, False),
]
# Visible radius of each control in the public picture's pixels (half of View1's): leaders stop there and must not
# come within it for any other control.
RADIUS = {'ZL': 30, 'ZR': 30, 'L': 22, 'R': 22, 'Minus': 22, 'Plus': 22, 'Home': 22, 'Capture': 20, 'LS': 75,
          'RS': 75, 'Dpad': 62, 'X': 35, 'A': 35, 'B': 35, 'Y': 35}


# The Nintendo Switch logo and wordmark are painted out of the public picture (picture px, after halving).
LOGO_BOXES = [(536, 303, 630, 388), (514, 386, 650, 430)]  # Joy-Con logo; NINTENDO SWITCH wordmark
GRAIN = (636, 306, 680, 344)                                 # plain faceplate right of the logo


def paint_out(im, boxes=LOGO_BOXES, iters=4000):
    """Replace the boxes with a smooth (harmonic) fill that meets the faceplate around them, plus the faceplate's fine
    grain borrowed from GRAIN, so no logo shape and no smooth patch remain."""
    a = np.asarray(im.convert('RGBA')).astype(np.float32)
    mask = np.zeros(a.shape[:2], bool)
    for x0, y0, x1, y1 in boxes:
        mask[y0:y1, x0:x1] = True
    ys, xs = np.where(mask)
    y0, y1, x0, x1 = ys.min() - 2, ys.max() + 3, xs.min() - 2, xs.max() + 3
    reg, m = a[y0:y1, x0:x1, :3].copy(), mask[y0:y1, x0:x1]
    for r in range(reg.shape[0]):  # start: each row blended between its unmasked ends
        keep, fill = np.where(~m[r])[0], np.where(m[r])[0]
        reg[r, fill] = np.stack([np.interp(fill, keep, reg[r, keep, c]) for c in range(3)], 1)
    for _ in range(iters):
        avg = (np.roll(reg, 1, 0) + np.roll(reg, -1, 0) + np.roll(reg, 1, 1) + np.roll(reg, -1, 1)) / 4
        reg[m] = avg[m]
    src = im.crop(GRAIN).convert('RGB')
    grain = np.asarray(src).astype(np.float32) - np.asarray(src.filter(ImageFilter.GaussianBlur(2))).astype(np.float32)
    tile = np.clip(grain, -4, 4)  # fine grain only, no edges from the sample
    tile = np.concatenate([tile, tile[:, ::-1]], 1)
    tile = np.concatenate([tile, tile[::-1]], 0)
    reps = (-(-reg.shape[0] // tile.shape[0]), -(-reg.shape[1] // tile.shape[1]), 1)
    reg[m] += np.tile(tile, reps)[:reg.shape[0], :reg.shape[1]][m]
    a[y0:y1, x0:x1, :3] = reg
    return Image.fromarray(a.round().clip(0, 255).astype(np.uint8), 'RGBA')


def publish():
    """Halve the approved master into the public folder, paint out the logo and write the anchors."""
    im = Image.open(MASTER).convert('RGBA')
    paint_out(im.resize((im.width // 2, im.height // 2), Image.LANCZOS)).save(PIC, optimize=True)
    view = json.load(open(LANDMARKS, encoding='utf-8'))['views']['View1']
    anchors = {'file': os.path.basename(PIC), 'size': [im.width // 2, im.height // 2],
               'controls': {k: [x / 2, y / 2] for k, (x, y) in view['controls'].items() if k != 'Logo'}}
    with open(os.path.join(PIC_DIR, 'anchors.json'), 'w', encoding='utf-8', newline='\n') as f:
        json.dump(anchors, f, indent=1)
        f.write('\n')


def _cross(p, q, r, s):
    """True if segments pq and rs properly intersect."""
    def o(a, b, c):
        return (b[0] - a[0]) * (c[1] - a[1]) - (b[1] - a[1]) * (c[0] - a[0])
    return o(p, q, r) * o(p, q, s) < 0 and o(r, s, p) * o(r, s, q) < 0


def layout(controls, vis):
    """vis: the picture's visible box. Returns (matrix, items): items = dicts with label, control, side, glyph, marker, path (polyline from the
    marker to the control's rim) and crosses (controls the path passes over: must be empty)."""
    l, t, r, b = vis
    x0, y0, x1, y1 = BOX
    s = min((x1 - x0) / (r - l), (y1 - y0) / (b - t))
    ox, oy = x0 + ((x1 - x0) - (r - l) * s) / 2 - l * s, y0 + ((y1 - y0) - (b - t) * s) / 2 - t * s
    m = [[s, 0, ox], [0, s, oy], [0, 0, 1.0]]
    ctr = {k: (x * s + ox, y * s + oy) for k, (x, y) in controls.items()}
    rad = {k: RADIUS[k] * s for k in RADIUS}
    placed = []
    for label, c, side, glyph, y, elbow in CALLOUTS:
        mx, (cx, cy) = MARKER_X[side], ctr[c]
        pts = [(mx, y)] + ([(cx, y)] if elbow else [])
        px, py = pts[-1]
        d = math.hypot(cx - px, cy - py)
        path = pts + [(cx - (cx - px) / d * (rad[c] + 3), cy - (cy - py) / d * (rad[c] + 3))]
        segs = list(zip(path, path[1:]))
        crosses = sorted({o for o in rad if o != c for a, b2 in segs if ma._segment_hits(a, b2, ctr[o], rad[o] + 2)}
                         | {it['label'] for it in placed for a, b2 in segs
                            for p, q in zip(it['path'], it['path'][1:]) if _cross(a, b2, p, q)})
        placed.append({'label': label, 'control': c, 'side': side, 'glyph': glyph, 'marker': [mx, y], 'path': path,
                       'crosses': crosses})
    placed.sort(key=lambda it: (it['side'], it['marker'][1]))
    return m, placed


def card():
    pic = Image.open(PIC).convert('RGBA')
    anchors = json.load(open(os.path.join(PIC_DIR, 'anchors.json'), encoding='utf-8'))
    m, items = layout(anchors['controls'], pf.visible_box(pic, 1))
    im = Image.new('RGBA', (W, H), (38, 41, 46, 255))
    d = ImageDraw.Draw(im)
    d.rectangle([0, 0, W, 100], fill=(24, 26, 29, 255))
    d.text((64, 30), 'CONTROLS  -  BASIC OFFENCE', font=ma.font(40), fill=ma.LETTER)
    im.alpha_composite(pf.render(pic, np.array(m), (W, H), 4))
    ft = ma.font(22)
    for it in items:
        mx, y = it['marker']
        d.line(it['path'], fill=ma.ACCENT, width=3, joint='curve')
        d.rectangle([mx - 6, y - 6, mx + 6, y + 6], fill=ma.ACCENT)
        tw = d.textbbox((0, 0), it['label'], font=ft)[2]
        gx, tx = ma.label_slots(it['side'], mx, tw)
        d.text((tx, y), it['label'], font=ft, fill=ma.LETTER, anchor='lm')
        im.alpha_composite(ma.kenney(it['glyph'], 40), (int(gx), int(y - 20)))
    d.text((64, H - 50), 'Example: placeholder labels. Every line names the button that performs the action '
           '(tools/check_controls.py).', font=ma.font(18, False), fill=(170, 170, 170, 255))
    im.convert('RGB').save(OUT, optimize=True)
    with open(os.path.splitext(OUT)[0] + '.callouts.json', 'w', encoding='utf-8', newline='\n') as f:
        json.dump([{**it, 'path': [[round(x, 1), round(y, 1)] for x, y in it['path']]} for it in items], f, indent=1)
        f.write('\n')
    return items


def main(argv):
    if argv not in ([], ['--publish']):
        sys.exit(__doc__)
    if argv:
        publish()
    items = card()
    bad = [f"{it['label']} crosses {it['crosses']}" for it in items if it['crosses']]
    rows = {side: sorted(it['marker'][1] for it in items if it['side'] == side) for side in MARKER_X}
    bad += [f'{side} rows {r} closer than {ROW_GAP} px' for side, r in rows.items()
            if any(b - a < ROW_GAP for a, b in zip(r, r[1:]))]
    if bad:
        sys.exit('layout problems: ' + '; '.join(bad))
    for it in items:
        print(f"{it['side']:5} {it['marker'][1]:4} {it['control']:5} {it['label']}"
              f"{'  (elbow)' if len(it['path']) > 2 else ''}")


if __name__ == '__main__':
    main(sys.argv[1:])
