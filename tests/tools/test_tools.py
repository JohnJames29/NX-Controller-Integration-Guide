# SPDX-License-Identifier: BSD-3-Clause
"""Unit tests for the Python asset tools: python -m unittest discover -s tests/tools (needs Pillow + NumPy)."""
import copy
import math
import json
import os
import sys
import tempfile
import unittest

ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
sys.path.insert(0, os.path.join(ROOT, 'tools'))

import numpy  # noqa: E402
from PIL import Image, ImageDraw  # noqa: E402

import check_controls  # noqa: E402
import clean_alpha  # noqa: E402
import cutout_white  # noqa: E402
import validate_controller_assets as vca  # noqa: E402
import diagram_fit  # noqa: E402
import highlight_strip  # noqa: E402
import dxt5  # noqa: E402
import image_similarity  # noqa: E402
import photo_fit  # noqa: E402
import prompt_fit  # noqa: E402

MANIFEST = os.path.join(ROOT, 'examples', 'instructional-screens', 'controls.example.json')


def disc(size, box):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    ImageDraw.Draw(im).ellipse([box[0], box[1], box[2] - 1, box[3] - 1], fill=(255, 255, 255, 255))
    return im


class PromptFit(unittest.TestCase):
    def test_visible_box_ignores_canvas(self):
        self.assertEqual(prompt_fit.visible_box(disc((32, 32), (3, 2, 27, 26))), (3, 2, 27, 26))

    def test_fit_matches_original_box_and_keeps_aspect(self):
        icon = disc((128, 128), (4, 4, 124, 124))
        out = prompt_fit.fit(icon, (32, 32), (3, 2, 27, 26))
        self.assertEqual(out.size, (32, 32))
        self.assertEqual(prompt_fit.visible_box(out), (3, 2, 27, 26))

    def test_wide_box_does_not_stretch(self):
        icon = disc((128, 128), (0, 0, 128, 128))
        out = prompt_fit.fit(icon, (64, 32), (2, 2, 30, 20), 'height')
        x0, y0, x1, y1 = prompt_fit.visible_box(out)
        self.assertAlmostEqual((x1 - x0) / (y1 - y0), 1.0, delta=0.12)  # still round
        self.assertEqual(y1 - y0, 18)

    def test_scale_doubles_coordinates(self):
        icon = disc((128, 128), (0, 0, 128, 128))
        out = prompt_fit.fit(icon, (64, 64), (6, 4, 54, 52))
        self.assertEqual(prompt_fit.visible_box(out), (6, 4, 54, 52))

    def test_cli_writes_png_and_dds(self):
        with tempfile.TemporaryDirectory() as d:
            orig, icon = os.path.join(d, 'o.png'), os.path.join(d, 'i.png')
            disc((32, 32), (3, 2, 27, 26)).save(orig)
            disc((128, 128), (0, 0, 128, 128)).save(icon)
            rc = prompt_fit.main(['--original', orig, '--icon', icon, '--out', os.path.join(d, 'r.png'),
                                  '--scale', '2', '--dds', os.path.join(d, 'r.dds'), '--preview', os.path.join(d, 'p.png')])
            self.assertEqual(rc, 0)
            self.assertEqual(Image.open(os.path.join(d, 'r.png')).size, (64, 64))
            with open(os.path.join(d, 'r.dds'), 'rb') as f:
                self.assertEqual(f.read(4), b'DDS ')
            self.assertEqual(Image.open(os.path.join(d, 'r.dds')).size, (64, 64))  # Pillow reads it back


class DiagramFit(unittest.TestCase):
    def test_recovers_known_transform(self):
        src = [(0, 0), (100, 0), (0, 50), (80, 40)]
        dst = [(0.5 * x + 10, 0.5 * y + 20) for x, y in src]
        s, tx, ty = diagram_fit.fit_uniform(src, dst, [1] * 4)
        self.assertAlmostEqual(s, 0.5)
        self.assertAlmostEqual(tx, 10)
        self.assertAlmostEqual(ty, 20)

    def test_example_spec_runs(self):
        with open(os.path.join(ROOT, 'examples', 'controller-diagram', 'fit_spec.example.json')) as f:
            spec = json.load(f)
        r = diagram_fit.run(spec, os.path.join(ROOT, 'examples', 'controller-diagram'))
        self.assertGreater(r['scale'], 0)
        self.assertTrue(all(v >= 0 for v in r['residuals'].values()))
        x0, y0, x1, y1 = r['image'].getchannel('A').getbbox()
        self.assertLessEqual(r['tx'] + r['scale'] * x1, 512 + 1e-6)  # visible box kept inside
        self.assertGreaterEqual(r['tx'] + r['scale'] * x0, -1e-6)


class CheckControls(unittest.TestCase):
    def load(self):
        with open(MANIFEST, encoding='utf-8') as f:
            return json.load(f)

    def test_example_is_clean(self):
        self.assertEqual(check_controls.check(self.load()).errors, [])

    def test_wrong_letter_on_loading_screen_is_an_error(self):
        m = self.load()
        m['screens'][0]['statements'][3]['shows'] = 'A'  # "Pass" shown as A, but gameplay Pass is physical B
        errs = check_controls.check(m).errors
        self.assertTrue(any('must press B' in e[2] for e in errs))

    def test_xbox_word_in_text_is_an_error(self):
        m = self.load()
        m['screens'][0]['text'].append('Hold RT to sprint')
        self.assertTrue(check_controls.check(m).errors)

    def test_menu_confirm_must_be_a(self):
        m = self.load()
        m['bindings']['menu']['FaceBottom'], m['bindings']['menu']['FaceRight'] = 'B', 'A'
        self.assertTrue(any('menu_confirm' in e[2] for e in check_controls.check(m).errors))

    def test_duplicate_physical_button_is_an_error(self):
        m = self.load()
        m['bindings']['gameplay']['TriggerR'] = 'ZL'
        self.assertTrue(any('presses both' in e[2] for e in check_controls.check(m).errors))

    def test_preset_change_is_checked(self):
        m = copy.deepcopy(self.load())
        m['screens'][2]['statements'][0]['shows'] = 'B'  # Alternate pass is FaceLeft = physical Y
        self.assertTrue(check_controls.check(m).errors)

    def test_original_xbox_white_black_aliases(self):
        m = copy.deepcopy(self.load())
        for t in m['bindings'].values():  # an original-Xbox manifest names White/Black instead of LB/RB
            t['White'], t['Black'] = t.pop('ShoulderL'), t.pop('ShoulderR')
        self.assertEqual(check_controls.check(m).errors, [])
        m['screens'][0]['statements'].append({'orig': 'Black', 'shows': 'L'})  # Black is physical R
        self.assertTrue(any('must press R' in e[2] for e in check_controls.check(m).errors))

    def test_white_black_button_words_are_foreign(self):
        m = self.load()
        m['screens'][0]['text'].append('Press the Black button to dive')
        self.assertTrue(check_controls.check(m).errors)
        m['screens'][0]['text'][-1] = 'The white team kicks off'  # an ordinary colour word is fine
        self.assertEqual(check_controls.check(m).errors, [])


class CutoutWhite(unittest.TestCase):
    def photo(self):
        im = Image.new('RGB', (80, 60), (255, 255, 255))
        d = ImageDraw.Draw(im)
        d.ellipse([10, 10, 69, 49], fill=(60, 60, 60))
        d.rectangle([35, 27, 44, 32], fill=(250, 250, 250))  # light label inside the object
        return im

    def test_background_clear_object_solid_label_kept(self):
        out = cutout_white.cutout(self.photo(), thresh=240, band=2)
        a = out.getchannel('A')
        self.assertEqual(a.getpixel((0, 0)), 0)
        self.assertEqual(a.getpixel((40, 15)), 255)
        self.assertEqual(a.getpixel((40, 30)), 255)  # enclosed light pixels are not background
        self.assertEqual(out.getpixel((40, 30))[:3], (250, 250, 250))

    def test_no_white_fringe(self):
        out = cutout_white.cutout(self.photo(), thresh=240, band=2)
        for x, y in ((10, 30), (69, 30), (40, 10)):
            r, g, b, a = out.getpixel((x, y))
            if a:
                self.assertLess(max(r, g, b), 120, (x, y, r, g, b, a))


class PhotoFit(unittest.TestCase):
    PTS = [[100, 100], [400, 120], [380, 300], [120, 280], [250, 200]]

    def warp(self, m):
        return photo_fit.apply(m, self.PTS).tolist()

    def test_similarity_recovers_scale_rotation_offset(self):
        th, s = 0.3, 0.25
        m = [[s * math.cos(th), -s * math.sin(th), 40], [s * math.sin(th), s * math.cos(th), -7], [0, 0, 1]]
        got = photo_fit.fit_similarity(self.PTS, self.warp(m), [1] * 5)
        self.assertTrue(numpy.allclose(got, m, atol=1e-9))

    def test_affine_and_homography_recover_their_models(self):
        a = [[0.3, 0.05, 10], [-0.02, 0.2, 5], [0, 0, 1]]
        self.assertTrue(numpy.allclose(photo_fit.fit_affine(self.PTS, self.warp(a), [1] * 5), a, atol=1e-9))
        h = numpy.array([[0.9, 0.1, 30], [0.05, 1.1, -20], [1e-4, 2e-4, 1]])
        got = photo_fit.fit_homography(self.PTS, self.warp(h), [1] * 5)
        self.assertTrue(numpy.allclose(got, h, atol=1e-6))

    def photo(self):
        im = Image.new('RGBA', (200, 100), (0, 0, 0, 0))
        ImageDraw.Draw(im).ellipse([20, 20, 179, 79], fill=(60, 60, 60, 255))
        return im

    def test_render_places_premultiplied_without_fringe(self):
        m = numpy.array([[0.5, 0, 10], [0, 0.5, 5], [0, 0, 1.0]])
        out = photo_fit.render(self.photo(), m, (128, 64), ss=4)
        self.assertEqual(photo_fit.visible_box(out, 128), (20, 15, 100, 45))
        for x in range(128):
            for y in range(64):
                r, g, b, a = out.getpixel((x, y))
                if a:
                    self.assertLess(abs(r - 60), 3)

    def test_similarity_inside_keeps_whole_controller_in_box(self):
        src = self.photo()
        land = [[20, 50], [180, 50], [100, 20], [100, 80]]
        targets = [[0, 30], [300, 30], [150, -10], [150, 70]]  # asks for more than the canvas holds
        m0 = photo_fit.fit_similarity(land, targets, [1] * 4)
        m = photo_fit.fit_inside(m0, src, land, targets, [1] * 4, [2, 2, 126, 62], largest=True)
        l, t, r, b = photo_fit.extent(m, src)
        self.assertTrue(l >= 1.5 and t >= 1.5 and r <= 126.5 and b <= 62.5, (l, t, r, b))

    def test_match_offsets_finds_a_known_shift(self):
        ref = Image.new('RGBA', (80, 60), (40, 40, 40, 255))
        d = ImageDraw.Draw(ref)
        d.ellipse([30, 20, 44, 34], fill=(220, 220, 220, 255))
        d.rectangle([10, 40, 18, 48], fill=(150, 150, 150, 255))
        moved = Image.new('RGBA', (80, 60), (40, 40, 40, 255))
        moved.alpha_composite(ref.crop((0, 0, 77, 58)), (3, 2))
        off = photo_fit.match_offsets(ref, moved, {'disc': (37, 27), 'box': (14, 44)}, radius=7, search=6)
        for name in off:
            self.assertAlmostEqual(off[name][0], 3, delta=0.3)
            self.assertAlmostEqual(off[name][1], 2, delta=0.3)


def controller_like(size=(120, 80), halo_rgb=None, specks=True, pinhole=True):
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.ellipse([10, 10, 109, 69], fill=(60, 62, 66, 255))
    if halo_rgb:  # a 1 px light ring with partial alpha, as background removal leaves
        d.ellipse([9, 9, 110, 70], outline=halo_rgb + (140,), width=1)
    if specks:
        for x, y in ((2, 2), (115, 75), (3, 70)):
            im.putpixel((x, y), (200, 200, 200, 2))
        im.putpixel((60, 4), (180, 180, 180, 90))
    if pinhole:
        im.putpixel((60, 40), (0, 0, 0, 0))
    return im


class CleanAlpha(unittest.TestCase):
    def test_components_counts_8_connected_blobs(self):
        m = numpy.zeros((10, 10), bool)
        m[1, 1] = m[2, 2] = True  # diagonal neighbours: one component
        m[6:8, 6:8] = True
        _, sizes = clean_alpha.components(m)
        self.assertEqual(sorted(s for s in sizes if s), [2, 4])

    def test_clean_removes_specks_fills_pinholes_and_keeps_geometry(self):
        src = controller_like()
        out, rep = clean_alpha.clean(src)
        self.assertEqual(out.size, src.size)
        self.assertEqual(vca.alpha_checks(out)['opaque_components'], 1)
        self.assertEqual(vca.alpha_checks(out)['alpha_noise_px'], 0)
        self.assertEqual(out.getpixel((60, 40))[3], 255)
        self.assertEqual(out.getpixel((60, 4))[3], 0)  # a stray island far from the controller
        a, b = numpy.asarray(src)[..., 3], numpy.asarray(out)[..., 3]
        self.assertTrue(((a == 255) <= (b == 255)).all())  # no opaque pixel lost

    def test_clean_removes_a_light_halo(self):
        src = controller_like(halo_rgb=(235, 235, 235), specks=False, pinhole=False)
        self.assertGreater(vca.halo(src), 12)
        out, _ = clean_alpha.clean(src)
        self.assertLessEqual(abs(vca.halo(out)), 12)
        edge = [p for p in numpy.asarray(out).reshape(-1, 4) if 0 < p[3] < 255]
        self.assertTrue(all(max(p[:3]) < 120 for p in edge))


class ValidateAssets(unittest.TestCase):
    GOOD = {'A': [100, 50], 'Y': [80, 50], 'X': [90, 40], 'B': [90, 60], 'LS': [30, 45], 'RS': [70, 70],
            'Minus': [45, 30], 'Plus': [65, 30], 'ZL': [25, 5], 'ZR': [95, 5], 'L': [25, 15], 'R': [95, 15],
            'Dpad': [45, 70]}

    def test_orientation_accepts_a_correct_layout(self):
        self.assertEqual(vca.orientation_errors(self.GOOD), [])

    def test_orientation_catches_a_mirrored_image(self):
        mirrored = {k: [120 - x, y] for k, (x, y) in self.GOOD.items()}
        self.assertGreaterEqual(len(vca.orientation_errors(mirrored)), 5)

    def test_orientation_catches_an_upside_down_image(self):
        flipped = {k: [x, 80 - y] for k, (x, y) in self.GOOD.items()}
        self.assertTrue(vca.orientation_errors(flipped))

    def test_texture_size_is_checked_by_hash(self):
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 'select_sides_icon_475c92245ee8ea73.png')
            controller_like((300, 128), specks=False, pinhole=False).save(p)
            rep = vca.Report()
            vca.validate_texture(rep, p)
            self.assertEqual(rep.failed, 1)


def pad_with_grips(size=(256, 128)):
    """A pad-like icon: a body (rows 20-60, x 40-200) with two grips (x 40-80 and 160-200) down to row 90."""
    im = Image.new('RGBA', size, (0, 0, 0, 0))
    d = ImageDraw.Draw(im)
    d.rounded_rectangle([40, 20, 200, 60], 10, fill=(40, 40, 40, 255))
    d.rounded_rectangle([40, 30, 80, 90], 12, fill=(40, 40, 40, 255))
    d.rounded_rectangle([160, 30, 200, 90], 12, fill=(40, 40, 40, 255))
    return im


class PhotoLoadingCard(unittest.TestCase):
    """The README's Basic Offence card: every gameplay button called out, no leader crossing anything."""

    def test_layout(self):
        sys.path.insert(0, os.path.join(ROOT, 'examples', 'controller-diagram'))
        import make_photo_loading_card as card
        pic = Image.open(card.PIC)
        controls = json.load(open(os.path.join(card.PIC_DIR, 'anchors.json'), encoding='utf-8'))['controls']
        m, items = card.layout(controls, pic.getchannel('A').point(lambda v: 255 if v >= 1 else 0).getbbox())
        self.assertEqual({it['control'] for it in items},
                         {'ZL', 'L', 'Minus', 'LS', 'Dpad', 'ZR', 'R', 'Plus', 'X', 'A', 'Y', 'B', 'RS'})
        self.assertEqual([it['label'] for it in items if it['crosses']], [])
        for side in ('left', 'right'):
            rows = sorted(it['marker'][1] for it in items if it['side'] == side)
            self.assertTrue(all(b - a >= card.ROW_GAP for a, b in zip(rows, rows[1:])), rows)
        k = m[0][0]
        for it in items:  # each leader stops just outside its own control's rim
            cx, cy = controls[it['control']]
            ex, ey = it['path'][-1]
            gap = math.hypot(ex - (cx * k + m[0][2]), ey - (cy * k + m[1][2])) - card.RADIUS[it['control']] * k
            self.assertAlmostEqual(gap, 3, delta=0.01, msg=it['label'])


    def test_no_nintendo_logo(self):
        """The logo and wordmark are painted out: no sharp edges left in their boxes (they measured 39 and 52)."""
        from PIL import ImageFilter
        sys.path.insert(0, os.path.join(ROOT, 'examples', 'controller-diagram'))
        import make_photo_loading_card as card
        lum = Image.open(card.PIC).convert('L')
        edges = numpy.abs(numpy.asarray(lum, numpy.float32)
                          - numpy.asarray(lum.filter(ImageFilter.GaussianBlur(4)), numpy.float32))
        for x0, y0, x1, y1 in card.LOGO_BOXES:
            self.assertLess(edges[y0:y1, x0:x1].max(), 20, (x0, y0, x1, y1))


class HighlightStrip(unittest.TestCase):
    ORIGIN, SCALE, FLOOR = (20.0, 50.0), 1.0, 80.0

    def test_strip_fills_between_grips_flush(self):
        icon = pad_with_grips()
        strip = highlight_strip.cut_strip(icon, (128, 32), self.ORIGIN, self.SCALE, self.FLOOR)
        self.assertEqual(highlight_strip.max_gap(icon, strip, self.ORIGIN, self.SCALE, self.FLOOR), 0)
        a = numpy.asarray(strip)[..., 3]
        self.assertEqual(a[20, 100], 255)  # icon (120, 70): between the grips, under the belly
        self.assertEqual(a[5, 5], 0)       # icon (25, 55): left of the controller
        self.assertEqual(a[31, 100], 0)    # icon (120, 81): below the floor
        self.assertTrue((numpy.asarray(strip)[..., :3] == 235).all())

    def test_a_strip_for_another_pad_leaves_a_gap(self):
        icon = pad_with_grips()
        dome = Image.new('RGBA', (128, 32), (235, 235, 235, 0))
        ImageDraw.Draw(dome).ellipse([60, 20, 140, 60], fill=(235, 235, 235, 255))  # a belly that is not this pad's
        self.assertGreater(highlight_strip.max_gap(icon, dome, self.ORIGIN, self.SCALE, self.FLOOR), 3)

    def test_cli_writes_strip_report_and_preview(self):
        with tempfile.TemporaryDirectory() as d:
            icon = os.path.join(d, 'icon.png')
            pad_with_grips().save(icon)
            rep = highlight_strip.main([icon, os.path.join(d, 'strip.png'), '--origin', '20,50', '--scale', '1',
                                        '--floor', '80', '--preview', os.path.join(d, 'p.png')])
            self.assertEqual(rep['max_gap_texels'], 0)
            self.assertEqual(Image.open(os.path.join(d, 'strip.png')).size, (128, 32))
            self.assertTrue(os.path.isfile(os.path.join(d, 'p.png')))


GEMINI = os.path.join(ROOT, 'assets', 'controllers', 'candidates')


@unittest.skipUnless(os.path.isdir(os.path.join(GEMINI, 'gemini-cleaned')), 'private candidate assets not present')
class PrivateCandidateAssets(unittest.TestCase):
    def test_cleaned_masters_and_textures_validate(self):
        rc = vca.main(['--landmarks', os.path.join(ROOT, 'examples', 'controller-diagram', 'gemini_landmarks.json'),
                       '--masters', os.path.join(GEMINI, 'gemini-cleaned'),
                       '--textures', os.path.join(GEMINI, 'gemini-textures'),
                       '--anchors', os.path.join(GEMINI, 'gemini-textures', 'anchors.json')])
        self.assertEqual(rc, 0)

    def test_alignment_with_street12_within_tolerance(self):
        rep = json.load(open(os.path.join(GEMINI, 'gemini-textures', 'alignment_report.json'), encoding='utf-8'))
        for e in rep:
            for name, c in e.get('controls', {}).items():
                self.assertLessEqual(c['error_px'], 4.5, (e['texture'], name))
            for variant in ('manual_leaders', 'advanced_leaders'):
                for p in e.get(variant, []):
                    self.assertEqual(p['crosses'], [], (variant, p['callout']))


class Dxt5(unittest.TestCase):
    def picture(self):
        im = Image.new('RGBA', (64, 32), (0, 0, 0, 0))
        d = ImageDraw.Draw(im)
        d.ellipse([4, 2, 59, 29], fill=(58, 60, 64, 255))
        for x in range(10, 50):
            d.point((x, 16), fill=(226, 178, 15, 255))  # a thin saturated leader on a dark body
        d.ellipse([40, 6, 52, 18], fill=(200, 200, 200, 160))  # semi-transparent detail
        return im

    def test_header_matches_street12_layout(self):
        h = dxt5.dds_header(512, 256)
        self.assertEqual(len(h), 128)
        self.assertEqual(h[:4], b'DDS ')
        self.assertEqual(h[84:88], b'DXT5')
        import struct
        self.assertEqual(struct.unpack('<5I', h[8:28]), (0x81007, 256, 512, 131072, 0))

    def test_round_trip_quality_and_pillow_agrees(self):
        im = self.picture()
        with tempfile.TemporaryDirectory() as d:
            p = os.path.join(d, 't.dds')
            data = dxt5.write_dds_dxt5(p, im)
            self.assertEqual(os.path.getsize(p), 128 + 64 * 32)
            q = dxt5.check(im, data)
            self.assertGreater(q['rgb_psnr_visible'], 30)
            self.assertGreater(q['alpha_psnr'], 30)
            ours = numpy.asarray(dxt5.decode(data, im.size), int)
            pil = numpy.asarray(Image.open(p).convert('RGBA'), int)
            self.assertLessEqual(numpy.abs(ours - pil).max(), 1)

    def test_saturated_leader_keeps_its_hue(self):
        im = self.picture()
        dec = numpy.asarray(dxt5.decode(dxt5.encode(im), im.size), int)
        r, g, b = dec[16, 20, :3]
        self.assertTrue(r > 180 and g > 130 and b < 70, (r, g, b))

    def test_fully_transparent_and_opaque_alpha_exact(self):
        im = self.picture()
        dec = numpy.asarray(dxt5.decode(dxt5.encode(im), im.size))
        src = numpy.asarray(im)
        self.assertTrue((dec[src[..., 3] == 0][:, 3] == 0).all())
        self.assertTrue((dec[src[..., 3] == 255][:, 3] == 255).all())


class ImageSimilarity(unittest.TestCase):
    def test_identical_images_score_perfectly(self):
        im = controller_like(specks=False, pinhole=False)
        r = image_similarity.compare(im, im.copy())
        self.assertEqual(r['silhouette_iou'], 1.0)
        self.assertEqual(r['dhash_distance'], 0)

    def test_layout_rms_is_zero_for_a_scaled_copy_and_large_for_a_mirror(self):
        la = {'A': [100, 50], 'Y': [80, 50], 'X': [90, 40], 'B': [90, 60], 'LS': [30, 45], 'RS': [70, 70]}
        scaled = {k: [2 * x + 7, 2 * y - 3] for k, (x, y) in la.items()}
        mirror = {k: [120 - x, y] for k, (x, y) in la.items()}
        self.assertAlmostEqual(image_similarity.layout_rms_pct(la, scaled), 0.0, places=6)
        self.assertGreater(image_similarity.layout_rms_pct(la, mirror), 20)


@unittest.skipUnless(os.path.isdir(os.path.join(GEMINI, 'gemini-pd-cleaned')), 'private candidate assets not present')
class PrivatePublicDomainReferenceAssets(unittest.TestCase):
    def test_masters_and_textures_validate(self):
        rc = vca.main(['--landmarks', os.path.join(ROOT, 'examples', 'controller-diagram', 'gemini_pd_landmarks.json'),
                       '--masters', os.path.join(GEMINI, 'gemini-pd-cleaned'),
                       '--textures', os.path.join(GEMINI, 'gemini-pd-textures'),
                       '--anchors', os.path.join(GEMINI, 'gemini-pd-textures', 'anchors.json')])
        self.assertEqual(rc, 0)

    def test_every_callout_lands_on_its_control_and_no_leader_crosses(self):
        rep = json.load(open(os.path.join(GEMINI, 'gemini-pd-textures', 'alignment_report.json'), encoding='utf-8'))
        for e in rep:
            for name, c in e.get('callout_landing', {}).items():
                self.assertTrue(c['lands_on_intended'], (e['texture'], name))
            for key in ('leaders', 'manual_leaders', 'advanced_leaders'):
                for p in e.get(key, []):
                    self.assertEqual(p['crosses'], [], (e['texture'], p['callout']))

    def test_texture_boxes_inside_with_margin(self):
        rep = json.load(open(os.path.join(GEMINI, 'gemini-pd-textures', 'alignment_report.json'), encoding='utf-8'))
        for e in rep:
            l, t, r, b = e['visible_box']
            w, h = next(v for k, v in vca.TEXTURE_SIZES.items() if k in e['texture'])
            self.assertTrue(l >= 0 and t >= 0 and r <= w and b <= h, e['texture'])


if __name__ == '__main__':
    unittest.main()
