# SPDX-License-Identifier: BSD-3-Clause
"""Prepare the maintainer's Gemini-generated Pro Controller images as Street12-NX texture candidates.

Inputs (git-ignored, private until approved):
  assets/controllers/candidates/gemini-generated/View1..4.png  untouched originals (verified by SHA-256)
  examples/controller-diagram/gemini_landmarks.json            control centres measured on the masters
  assets/controllers/street12/derived-dds/decoded-png/*.png    Street12-NX's console-verified textures (optional:
                                                               used to refine and verify the fit; never copied)
Outputs:
  assets/controllers/candidates/gemini-cleaned/   ViewN_clean.png (tools/clean_alpha.py) + reports
  assets/controllers/candidates/gemini-textures/  the six Street12-NX texture candidates (PNG + A8R8G8B8 DDS),
                                                  anchors.json, alignment_report.md, previews
  assets/controllers/candidates/gemini-templates/ reusable diagram templates and example screens (no game art)

Placement: the masters are never stretched or squashed. Angled textures use one uniform scale and one offset
(tools/diagram_fit.py fit_uniform), refined by cross-correlating each control against the console-verified texture
(tools/photo_fit.py match_offsets). Leader lines are recomputed one by one from the game's fixed markers to the new
control positions. Select Sides follows Street12-NX's own box rule.

Run: python examples/controller-diagram/make_gemini_street12_textures.py [--skip-clean]
"""
import argparse
import hashlib
import json
import math
import os
import re
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
import clean_alpha  # noqa: E402
import diagram_fit as df  # noqa: E402
import make_assets as ma  # noqa: E402
import photo_fit as pf  # noqa: E402
from nxci_dds import write_dds_bgra  # noqa: E402
import make_street12_candidate_views as s12  # noqa: E402  (Street12-NX target positions)

CAND = os.path.join(ROOT, 'assets', 'controllers', 'candidates')
GEN, CLEAN = os.path.join(CAND, 'gemini-generated'), os.path.join(CAND, 'gemini-cleaned')
TEX, TPL = os.path.join(CAND, 'gemini-textures'), os.path.join(CAND, 'gemini-templates')
S12 = os.path.join(ROOT, 'assets', 'controllers', 'street12', 'derived-dds', 'decoded-png')

ORIGINALS = {  # the maintainer's files as received (2026-12-14); they are never written
    'View1.png': '44ec6ad04c621399c299777f678ece74d01f6728867e896f6db71d753cb2cba1',
    'View2.png': '8b11820d196278189a363daa720751798b824625a2dfe260ef2f23d8deb92aa1',
    'View3.png': '92636e8e1e1bc247206690835cef4bb83d54ff864681851f6094ad04fa26fd68',
    'View4.png': 'c5623479aac12f21a22f7f4539f06223188f6d8d9b00c56d4c2307bd05724404',
}
TOL = 4.5  # Street12-NX's callout criterion (Customise Controls: every marker within 4.5 px of its distance)
# The game's fixed callout markers that needed leaders on Street12-NX (texture px; marker centre, the control the
# line must reach, Street12-NX's endpoint on its own picture, and the rim radius the line stops at).
LEADERS = {
    'manual': [('Move Player', (25.5, 170.0), 'LS', (85.1, 146.5), 35.0),
               ('Tactics', (93.5, 205.0), 'Dpad', (121.0, 180.5), 9.0),
               ('Through Pass / Rush GK', (353.5, 124.0), 'X', (319.9, 131.2), 15.0)],
    'advanced': [('Tactics', (93.5, 205.0), 'Dpad', (121.0, 180.5), 9.0),
                 ('Through Pass / Rush GK', (353.5, 124.0), 'X', (319.9, 131.2), 15.0)],
}
LEADER_RGBA = (226, 178, 15, 255)  # the callouts' own colour, measured by Street12-NX on a 720p console capture
TOUCHING = ['ZL', 'ZR', 'L', 'R', 'Y', 'A', 'B']  # loading-card markers that touch their controls without a leader
CUSTOMISE = ['A', 'B', 'X', 'Y']  # Customise Controls' face-button markers
RADIUS = {'A': 9, 'B': 9, 'X': 9, 'Y': 9, 'Minus': 6, 'Plus': 6, 'Home': 6, 'Capture': 6, 'LS': 14, 'RS': 14,
          'Dpad': 13, 'L': 10, 'R': 10, 'ZL': 10, 'ZR': 10}  # approximate control radii in 512x256 texture px


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def compact_json(obj):
    text = json.dumps(obj, indent=1)
    return re.sub(r'\[\s*(-?[\d.]+),\s*(-?[\d.]+)(?:,\s*(-?[\d.]+),\s*(-?[\d.]+))?\s*\]',
                  lambda m: '[' + ', '.join(g for g in m.groups() if g is not None) + ']', text) + '\n'


def matrix(s, tx, ty):
    return np.array([[s, 0, tx], [0, s, ty], [0, 0, 1.0]])


def fit_angled(src, land, targets, keep, ref):
    """Uniform fit (no rotation, no distortion), kept inside `keep`, refined against the reference texture."""
    names = [n for n in targets if n in land]
    w = [s12.WEIGHTS.get(n, 1.0) for n in names]
    s, tx, ty = df.fit_uniform([land[n] for n in names], [targets[n] for n in names], w)
    s, tx, ty = df.constrain_inside(s, tx, ty, src.getchannel('A').getbbox(), keep)
    m = matrix(s, tx, ty)
    log = []
    if ref is not None:
        for _ in range(4):
            im = pf.render(src, m, ref.size, 8)
            off = pf.match_offsets(ref, im, {n: targets[n] for n in names})
            p = np.array([targets[n] for n in names], float)
            d = np.array([off[n][:2] for n in names])
            log.append(float(np.sqrt(np.average((d ** 2).sum(1), weights=w))))
            s2, tx2, ty2 = df.fit_uniform((p + d).tolist(), p.tolist(), w)
            m = matrix(s2, tx2, ty2) @ m
    return m, names, w, log


def verify(src, m, ref, targets, names):
    """Per control: where the candidate draws it vs the console-verified position (cross-correlation if the
    reference texture is present, else the landmark prediction)."""
    im = pf.render(src, m, ref.size if ref is not None else (512, 256), 8)
    out = {}
    if ref is not None:
        off = pf.match_offsets(ref, im, {n: targets[n] for n in names})
        for n in names:
            dx, dy, sc = off[n]
            out[n] = {'target': targets[n], 'drawn_at': [round(targets[n][0] + dx, 2), round(targets[n][1] + dy, 2)],
                      'error_px': round(math.hypot(dx, dy), 2), 'correlation': round(sc, 3), 'method': 'ncc'}
    return im, out


def draw_leaders(im, lines):
    """Dashed leaders in the callout style, drawn with solid 2x2 pixels at the texture's own size (4 px on, 2 px
    off, starting 6.4 px from the marker's centre, stopping at the control's rim), so DXT blocks keep them."""
    o = np.asarray(im).copy()
    for (mx, my), (cx, cy), rim in lines:
        length = math.hypot(cx - mx, cy - my)
        ux, uy = (cx - mx) / length, (cy - my) / length
        t, stop = 6.4, length - rim
        while t < stop:
            e = min(t + 4.0, stop)
            for k in range(int((e - t) * 4) + 1):
                q = t + (e - t) * k / max(1, int((e - t) * 4))
                x, y = mx + ux * q, my + uy * q
                yi, xi = int(round(y - 0.5)), int(round(x - 0.5))
                o[yi:yi + 2, xi:xi + 2] = LEADER_RGBA
            t = e + 2.0
    return Image.fromarray(o, 'RGBA')


def leader_plan(variant, offsets, placed):
    """New leader endpoints, one per callout: Street12-NX's endpoint moved by the measured displacement of its
    control in the candidate. Reports length, whether the marker already reaches without a leader, and any
    other control the line passes over."""
    plan = []
    for label, marker, ctrl, old_end, rim in LEADERS[variant]:
        dx, dy = offsets.get(ctrl, (0.0, 0.0))
        end = (old_end[0] + dx, old_end[1] + dy)
        length = math.dist(marker, end)
        crossings = [o for o, p in placed.items() if o != ctrl and o in RADIUS and
                     ma._segment_hits(marker, end, p, RADIUS[o] * 0.8)]
        plan.append({'callout': label, 'marker': list(marker), 'control': ctrl,
                     'endpoint': [round(end[0], 2), round(end[1], 2)], 'rim': rim,
                     'leader_length_px': round(length - rim - 6.4, 1),
                     'needs_leader': length - rim > 6.4 + TOL, 'crosses': crossings})
    return plan


def box_fit(im, size, box, zoom, valign):
    l, t, r, b = pf.visible_box(im, 1)
    x0, y0, x1, y1 = box
    s = min((x1 - x0) / (r - l), (y1 - y0) / (b - t)) * zoom
    w, h = max(1, round((r - l) * s)), max(1, round((b - t) * s))
    ox, oy = round(x0 + ((x1 - x0) - w) / 2), round(y0 + ((y1 - y0) - h) * valign)
    return np.array([[w / (r - l), 0, ox - l * w / (r - l)], [0, h / (b - t), oy - t * h / (b - t)], [0, 0, 1.0]])


def silhouette(front):
    """Select Sides empty place (128x64), in the game's measured style (as make_street12_candidate_views.py)."""
    m = box_fit(front, (128, 64), (0, 0, 92, 64), 0.88, 0.0)
    return _style(np.asarray(pf.render(front, m, (128, 64), 8).getchannel('A')).astype(np.float32))


def _style(a):
    from PIL import ImageFilter
    edge = np.asarray(Image.fromarray(a.astype(np.uint8)).filter(ImageFilter.FIND_EDGES)).astype(np.float32)
    rng = np.random.default_rng(12)
    out = np.zeros((64, 128, 4), np.float32)
    grain = rng.normal(0, 6, (64, 128))
    for c, base in enumerate((176, 179, 176)):
        out[..., c] = np.clip(base + grain, 0, 255)
    out[..., 3] = np.clip(a / 255 * 130 + edge / 255 * 40, 0, 172)
    for i, al in enumerate([2, 8, 15, 22, 32, 40, 49, 54, 57, 61, 62, 63, 62, 60, 58, 54, 46, 32, 17, 4]):
        out[38 + i, 92:, :3] = 247
        out[38 + i, 92:, 3] = al
    out[..., :3][out[..., 3] < 1] = 0
    return Image.fromarray(np.round(out).astype(np.uint8), 'RGBA')


def save_texture(im, name, out=None, dxt5=False):
    out = out or TEX
    im.save(os.path.join(out, name + '.png'), optimize=True)
    write_dds_bgra(os.path.join(out, name + '.dds'), im)
    if dxt5:  # the format Street12-NX's loader expects (tools/dxt5.py)
        import dxt5 as bc3
        data = bc3.write_dds_dxt5(os.path.join(out, name + '.dxt5.dds'), im)
        return bc3.check(im, data)
    return None


def before_after(pairs, path, scale=2):
    """Private comparison: Street12-NX's texture | candidate | candidate with the console-verified positions (yellow
    crosses) and where the candidate draws each control (green circles)."""
    rows = []
    for old, new, marks in pairs:
        k = scale * (512 // new.width) if new.width < 512 else scale
        cells = []
        for i, im in enumerate((old, new, new)):
            bg = Image.new('RGBA', im.size, (32, 48, 72, 255))
            if im is not None:
                bg.alpha_composite(im)
            c = bg.resize((im.width * k, im.height * k), Image.LANCZOS)
            if i == 2:
                d = ImageDraw.Draw(c)
                for t, a in marks:
                    d.line([(t[0] * k - 6, t[1] * k), (t[0] * k + 6, t[1] * k)], fill=(255, 210, 0), width=2)
                    d.line([(t[0] * k, t[1] * k - 6), (t[0] * k, t[1] * k + 6)], fill=(255, 210, 0), width=2)
                    d.ellipse([a[0] * k - 4, a[1] * k - 4, a[0] * k + 4, a[1] * k + 4], outline=(0, 255, 140), width=2)
            cells.append(c)
        row = Image.new('RGBA', (sum(c.width for c in cells) + 20, cells[0].height), (0, 0, 0, 255))
        x = 0
        for c in cells:
            row.alpha_composite(c, (x, 0))
            x += c.width + 10
        rows.append(row)
    sheet = Image.new('RGBA', (max(r.width for r in rows), sum(r.height for r in rows) + 10 * len(rows)), (0, 0, 0, 255))
    y = 0
    for r in rows:
        sheet.alpha_composite(r, (0, y))
        y += r.height + 10
    sheet.save(path, optimize=True)


def examples(view4, l4, view3, tpl=None, front_controls=None, prefix='gemini'):
    """Example screens with no game art (the masters keep their own rights status): a loading card, a controls page and a player-selection screen,
    built from the cleaned masters and the guide's Kenney glyphs. Also 2:1 diagram templates with anchors."""
    TPL = tpl or globals()['TPL']  # noqa: N806
    os.makedirs(TPL, exist_ok=True)
    anchors = {}
    # Diagram templates: the masters placed uniformly in fixed canvases (no stretch), with their control anchors.
    for name, im, land, canvas in ((f'{prefix}_angled_diagram_2048x1024', view4, l4, (2048, 1024)),
                                   (f'{prefix}_front_diagram_1536x1152', view3, None, (1536, 1152))):
        m = box_fit(im, canvas, (0, 0) + canvas, 0.94, 0.5)
        out = pf.render(im, m, canvas, 2)
        out.save(os.path.join(TPL, name + '.png'), optimize=True)
        pts = land if land is not None else (front_controls or LAND['View3']['controls'])
        anchors[name + '.png'] = {'canvas': list(canvas), 'controls': {
            k: [round(float(x), 1), round(float(y), 1)] for k, (x, y) in zip(pts, pf.apply(m, list(pts.values())))}}
    # Loading-card example (1280x720): the angled view, eight callouts in the template's rows, Kenney glyphs.
    W, H = 1280, 720
    m = box_fit(view4, (W, H), (350, 150, 940, 560), 1.0, 0.5)
    ctrl = {k: tuple(pf.apply(m, [v])[0]) for k, v in l4.items()}
    card = Image.new('RGBA', (W, H), (38, 41, 46, 255))
    d = ImageDraw.Draw(card)
    d.rectangle([0, 0, W, 100], fill=(24, 26, 29, 255))
    d.text((64, 30), 'CONTROLS  -  BASIC OFFENCE', font=ma.font(40), fill=ma.LETTER)
    card.alpha_composite(pf.render(view4, m, (W, H), 2))
    names = {'LStick': 'LS', 'DPad': 'Dpad'}
    rim = {'ZL': 26, 'ZR': 26, 'LS': 40, 'Dpad': 34, 'X': 20, 'A': 20, 'B': 20, 'Y': 20}  # leader stops here
    # Visible control radii in View4 pixels (face buttons ~70, stick wells ~150, D-pad ~125, ZL/ZR labels ~90),
    # scaled to the card, for the crossing check.
    size = {k: v * m[0, 0] for k, v in {'ZL': 90, 'ZR': 90, 'LS': 150, 'Dpad': 125, 'X': 70, 'A': 70, 'B': 70,
                                         'Y': 70, 'L': 70, 'R': 70, 'Plus': 45, 'Minus': 45, 'Home': 45,
                                         'Capture': 40, 'RS': 150}.items()}
    rows = {'Street Ball Control': 160, 'Move Player': 330, 'Tactics': 520, 'Sprint': 160, 'Lob Pass': 322,
            'Through Pass': 370, 'Shoot': 422, 'Pass': 490}
    callouts = []
    for label, c, side, _ in ma.CALLOUTS:
        c2 = names.get(c, c)
        mx, y = (310 if side == 'left' else 990), rows[label]
        cx, cy = ctrl[c2]
        # Y sits behind X, A and B seen from the right, and the A-B gap (18 px) is narrower than a button: its
        # leader runs along its row above the face buttons, then straight down to Y (an elbow).
        def route(y):
            via = [] if label != 'Lob Pass' else [(cx, y)]
            px, py = via[-1] if via else (mx, y)
            dist = math.hypot(cx - px, cy - py)
            end = (cx - (cx - px) / dist * rim[c2], cy - (cy - py) / dist * rim[c2])
            path = [(mx, y)] + via + [end]
            hits = sorted({o for o in size if o != c2 for a_, b_ in zip(path, path[1:])
                           if ma._segment_hits(a_, b_, ctrl[o], size[o])})
            return end, path, hits
        end, path, crosses = route(y)
        if crosses and label == 'Lob Pass':  # another picture's geometry: look for a clear row above the face buttons
            taken = [rows[o] for o in rows if o != label and dict((c[0], c[2]) for c in ma.CALLOUTS)[o] == side]
            for y2 in range(int(ctrl['ZR'][1]) + 30, int(cy), 2):
                if all(abs(y2 - t) >= 40 for t in taken) and not route(y2)[2]:
                    y = rows[label] = y2
                    end, path, crosses = route(y)
                    break
        d.line(path, fill=ma.ACCENT, width=3, joint='curve')
        d.rectangle([mx - 6, y - 6, mx + 6, y + 6], fill=ma.ACCENT)
        ft = ma.font(24)
        tw = d.textbbox((0, 0), label, font=ft)[2]
        gx, tx = ma.label_slots(side, mx, tw)
        d.text((tx, y), label, font=ft, fill=ma.LETTER, anchor='lm')
        card.alpha_composite(ma.kenney(ma.GLYPH[c], 40), (int(gx), int(y - 20)))
        callouts.append({'label': label, 'control': c2, 'marker': [mx, y], 'path': [[round(px_, 1), round(py_, 1)] for px_, py_ in path],
                         'crosses': crosses})
    d.text((64, H - 50), 'Example only: placeholder labels. Real cards must name the button each action uses '
           '(tools/check_controls.py).', font=ma.font(18, False), fill=(170, 170, 170, 255))
    card.save(os.path.join(TPL, 'example_loading_screen_1280x720.png'), optimize=True)
    anchors['example_loading_screen_1280x720.png'] = {'callouts': callouts}
    # Controls-page example: rows of action, Kenney glyph and the angled view with numbered dots.
    page = Image.new('RGBA', (W, H), (30, 32, 36, 255))
    d = ImageDraw.Draw(page)
    d.text((64, 40), 'Controls', font=ma.font(44), fill=ma.LETTER)
    d.text((64, 100), 'Preset: Classic        Prompts: Nintendo', font=ma.font(22, False), fill=(190, 190, 190, 255))
    rows2 = [('Pass', 'B'), ('Shoot', 'A'), ('Through Pass', 'X'), ('Lob Pass', 'Y'), ('Sprint', 'ZR'),
             ('Street Ball Control', 'ZL'), ('Move Player', 'LS'), ('Tactics', 'Dpad')]
    m2 = box_fit(view4, (W, H), (560, 150, 1230, 600), 1.0, 0.5)
    page.alpha_composite(pf.render(view4, m2, (W, H), 2))
    c2p = {k: tuple(pf.apply(m2, [v])[0]) for k, v in l4.items()}
    glyph = {'B': 'switch_button_b', 'A': 'switch_button_a', 'X': 'switch_button_x', 'Y': 'switch_button_y',
             'ZR': 'switch_button_zr', 'ZL': 'switch_button_zl', 'LS': 'switch_stick_l', 'Dpad': 'switch_dpad_left'}
    for i, (label, c) in enumerate(rows2):
        y = 180 + i * 56
        d.rounded_rectangle([64, y - 22, 500, y + 22], radius=8, fill=(44, 47, 53, 255))
        d.text((120, y), label, font=ma.font(24), fill=ma.LETTER, anchor='lm')
        page.alpha_composite(ma.kenney(glyph[c], 36), (444, y - 18))
        d.ellipse([72, y - 14, 100, y + 14], fill=ma.ACCENT)
        d.text((86, y), str(i + 1), font=ma.font(18), fill=(20, 20, 20, 255), anchor='mm')
        x, yy = c2p[c]
        d.ellipse([x - 13, yy - 13, x + 13, yy + 13], outline=ma.ACCENT, width=3)
        d.text((x + 16, yy - 16), str(i + 1), font=ma.font(18), fill=ma.ACCENT, anchor='lm')
    page.alpha_composite(ma.kenney('switch_button_a', 32), (64, H - 70))
    d.text((104, H - 54), 'Select', font=ma.font(22), fill=ma.LETTER, anchor='lm')
    page.alpha_composite(ma.kenney('switch_button_b', 32), (200, H - 70))
    d.text((240, H - 54), 'Back', font=ma.font(22), fill=ma.LETTER, anchor='lm')
    page.save(os.path.join(TPL, 'example_controller_settings_1280x720.png'), optimize=True)
    # Player-selection example: four places, two joined (front view) and two empty (silhouette).
    sel = Image.new('RGBA', (W, H), (26, 30, 38, 255))
    d = ImageDraw.Draw(sel)
    d.text((W / 2, 70), 'Select Sides', font=ma.font(44), fill=ma.LETTER, anchor='mm')
    icon = pf.render(view3, box_fit(view3, (240, 180), (10, 10, 230, 170), 1.0, 0.5), (240, 180), 4)
    sil = silhouette(view3).resize((256, 128), Image.LANCZOS)
    colours = [(220, 60, 60), (60, 120, 230), (60, 190, 90), (230, 190, 40)]
    for i in range(4):
        x0 = 100 + i * 280
        d.rounded_rectangle([x0, 160, x0 + 240, 560], radius=16, fill=(40, 45, 56, 255))
        d.text((x0 + 120, 195), f'P{i + 1}', font=ma.font(30), fill=colours[i], anchor='mm')
        if i < 2:
            sel.alpha_composite(icon, (x0, 250))
            d.rectangle([x0 + 40, 440, x0 + 200, 452], fill=colours[i])
            d.text((x0 + 120, 500), 'Ready', font=ma.font(24), fill=ma.LETTER, anchor='mm')
        else:
            sel.alpha_composite(sil.crop((0, 0, 182, 128)), (x0 + 29, 280))
            d.text((x0 + 120, 500), 'Press A to join', font=ma.font(20, False), fill=(190, 190, 190, 255), anchor='mm')
    sel.save(os.path.join(TPL, 'example_select_sides_1280x720.png'), optimize=True)
    with open(os.path.join(TPL, 'anchors.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact_json(anchors))
    return anchors


LAND = json.load(open(os.path.join(HERE, 'gemini_landmarks.json'), encoding='utf-8'))['views']


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--skip-clean', action='store_true', help='reuse gemini-cleaned/ if present')
    a = ap.parse_args()
    for name, digest in ORIGINALS.items():
        got = sha(os.path.join(GEN, name))
        if got != digest:
            sys.exit(f'{name}: SHA-256 {got} differs from the recorded original; stop (originals must stay untouched)')
    os.makedirs(CLEAN, exist_ok=True)
    os.makedirs(TEX, exist_ok=True)
    for v in ('View1', 'View2', 'View3', 'View4'):
        out = os.path.join(CLEAN, f'{v}_clean.png')
        if a.skip_clean and os.path.exists(out):
            continue
        im, rep = clean_alpha.clean(Image.open(os.path.join(GEN, f'{v}.png')))
        im.save(out, optimize=True)
        json.dump(rep, open(os.path.join(CLEAN, f'{v}_clean.report.json'), 'w', encoding='utf-8'), indent=1)
    view4 = Image.open(os.path.join(CLEAN, 'View4_clean.png')).convert('RGBA')
    view3 = Image.open(os.path.join(CLEAN, 'View3_clean.png')).convert('RGBA')
    l4 = LAND['View4']['controls']

    def ref(name):
        p = os.path.join(S12, name)
        return Image.open(p).convert('RGBA') if os.path.exists(p) else None

    report, anchors, pairs = [], {}, []
    # Loading screens (and the Manual / Advanced variants) and Customise Controls.
    for key, tex, targets, keep in (('loading', 'c5c5aa5b2918104c', s12.LOADING, (408, 256)),
                                    ('settings', '91c12ac7ab9c27f8', s12.SETTINGS, (414, 256))):
        r = ref(tex + '.png')
        m, names, w, log = fit_angled(view4, l4, targets, keep, r)
        im, checks = verify(view4, m, r, targets, names)
        placed = {k: [round(float(x), 2), round(float(y), 2)] for k, (x, y) in zip(l4, pf.apply(m, list(l4.values())))}
        entry = {'texture': tex, 'scale': round(m[0, 0], 6), 'offset': [round(m[0, 2], 2), round(m[1, 2], 2)],
                 'visible_box': pf.visible_box(im), 'refinement_rms_by_iteration': [round(x, 2) for x in log],
                 'controls': checks}
        if key == 'loading':
            save_texture(im, 'loading_screen_c5c5aa5b2918104c')
            offsets = {n: (c['drawn_at'][0] - c['target'][0], c['drawn_at'][1] - c['target'][1]) for n, c in checks.items()}
            entry['touching_markers'] = {n: checks[n]['error_px'] <= TOL for n in TOUCHING if n in checks}
            pairs.append((r, im, [(checks[n]['target'], checks[n]['drawn_at']) for n in checks]))
            for variant, fname in (('manual', 'in_game_manual_c5c5aa5b2918104c.manual'),
                                   ('advanced', 'advanced_cards_c5c5aa5b2918104c.advanced')):
                plan = leader_plan(variant, offsets, placed)
                vim = draw_leaders(im, [(p['marker'], p['endpoint'], p['rim']) for p in plan if p['needs_leader']])
                save_texture(vim, fname)
                entry[variant + '_leaders'] = plan
                vr = ref(f'c5c5aa5b2918104c.{variant}.png')
                pairs.append((vr, vim, [(p['marker'], p['endpoint']) for p in plan]))
                anchors[fname + '.png'] = {'controls': placed, 'leaders': plan}
            anchors['loading_screen_c5c5aa5b2918104c.png'] = {'controls': placed}
        else:
            save_texture(im, 'customise_controls_91c12ac7ab9c27f8')
            entry['customise_markers'] = {n: checks[n]['error_px'] <= TOL for n in CUSTOMISE if n in checks}
            pairs.append((r, im, [(checks[n]['target'], checks[n]['drawn_at']) for n in checks]))
            anchors['customise_controls_91c12ac7ab9c27f8.png'] = {'controls': placed}
        report.append(entry)
    # Select Sides icon (front view, Street12-NX's box rule) and the empty-place silhouette.
    m3 = box_fit(view3, (256, 128), (5, 5, 124, 87), 0.88, 0.0)
    icon = pf.render(view3, m3, (256, 128), 8)
    save_texture(icon, 'select_sides_icon_475c92245ee8ea73')
    l3 = LAND['View3']['controls']
    icon_pts = {k: [round(float(x), 2), round(float(y), 2)] for k, (x, y) in zip(l3, pf.apply(m3, list(l3.values())))}
    r = ref('475c92245ee8ea73.png')
    ichecks = {}
    if r is not None:
        off = pf.match_offsets(r, icon, {n: s12.ICON[n] for n in s12.ICON}, radius=5, search=6)
        ichecks = {n: {'target': s12.ICON[n], 'error_px': round(math.hypot(o[0], o[1]), 2), 'correlation': round(o[2], 3)}
                   for n, o in off.items()}
    pairs.append((r, icon, [(s12.ICON[n], icon_pts[n]) for n in s12.ICON if n in icon_pts]))
    report.append({'texture': '475c92245ee8ea73', 'visible_box': pf.visible_box(icon),
                   'street12_visible_box': [12, 5, 116, 77], 'controls': ichecks})
    anchors['select_sides_icon_475c92245ee8ea73.png'] = {'controls': icon_pts}
    sil = silhouette(view3)
    save_texture(sil, 'select_sides_empty_9d297de2f1e68c6e')
    pairs.append((ref('9d297de2f1e68c6e.png'), sil, []))
    report.append({'texture': '9d297de2f1e68c6e', 'visible_box': pf.visible_box(sil),
                   'street12_visible_box': [6, 0, 128, 57]})
    # Master anchors.
    for v in ('View1', 'View2', 'View3', 'View4'):
        anchors[f'{v}_clean.png'] = {'size': LAND[v]['size'], 'precision_px': LAND[v]['precision_px'],
                                     'controls': LAND[v]['controls']}
    with open(os.path.join(TEX, 'anchors.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact_json(anchors))
    with open(os.path.join(TEX, 'alignment_report.json'), 'w', encoding='utf-8', newline='\n') as f:
        f.write(compact_json(report))
    if all(p[0] is not None for p in pairs):
        before_after(pairs, os.path.join(TEX, 'before_after_street12_vs_gemini_PRIVATE.png'))
    examples(view4, l4, view3)
    # Candidate textures only (no Street12-NX pixels; see the README for their own rights status).
    names = ['loading_screen_c5c5aa5b2918104c', 'in_game_manual_c5c5aa5b2918104c.manual',
             'advanced_cards_c5c5aa5b2918104c.advanced', 'customise_controls_91c12ac7ab9c27f8',
             'select_sides_icon_475c92245ee8ea73', 'select_sides_empty_9d297de2f1e68c6e']
    sheet = Image.new('RGBA', (1060, 3 * 300), (32, 48, 72, 255))
    d = ImageDraw.Draw(sheet)
    for i, n in enumerate(names):
        im = Image.open(os.path.join(TEX, n + '.png'))
        k = 1 if im.width == 512 else (2 if im.width == 256 else 3)
        im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
        x, y = (i % 2) * 530 + 9, (i // 2) * 300 + 8
        d.rectangle([x - 1, y - 1, x + im.width, y + im.height], outline=(70, 90, 120, 255))
        sheet.alpha_composite(im, (x, y))
        d.text((x, (i // 2) * 300 + 272), n + '.png', fill=(235, 235, 235, 255))
    sheet.save(os.path.join(TEX, 'preview_textures_candidates_only.png'), optimize=True)
    for e in report:
        errs = [c['error_px'] for c in e.get('controls', {}).values()]
        print(e['texture'], 'box', e['visible_box'], 'max error %.2f' % max(errs) if errs else '')


if __name__ == '__main__':
    main()
