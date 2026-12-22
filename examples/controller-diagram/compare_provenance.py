# SPDX-License-Identifier: BSD-3-Clause
"""Similarity of the public-domain-reference Gemini masters to every other controller image in the guide.

Writes assets/controllers/candidates/gemini-pd-textures/provenance_similarity.{json,md}. The numbers are evidence
for a rights review, not a legal test (see tools/image_similarity.py).
Run: python examples/controller-diagram/compare_provenance.py
"""
import json
import os
import sys

from PIL import Image

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
sys.path[:0] = [os.path.join(ROOT, 'tools'), HERE]
import image_similarity as sim  # noqa: E402
import make_street12_candidate_views as s12  # noqa: E402

C = os.path.join(ROOT, 'assets', 'controllers', 'candidates')
S12 = os.path.join(ROOT, 'assets', 'controllers', 'street12', 'prepared')
PD = json.load(open(os.path.join(HERE, 'gemini_pd_landmarks.json'), encoding='utf-8'))['views']
PREV = json.load(open(os.path.join(HERE, 'gemini_landmarks.json'), encoding='utf-8'))['views']


def gen_anchor(name):
    p = os.path.join(C, 'generated', 'anchors.json')
    return json.load(open(p, encoding='utf-8')).get(name, {}).get('controls') if os.path.exists(p) else None


REFERENCES = {  # label: (path, rotate degrees, landmarks, group)
    'Evan-Amos BR (rotated 180 deg), public domain': (os.path.join(C, 'commons-evan-amos', 'pro_controller_br_cutout.png'), 180, s12.PHOTO, 'Evan-Amos'),
    'Evan-Amos FL, public domain': (os.path.join(C, 'commons-evan-amos', 'pro_controller_angled_cutout.png'), 0, None, 'Evan-Amos'),
    'Evan-Amos BR re-projected front (guide)': (os.path.join(C, 'generated', 'pro_controller_front_rectified_master.png'), 0, gen_anchor('pro_controller_front_rectified_master.png'), 'Evan-Amos'),
    'Street12-NX angled photo (Nintendo)': (os.path.join(S12, 'pro_controller_angled_cutout.png'), 0, s12.LOADING, 'Street12-NX'),
    'Street12-NX front photo (Nintendo)': (os.path.join(S12, 'pro_controller_front_cutout.png'), 0, s12.FRONT_LAYOUT, 'Street12-NX'),
    'Previous Gemini View4 (angled)': (os.path.join(C, 'gemini-cleaned', 'View4_clean.png'), 0, PREV['View4']['controls'], 'Previous Gemini'),
    'Previous Gemini View3 (front)': (os.path.join(C, 'gemini-cleaned', 'View3_clean.png'), 0, PREV['View3']['controls'], 'Previous Gemini'),
    'Previous Gemini View1': (os.path.join(C, 'gemini-cleaned', 'View1_clean.png'), 0, PREV['View1']['controls'], 'Previous Gemini'),
    'Previous Gemini View2': (os.path.join(C, 'gemini-cleaned', 'View2_clean.png'), 0, PREV['View2']['controls'], 'Previous Gemini'),
}
SUBJECTS = {'New View1 (shoulder-facing)': ('View1', ['Evan-Amos BR (rotated 180 deg), public domain', 'Evan-Amos FL, public domain',
                                                      'Street12-NX angled photo (Nintendo)', 'Previous Gemini View4 (angled)',
                                                      'Previous Gemini View1']),
            'New View2 (front-facing)': ('View2', ['Evan-Amos BR re-projected front (guide)', 'Evan-Amos FL, public domain',
                                                   'Street12-NX front photo (Nintendo)', 'Previous Gemini View3 (front)',
                                                   'Previous Gemini View2'])}


CALIBRATION = [  # (label, a, rot a, landmarks a, b) to read the numbers against
    ('Known near-replica: previous Gemini View4 vs Street12-NX angled photo', 'Previous Gemini View4 (angled)', 'Street12-NX angled photo (Nintendo)'),
    ('Known near-replica: previous Gemini View3 vs Street12-NX front photo', 'Previous Gemini View3 (front)', 'Street12-NX front photo (Nintendo)'),
    ('Independent photographers, same product and angle: Evan-Amos BR vs Street12-NX angled photo', 'Evan-Amos BR (rotated 180 deg), public domain', 'Street12-NX angled photo (Nintendo)'),
    ('Independent photographers, same product, front: Evan-Amos re-projected front vs Street12-NX front photo', 'Evan-Amos BR re-projected front (guide)', 'Street12-NX front photo (Nintendo)'),
]


def load(label):
    path, rot, land, _ = REFERENCES[label]
    im = Image.open(path)
    return (im.rotate(rot) if rot else im), land


def main():
    need = [os.path.join(C, 'commons-evan-amos', 'pro_controller_br_cutout.png'),
            os.path.join(C, 'commons-evan-amos', 'pro_controller_angled_cutout.png'),
            os.path.join(C, 'generated', 'pro_controller_front_rectified_master.png')]
    missing = [os.path.relpath(p, ROOT) for p in need if not os.path.isfile(p)]
    if missing:
        sys.exit(f'missing {missing}: extract NX-Controller-Guide-v<version>-Photo-Masters.zip (docs/asset-distribution.md). '
                 'This script also needs the private Gemini and Street12-NX folders (Private package).')
    out, lines ={}, ['# Similarity of the public-domain-reference Gemini masters', '',
                      'Evidence for a rights review, **not a legal test**: honest photographs of the same product from '
                      'the same angle also score high. Method: `tools/image_similarity.py`.', '',
                      '| Subject | Compared with | Silhouette IoU | Grey NCC | Edge NCC | dHash distance (of 64) | '
                      'Layout RMS % | Aspect ratio (subject / other) |', '|---|---|---|---|---|---|---|---|']
    for subj, (view, refs) in SUBJECTS.items():
        a = Image.open(os.path.join(C, 'gemini-pd-cleaned', f'{view}_clean.png'))
        out[subj] = {}
        for r in refs:
            path, rot, land, _ = REFERENCES[r]
            if not os.path.exists(path):
                continue
            b = Image.open(path)
            if rot:
                b = b.rotate(rot)
            res = sim.compare(a, b, PD[view]['controls'], land)
            out[subj][r] = res
            lines.append(f"| {subj} | {r} | {res['silhouette_iou']} | {res['grey_ncc']} | {res['edge_ncc']} | "
                         f"{res['dhash_distance']} | {res.get('layout_rms_pct', '-')} | "
                         f"{res['aspect_ratio_a']} / {res['aspect_ratio_b']} |")
    lines += ['', '## Calibration pairs', '', '| Pair | Silhouette IoU | Grey NCC | Edge NCC | dHash distance | Layout RMS % |',
              '|---|---|---|---|---|---|']
    out['calibration'] = {}
    for label, ra, rb in CALIBRATION:
        if not all(os.path.exists(REFERENCES[r][0]) for r in (ra, rb)):
            continue
        (a, la), (b, lb) = load(ra), load(rb)
        res = sim.compare(a, b, la, lb)
        out['calibration'][label] = res
        lines.append(f"| {label} | {res['silhouette_iou']} | {res['grey_ncc']} | {res['edge_ncc']} | "
                     f"{res['dhash_distance']} | {res.get('layout_rms_pct', '-')} |")
    dst = os.path.join(C, 'gemini-pd-textures')
    os.makedirs(dst, exist_ok=True)
    json.dump(out, open(os.path.join(dst, 'provenance_similarity.json'), 'w', encoding='utf-8'), indent=1)
    open(os.path.join(dst, 'provenance_similarity.md'), 'w', encoding='utf-8', newline='\n').write('\n'.join(lines) + '\n')
    print('\n'.join(lines))


if __name__ == '__main__':
    main()
