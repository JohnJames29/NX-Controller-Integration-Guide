# SPDX-License-Identifier: BSD-3-Clause
"""Prepare the public-domain-reference Gemini images (made from Evan-Amos's photographs only) as Street12-NX texture
candidates: the preferred realistic set, pending rights approval.

Inputs (git-ignored):
  assets/controllers/candidates/gemini-public-domain-reference/View1.png (shoulder-facing), View2.png (front)
  examples/controller-diagram/gemini_pd_landmarks.json   control centres measured on the masters
  examples/controller-diagram/street12_targets.json      Street12-NX's console-verified control positions (numbers)
Outputs:
  candidates/gemini-pd-cleaned/    ViewN_clean.png + cleaning reports
  candidates/gemini-pd-textures/   six texture candidates: PNG, A8R8G8B8 .dds and DXT5 .dxt5.dds; anchors.json,
                                   alignment_report.{json,md}; previews
  candidates/gemini-pd-templates/  diagram templates and example screens

Placement: one uniform scale and offset fitted to Street12-NX's control positions by landmarks
(tools/diagram_fit.py), kept inside Street12-NX's region. The images are NOT forced onto the geometry of Nintendo's
photographs: no cross-correlation refinement against Street12-NX's textures, no distortion. Each callout is then
checked individually: Street12-NX's known leaders are recomputed to the new control positions, and every callout
that touched its control must still land on that control's surface (mapped back into the master: on the controller,
nearest control = the intended one, by a clear margin); otherwise it gets its own leader.

Run: python examples/controller-diagram/make_gemini_pd_textures.py [--skip-clean]
"""
import argparse
import json
import math
import os
import sys

import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
import clean_alpha  # noqa: E402
import diagram_fit as df  # noqa: E402
import make_assets as ma  # noqa: E402
import make_gemini_street12_textures as g  # noqa: E402  (shared helpers: leaders, box rule, silhouette, examples)
import photo_fit as pf  # noqa: E402

C = os.path.join(ROOT, 'assets', 'controllers', 'candidates')
GEN, CLEAN = os.path.join(C, 'gemini-public-domain-reference'), os.path.join(C, 'gemini-pd-cleaned')
TEX, TPL = os.path.join(C, 'gemini-pd-textures'), os.path.join(C, 'gemini-pd-templates')
S12 = os.path.join(ROOT, 'assets', 'controllers', 'street12', 'derived-dds', 'decoded-png')
ORIGINALS = {'View1.png': '80e81a5c868f321e820cba7ad6ca104d7389d955b0184f03ab5c99270bdad0f0',
             'View2.png': '6573b3431c3dbc8333a43444255a336eaad1d7be47a7d90cd95cf568a1b158a9'}
LAND = json.load(open(os.path.join(HERE, 'gemini_pd_landmarks.json'), encoding='utf-8'))['views']
TGT = json.load(open(os.path.join(HERE, 'street12_targets.json'), encoding='utf-8'))
WEIGHTS = {'Minus': 0.3, 'Plus': 0.3, 'Home': 0.3, 'Capture': 0.3, 'L': 0.5, 'R': 0.5, 'DpadLeft': 0.0}
RADIUS = g.RADIUS  # approximate control radii in 512x256 texture px (for crossing checks)


def placement(src, land, tex):
    t = TGT[tex]
    names = [n for n in t['controls'] if n in land and WEIGHTS.get(n, 1.0) > 0]
    w = [WEIGHTS.get(n, 1.0) for n in names]
    s, tx, ty = df.fit_uniform([land[n] for n in names], [t['controls'][n] for n in names], w)
    kw, kh = t['keep_inside']  # keep a 2 px margin from every texture edge (filtering, DXT blocks)
    s, tx, ty = df.constrain_inside(s, tx - 2, ty - 2, src.getchannel('A').getbbox(), (kw - 4, kh - 4))
    tx, ty = tx + 2, ty + 2
    m = g.matrix(s, tx, ty)
    placed = {k: [round(float(x), 2), round(float(y), 2)] for k, (x, y) in zip(land, pf.apply(m, list(land.values())))}
    errors = {n: round(math.dist(placed[n], t['controls'][n]), 2) for n in t['controls'] if n in placed}
    return m, placed, errors


# Visible half-size of each control in master pixels (View1), for "does the callout land on it" checks.
SURFACE = {'A': 70, 'B': 70, 'X': 70, 'Y': 70, 'ZL': 150, 'ZR': 150, 'L': 130, 'R': 130}


def lands_on(point, m, land, alpha, intended):
    """Where does a callout that ends at `point` (texture px) land on the new picture? Mapped back into the master:
    on the controller (alpha), the nearest control, the margin to the next one, and whether that is the intended
    control's surface."""
    inv = np.linalg.inv(m)
    sx, sy = pf.apply(inv, [point])[0]
    near = sorted((math.dist((sx, sy), land[k]), k) for k in land if k not in ('Logo', 'DpadLeft'))
    on_body = 0 <= int(sy) < alpha.shape[0] and 0 <= int(sx) < alpha.shape[1] and alpha[int(sy), int(sx)] >= 128
    ok = on_body and near[0][1] == intended and near[1][0] >= 1.5 * near[0][0] and near[0][0] <= SURFACE.get(intended, 70)
    return {'on_controller': bool(on_body), 'nearest': near[0][1], 'distance_master_px': round(near[0][0], 1),
            'next': near[1][1], 'margin_ratio': round(near[1][0] / max(near[0][0], 1e-6), 2), 'lands_on_intended': bool(ok)}


def leaders_for(tex_targets, placed, m, land, alpha, variant=None):
    """(1) Street12-NX's known leader callouts: each endpoint moved by its control's displacement in the candidate.
    (2) Every callout that touched its control on Street12-NX: does its end (Street12-NX's control position) still
    land on the intended control's surface in the new picture? If not, a leader from there to the new position."""
    plan, checks = [], {}
    for label, marker, ctrl, old_end, rim in (TGT['leaders'].get(variant, []) if variant else []):
        d = np.subtract(placed[ctrl], tex_targets[ctrl])
        end = (float(old_end[0] + d[0]), float(old_end[1] + d[1]))
        plan.append({'callout': label, 'kind': 'known leader, recomputed', 'marker': list(marker), 'control': ctrl,
                     'endpoint': [round(end[0], 2), round(end[1], 2)], 'rim': rim})
    touching = TGT['customise_markers'] if variant == 'customise' else TGT['touching_markers']
    covered = {p['control'] for p in plan}
    for ctrl in touching:
        if ctrl in covered:
            continue
        chk = lands_on(tex_targets[ctrl], m, land, alpha, ctrl)
        checks[ctrl] = chk
        if not chk['lands_on_intended']:
            plan.append({'callout': f'{ctrl} callout', 'kind': 'new leader (callout end no longer on its control)',
                         'marker': list(tex_targets[ctrl]), 'control': ctrl, 'endpoint': placed[ctrl],
                         'rim': RADIUS.get(ctrl, 9) - 2, 'start_offset': 0.0})
    for p in plan:
        length = math.dist(p['marker'], p['endpoint'])
        p['leader_length_px'] = round(length - p['rim'] - p.get('start_offset', 6.4), 1)
        p['needs_leader'] = p['leader_length_px'] > 0
        p['crosses'] = [o for o, q in placed.items() if o not in (p['control'], 'Logo', 'DpadLeft') and o in RADIUS
                        and ma._segment_hits(p['marker'], p['endpoint'], q, RADIUS[o] * 0.8)]
    return plan, checks


def draw(im, plan):
    lines = [(p['marker'], p['endpoint'], p['rim']) for p in plan if p['needs_leader'] and p.get('start_offset', 6.4) == 6.4]
    out = g.draw_leaders(im, lines)
    # Leaders that start at a control's old position (no marker square there): start at the old centre itself.
    extra = [(p['marker'], p['endpoint'], p['rim']) for p in plan if p['needs_leader'] and p.get('start_offset') == 0.0]
    if extra:
        o = np.asarray(out).copy()
        for (mx, my), (cx, cy), rim in extra:
            length = math.hypot(cx - mx, cy - my)
            ux, uy = (cx - mx) / length, (cy - my) / length
            t = 0.0
            while t < length - rim:
                e = min(t + 4.0, length - rim)
                for k in range(int((e - t) * 4) + 1):
                    q = t + (e - t) * k / max(1, int((e - t) * 4))
                    yi, xi = int(round(my + uy * q - 0.5)), int(round(mx + ux * q - 0.5))
                    o[yi:yi + 2, xi:xi + 2] = g.LEADER_RGBA
                t = e + 2.0
        out = Image.fromarray(o, 'RGBA')
    return out


def ncc_check(ref_name, im, placed):
    """Optional cross-check against the Street12-NX texture (only reported, never used to move the picture)."""
    p = os.path.join(S12, ref_name)
    if not os.path.exists(p):
        return {}
    ref = Image.open(p).convert('RGBA')
    pts = {n: TGT[ref_name.split('.')[0]]['controls'][n] for n in ('A', 'B', 'X', 'Y', 'Dpad', 'LS', 'RS')}
    off = pf.match_offsets(ref, im, pts)
    return {n: {'appearance_offset_px': round(math.hypot(o[0], o[1]), 2), 'correlation': round(o[2], 3)}
            for n, o in off.items()}


def main():
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument('--skip-clean', action='store_true')
    a = ap.parse_args()
    for name, digest in ORIGINALS.items():
        got = g.sha(os.path.join(GEN, name))
        if got != digest:
            sys.exit(f'{name}: SHA-256 {got} differs from the recorded original; stop')
    for d in (CLEAN, TEX, TPL):
        os.makedirs(d, exist_ok=True)
    for v in ('View1', 'View2'):
        out = os.path.join(CLEAN, f'{v}_clean.png')
        if not (a.skip_clean and os.path.exists(out)):
            im, rep = clean_alpha.clean(Image.open(os.path.join(GEN, f'{v}.png')))
            im.save(out, optimize=True)
            json.dump(rep, open(os.path.join(CLEAN, f'{v}_clean.report.json'), 'w', encoding='utf-8'), indent=1)
    shoulder = Image.open(os.path.join(CLEAN, 'View1_clean.png')).convert('RGBA')
    front = Image.open(os.path.join(CLEAN, 'View2_clean.png')).convert('RGBA')
    l1, l2 = LAND['View1']['controls'], LAND['View2']['controls']
    report, anchors, pairs, dxt = [], {}, [], {}

    for tex, base_name, variants in (('c5c5aa5b2918104c', 'loading_screen_c5c5aa5b2918104c',
                                      [('manual', 'in_game_manual_c5c5aa5b2918104c.manual'),
                                       ('advanced', 'advanced_cards_c5c5aa5b2918104c.advanced')]),
                                     ('91c12ac7ab9c27f8', 'customise_controls_91c12ac7ab9c27f8', [])):
        m, placed, errors = placement(shoulder, l1, tex)
        im = pf.render(shoulder, m, tuple(TGT[tex]['size']), 8)
        t = TGT[tex]['controls']
        alpha = np.asarray(shoulder.getchannel('A'))
        base_plan, callout_checks = leaders_for(t, placed, m, l1, alpha,
                                                'customise' if tex == '91c12ac7ab9c27f8' else 'base')
        base_im = draw(im, base_plan)
        dxt[base_name] = g.save_texture(base_im, base_name, TEX, dxt5=True)
        anchors[base_name + '.png'] = {'controls': placed, 'leaders': base_plan}
        entry = {'texture': base_name, 'scale': round(float(m[0, 0]), 6), 'offset': [round(float(m[0, 2]), 2), round(float(m[1, 2]), 2)],
                 'visible_box': pf.visible_box(im), 'control_errors_px': errors, 'leaders': base_plan,
                 'callout_landing': callout_checks,
                 'ncc_cross_check_vs_street12': ncc_check(tex + '.png', im, placed)}
        ref = os.path.join(S12, tex + '.png')
        pairs.append((Image.open(ref).convert('RGBA') if os.path.exists(ref) else None, base_im,
                      [(t[n], placed[n]) for n in t if n in placed]))
        for variant, fname in variants:
            plan, _ = leaders_for(t, placed, m, l1, alpha, variant)
            vim = draw(im, plan)
            dxt[fname] = g.save_texture(vim, fname, TEX, dxt5=True)
            anchors[fname + '.png'] = {'controls': placed, 'leaders': plan}
            entry[variant + '_leaders'] = plan
            vref = os.path.join(S12, f'{tex}.{variant}.png')
            pairs.append((Image.open(vref).convert('RGBA') if os.path.exists(vref) else None, vim,
                          [(p['marker'], p['endpoint']) for p in plan]))
        report.append(entry)

    # Select Sides: Street12-NX's own placement rule with the front view.
    rule = TGT['475c92245ee8ea73']['placement_rule']
    m3 = g.box_fit(front, (256, 128), tuple(rule['box']), rule['zoom'], rule['valign'])
    icon = pf.render(front, m3, (256, 128), 8)
    dxt['select_sides_icon_475c92245ee8ea73'] = g.save_texture(icon, 'select_sides_icon_475c92245ee8ea73', TEX, dxt5=True)
    icon_pts = {k: [round(float(x), 2), round(float(y), 2)] for k, (x, y) in zip(l2, pf.apply(m3, list(l2.values())))}
    anchors['select_sides_icon_475c92245ee8ea73.png'] = {'controls': icon_pts}
    report.append({'texture': 'select_sides_icon_475c92245ee8ea73', 'visible_box': pf.visible_box(icon),
                   'street12_visible_box': TGT['475c92245ee8ea73']['street12_visible_box']})
    r = os.path.join(S12, '475c92245ee8ea73.png')
    pairs.append((Image.open(r).convert('RGBA') if os.path.exists(r) else None, icon, []))
    sil = g.silhouette(front)
    dxt['select_sides_empty_9d297de2f1e68c6e'] = g.save_texture(sil, 'select_sides_empty_9d297de2f1e68c6e', TEX, dxt5=True)
    report.append({'texture': 'select_sides_empty_9d297de2f1e68c6e', 'visible_box': pf.visible_box(sil),
                   'street12_visible_box': TGT['9d297de2f1e68c6e']['street12_visible_box']})
    r = os.path.join(S12, '9d297de2f1e68c6e.png')
    pairs.append((Image.open(r).convert('RGBA') if os.path.exists(r) else None, sil, []))
    for e in report:
        e['dxt5_quality'] = dxt.get(e['texture'])
    for v in ('View1', 'View2'):
        anchors[f'{v}_clean.png'] = {'size': LAND[v]['size'], 'precision_px': LAND[v]['precision_px'],
                                     'controls': LAND[v]['controls']}
    open(os.path.join(TEX, 'anchors.json'), 'w', encoding='utf-8', newline='\n').write(g.compact_json(anchors))
    open(os.path.join(TEX, 'alignment_report.json'), 'w', encoding='utf-8', newline='\n').write(g.compact_json(report))
    write_report_md(report)
    if all(p[0] is not None for p in pairs):
        g.before_after(pairs, os.path.join(TEX, 'before_after_street12_vs_gemini_pd_PRIVATE.png'))
    g.examples(shoulder, l1, front, tpl=TPL, front_controls=l2, prefix='gemini_pd')
    candidate_comparison()
    for e in report:
        errs = e.get('control_errors_px', {})
        print(e['texture'], 'box', e['visible_box'], 'max err %.2f' % max(errs.values()) if errs else '',
              'leaders', sum(p['needs_leader'] for k in ('leaders', 'manual_leaders', 'advanced_leaders')
                             for p in e.get(k, [])), 'dxt5', e.get('dxt5_quality'))


def write_report_md(report):
    lines = ['# Texture alignment: public-domain-reference Gemini masters vs Street12-NX', '',
             'Placement: uniform scale + offset by landmarks (no distortion, no forcing onto Nintendo-photo geometry). '
             f"Tolerance {TGT['tolerance_px']} px. Errors: candidate control position minus Street12-NX's.", '']
    fmt = lambda v: [round(float(x), 2) for x in v]  # noqa: E731
    for e in report:
        lines += [f"## {e['texture']}", '', f"Visible box {e['visible_box']}" +
                  (f"; Street12-NX's {e['street12_visible_box']}" if 'street12_visible_box' in e else '') +
                  (f"; scale {e['scale']}, offset {fmt(e['offset'])}" if 'scale' in e else '') +
                  (f"; DXT5 {e['dxt5_quality']}" if e.get('dxt5_quality') else ''), '']
        if e.get('control_errors_px'):
            lines += ['| Control | Error px |', '|---|---|'] + [f'| {k} | {v} |' for k, v in e['control_errors_px'].items()] + ['']
        if e.get('callout_landing'):
            lines += ['| Touching callout | lands on | distance (master px) | next control | margin | OK |', '|---|---|---|---|---|---|']
            lines += [f"| {k} | {v['nearest']} | {v['distance_master_px']} | {v['next']} | {v['margin_ratio']} | "
                      f"{'yes' if v['lands_on_intended'] else 'NO: leader added'} |" for k, v in e['callout_landing'].items()] + ['']
        for key in ('leaders', 'manual_leaders', 'advanced_leaders'):
            if e.get(key):
                lines += [f'| {key} callout | kind | marker | endpoint | length px | crosses |', '|---|---|---|---|---|---|']
                lines += [f"| {p['callout']} | {p['kind']} | {tuple(p['marker'])} | {tuple(p['endpoint'])} | "
                          f"{p['leader_length_px']} | {', '.join(p['crosses']) or 'none'} |" for p in e[key]] + ['']
    open(os.path.join(TEX, 'alignment_report.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines))


def candidate_comparison():
    """Previous vs new candidates in each screen's layout (Evan-Amos views, previous Gemini, new Gemini).
    Contains no Street12-NX pixels; the previous Gemini textures are restricted, so the sheet stays private too."""
    sets = [('Evan-Amos (public domain) views', os.path.join(C, 'generated'),
             ['loading_screen_c5c5aa5b2918104c', 'controller_settings_91c12ac7ab9c27f8',
              'select_sides_icon_475c92245ee8ea73', 'select_sides_empty_9d297de2f1e68c6e']),
            ('Previous Gemini (restricted)', os.path.join(C, 'gemini-textures'),
             ['in_game_manual_c5c5aa5b2918104c.manual', 'customise_controls_91c12ac7ab9c27f8',
              'select_sides_icon_475c92245ee8ea73', 'select_sides_empty_9d297de2f1e68c6e']),
            ('New Gemini, public-domain references (preferred)', TEX,
             ['in_game_manual_c5c5aa5b2918104c.manual', 'customise_controls_91c12ac7ab9c27f8',
              'select_sides_icon_475c92245ee8ea73', 'select_sides_empty_9d297de2f1e68c6e'])]
    cols = ['Loading / Manual 512x256', 'Customise Controls 512x256', 'Select Sides icon 256x128 (x2)',
            'Empty place 128x64 (x4)']
    cw, ch = 520, 280
    sheet = Image.new('RGBA', (300 + cw * 4, 40 + ch * len(sets)), (24, 30, 40, 255))
    d = ImageDraw.Draw(sheet)
    for j, c in enumerate(cols):
        d.text((300 + j * cw + 6, 12), c, fill=(230, 230, 230, 255), font=ma.font(18))
    for i, (label, folder, names) in enumerate(sets):
        for k, part in enumerate(label.split(', ')):
            d.text((10, 40 + i * ch + ch // 2 - 12 + k * 22), part, fill=(230, 230, 230, 255), font=ma.font(16))
        for j, n in enumerate(names):
            p = os.path.join(folder, n + '.png')
            if not os.path.exists(p):
                continue
            im = Image.open(p).convert('RGBA')
            k = 512 // im.width
            im = im.resize((im.width * k, im.height * k), Image.LANCZOS)
            bg = Image.new('RGBA', im.size, (40, 56, 80, 255))
            bg.alpha_composite(im)
            sheet.alpha_composite(bg, (300 + j * cw, 40 + i * ch + 10))
    sheet.save(os.path.join(TEX, 'compare_candidates_PRIVATE.png'), optimize=True)


if __name__ == '__main__':
    main()
