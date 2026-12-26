#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Generates this guide's ORIGINAL templates and preview images (no game art, no Nintendo logos or photographs).

  python tools/make_assets.py            # writes assets/templates/* and assets/previews/*

Outputs
  assets/templates/prompt_selection_template.svg / .png a 1280x720 first-launch prompt-style screen
  assets/previews/*.png                                  figures used by the docs (except loading_screen_example.png,
                                                         from examples/controller-diagram/make_photo_loading_card.py)
Every drawing is generated from the geometry below; the SVG and PNG come from the same numbers.
"""
import os
import sys

from PIL import Image, ImageDraw, ImageFont

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(ROOT, 'tools'))
from prompt_fit import fit, visible_box  # noqa: E402

KENNEY = os.path.join(ROOT, 'assets', 'kenney', 'nintendo-switch', 'Double')
TEMPL = os.path.join(ROOT, 'assets', 'templates')
PREV = os.path.join(ROOT, 'assets', 'previews')
SS = 3  # supersampling for PNG renders

RIM, DARK, LETTER, ACCENT = '#70747d', '#17181b', '#f2f2f2', '#e6b422'


def font(px, bold=True):
    for name in (['arialbd.ttf', 'DejaVuSans-Bold.ttf'] if bold else ['arial.ttf', 'DejaVuSans.ttf']):
        for d in ('C:/Windows/Fonts', '/usr/share/fonts/truetype/dejavu', ''):
            try:
                return ImageFont.truetype(os.path.join(d, name) if d else name, int(px))
            except OSError:
                pass
    return ImageFont.load_default()


def render(w, h, painter, bg=(0, 0, 0, 0)):
    im = Image.new('RGBA', (w * SS, h * SS), bg)
    painter(ImageDraw.Draw(im), SS)
    return im.resize((w, h), Image.LANCZOS)


def save_svg(path, w, h, body):
    with open(path, 'w', encoding='utf-8', newline='\n') as f:
        f.write(f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}">\n  {body}\n</svg>\n')


# ---- templates --------------------------------------------------------------------------------------------------------

CALLOUTS = [  # (label, control, side, row y): placeholder Basic Offence rows, reused by the example card scripts in
    # examples/controller-diagram/ (each picks its own rows for its picture).
    ('Street Ball Control', 'ZL', 'left', 176), ('Move Player', 'LStick', 'left', 372), ('Tactics', 'DPad', 'left', 520),
    ('Sprint', 'ZR', 'right', 176), ('Through Pass', 'X', 'right', 300), ('Shoot', 'A', 'right', 360),
    ('Lob Pass', 'Y', 'right', 416), ('Pass', 'B', 'right', 505),
]
GLYPH = {'ZL': 'switch_button_zl', 'ZR': 'switch_button_zr', 'X': 'switch_button_x', 'A': 'switch_button_a',
         'B': 'switch_button_b', 'Y': 'switch_button_y', 'LStick': 'switch_stick_l', 'DPad': 'switch_dpad_left'}
def kenney(name, size, tint=None):
    im = Image.open(os.path.join(KENNEY, name + '.png')).convert('RGBA')
    return fit(im, (size, size), (0, 0, size, size), 'box', tint)


def _segment_hits(a, b, centre, r):
    (ax, ay), (bx, by), (cx, cy) = a, b, centre
    dx, dy = bx - ax, by - ay
    t = max(0.0, min(1.0, ((cx - ax) * dx + (cy - ay) * dy) / (dx * dx + dy * dy or 1)))
    return ((ax + t * dx - cx) ** 2 + (ay + t * dy - cy) ** 2) ** 0.5 < r


def label_slots(side, mx, text_w):
    """(glyph_x, text_x): the glyph next to the marker, the text beyond it; the left side mirrored."""
    if side == 'right':
        return mx + 22, mx + 22 + 48
    return mx - 22 - 40, mx - 22 - 48 - text_w


def original_style_glyph(letter, size=32, box=(3, 2, 27, 26)):
    """A generic 'original style' prompt: white letter in a black disc with a light ring, drawn here (not game art).
    The visible box deliberately leaves transparent margin, as many original prompt textures do."""
    def paint(d, s):
        x0, y0, x1, y1 = box
        d.ellipse([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], fill=(205, 205, 205, 255))
        d.ellipse([(x0 + 1.2) * s, (y0 + 1.2) * s, (x1 - 1.2) * s - 1, (y1 - 1.2) * s - 1], fill=(14, 14, 14, 255))
        f = font((y1 - y0) * 0.62 * s)
        l, t, r, b = d.textbbox((0, 0), letter, font=f)
        d.text(((x0 + x1) / 2 * s - (l + r) / 2, (y0 + y1) / 2 * s - (t + b) / 2), letter, font=f, fill=LETTER)
    return render(size, size, paint)


def prompt_selection_template():
    W, H = 1280, 720
    sel = 0

    def paint(d, s):
        d.rectangle([0, 0, W * s, H * s], fill=(30, 32, 36, 255))
        d.text((W / 2 * s, 80 * s), 'Choose your button prompts', font=font(44 * s), fill=LETTER, anchor='mm')
        d.text((W / 2 * s, 130 * s), 'Only the look changes. The controls stay the same. You can change this later '
               'in Settings.', font=font(22 * s, False), fill=(190, 190, 190, 255), anchor='mm')
        for i, title in enumerate(['Nintendo Switch', 'Original style']):
            x0 = 140 + i * 520
            d.rounded_rectangle([x0 * s, 180 * s, (x0 + 480) * s, 560 * s], radius=24 * s, fill=(44, 47, 53, 255),
                                outline=ACCENT if i == sel else (80, 84, 92, 255), width=(6 if i == sel else 2) * s)
            d.text(((x0 + 240) * s, 222 * s), title, font=font(32 * s), fill=LETTER, anchor='mm')
            d.text(((x0 + 240) * s, 520 * s), 'Pass   Shoot   Sprint', font=font(24 * s, False),
                   fill=(200, 200, 200, 255), anchor='mm')
        d.rectangle([0, (H - 70) * s, W * s, H * s], fill=(22, 24, 27, 255))
        d.text(((W - 300) * s, (H - 35) * s), 'Confirm', font=font(26 * s), fill=LETTER, anchor='lm')
        d.text(((W - 560) * s, (H - 35) * s), 'Choose', font=font(26 * s), fill=LETTER, anchor='lm')

    im = render(W, H, paint)
    # sample prompts: physical B / A / ZR in each style, 72 px
    for i, style in enumerate(['nintendo', 'original']):
        x0 = 140 + i * 520
        for j, b in enumerate(['b', 'a', 'zr']):
            if style == 'nintendo':
                g = kenney('switch_button_' + b, 72)
            else:
                g = original_style_glyph(b.upper(), 32).resize((72, 72), Image.LANCZOS)
            im.alpha_composite(g, (x0 + 92 + j * 112, 340))
    im.alpha_composite(kenney('switch_button_a', 44), (W - 352, H - 57))
    im.alpha_composite(kenney('switch_dpad_horizontal', 44), (W - 612, H - 57))
    im.save(os.path.join(TEMPL, 'prompt_selection_template.png'))
    save_svg(os.path.join(TEMPL, 'prompt_selection_template.svg'), W, H, '\n  '.join([
        '<rect width="1280" height="720" fill="#1e2024"/>',
        f'<text x="640" y="95" font-size="44" fill="{LETTER}" text-anchor="middle" font-family="Arial" '
        'font-weight="bold">Choose your button prompts</text>',
        '<text x="640" y="138" font-size="22" fill="#bebebe" text-anchor="middle" font-family="Arial">Only the look '
        'changes. The controls stay the same. You can change this later in Settings.</text>',
        f'<rect x="140" y="180" width="480" height="380" rx="24" fill="#2c2f35" stroke="{ACCENT}" stroke-width="6"/>',
        '<rect x="660" y="180" width="480" height="380" rx="24" fill="#2c2f35" stroke="#50545c" stroke-width="2"/>',
        '<!-- left card: Kenney glyphs (assets/kenney/nintendo-switch/Vector); right card: the game\'s own glyph art -->',
        '<rect y="650" width="1280" height="70" fill="#16181b"/>',
        '<!-- footer: [D-pad left/right] Choose   [A] Confirm  (Kenney glyphs; B does nothing on this screen) -->']))
    return im


# ---- previews ----------------------------------------------------------------------------------------------------------

def label(im, text, xy, size=18, fill=(235, 235, 235, 255)):
    ImageDraw.Draw(im).text(xy, text, font=font(size), fill=fill)


def plate_glyph(text, size=(64, 32), box=(2, 2, 30, 20)):
    """A generic original-style wide 'bumper' plate, left-aligned in a wider canvas (drawn here, not game art)."""
    def paint(d, s):
        x0, y0, x1, y1 = box
        d.rounded_rectangle([x0 * s, y0 * s, x1 * s - 1, y1 * s - 1], radius=5 * s, fill=(205, 205, 205, 255))
        d.rounded_rectangle([(x0 + 1.2) * s, (y0 + 1.2) * s, (x1 - 1.2) * s - 1, (y1 - 1.2) * s - 1], radius=4 * s,
                            fill=(14, 14, 14, 255))
        d.text(((x0 + x1) / 2 * s, (y0 + y1) / 2 * s), text, font=font((y1 - y0) * 0.62 * s), fill=LETTER, anchor='mm')
    return render(size[0], size[1], paint)


def preview_sizing():
    """Two classic mistakes against tools/prompt_fit.py: filling the canvas, and stretching to a wide canvas."""
    k_b = Image.open(os.path.join(KENNEY, 'switch_button_b.png')).convert('RGBA')
    k_l = Image.open(os.path.join(KENNEY, 'switch_button_l.png')).convert('RGBA')
    orig_round = original_style_glyph('A', 32, (4, 4, 28, 28))
    naive_round = k_b.crop(visible_box(k_b)).resize((32, 32), Image.LANCZOS)  # trimmed, then canvas filled
    fit_round = fit(k_b, (32, 32), visible_box(orig_round), 'box')
    orig_plate = plate_glyph('LB')
    naive_plate = k_l.crop(visible_box(k_l)).resize((64, 32), Image.LANCZOS)  # stretched to the canvas
    fit_plate = fit(k_l, (64, 32), visible_box(orig_plate), 'height')
    Z = 5
    rows = [[(orig_round, 'original 32x32 (visible 24x24)'), (naive_round, 'wrong: trimmed + filled (+33 %)'),
             (fit_round, 'prompt_fit.py --fit box')],
            [(orig_plate, 'original 64x32 plate (visible 28x18)'), (naive_plate, 'wrong: stretched to 64x32'),
             (fit_plate, 'prompt_fit.py --fit height')]]
    col_w = 64 * Z + 30
    sheet = Image.new('RGBA', (3 * col_w + 30, 2 * (32 * Z + 50) + 150), (70, 72, 78, 255))
    dr = ImageDraw.Draw(sheet)
    for r, row in enumerate(rows):
        y = 34 + r * (32 * Z + 50)
        for c, (im, t) in enumerate(row):
            x = 20 + c * col_w
            sheet.alpha_composite(im.resize((im.width * Z, im.height * Z), Image.NEAREST), (x, y))
            dr.rectangle([x, y, x + im.width * Z - 1, y + im.height * Z - 1], outline=(140, 140, 140, 255))
            b = visible_box(im)
            dr.rectangle([x + b[0] * Z, y + b[1] * Z, x + b[2] * Z - 1, y + b[3] * Z - 1], outline=(255, 220, 0, 255),
                         width=2)
            dr.text((x, y - 24), t, font=font(15), fill=(235, 235, 235, 255))
    y = 2 * (32 * Z + 50) + 30
    dr.text((20, y), 'At 1:1 in a HUD line: original | wrong | fitted', font=font(15), fill=(235, 235, 235, 255))
    hud = Image.new('RGBA', (sheet.width - 40, 70), (25, 26, 29, 255))
    hd = ImageDraw.Draw(hud)
    for i, (rnd, plate) in enumerate([(orig_round, orig_plate), (naive_round, naive_plate), (fit_round, fit_plate)]):
        x = 20 + i * 330
        hud.alpha_composite(rnd, (x, 19))
        hd.text((x + 36, 35), 'Pass', font=font(18), fill=(235, 235, 235, 255), anchor='lm')
        hud.alpha_composite(plate, (x + 110, 19))
        hd.text((x + 146, 35), 'Tactics', font=font(18), fill=(235, 235, 235, 255), anchor='lm')
    sheet.alpha_composite(hud, (20, y + 26))
    sheet.save(os.path.join(PREV, 'prompt_sizing_before_after.png'))


def preview_styles():
    W = 900
    sheet = Image.new('RGBA', (W, 260), (25, 26, 29, 255))
    label(sheet, 'Same gameplay mapping, two visual styles (the player presses the same physical buttons):', (20, 14), 17)
    rows = [('Nintendo Switch (Kenney)', lambda b: kenney('switch_button_' + b, 40)),
            ('Original style, Switch letters', lambda b: original_style_glyph(b.upper(), 32).resize((40, 40), Image.LANCZOS))]
    for r, (title, g) in enumerate(rows):
        y = 60 + r * 90
        label(sheet, title, (20, y + 8), 18)
        x = 330
        for b, act in (('b', 'Pass'), ('a', 'Shoot'), ('zr', 'Sprint')):
            sheet.alpha_composite(g(b), (x, y))
            label(sheet, act, (x + 48, y + 8), 20)
            x += 180
    label(sheet, 'Gameplay keeps Xbox positions: Xbox A (bottom) is Switch B, so "Pass" shows B in both styles.',
          (20, 230), 15, (200, 200, 200, 255))
    sheet.save(os.path.join(PREV, 'prompt_styles.png'))


def preview_positional():
    def diamond(d, cx, cy, labels, s, colors=None):
        pos = {'top': (0, -1), 'right': (1, 0), 'bottom': (0, 1), 'left': (-1, 0)}
        for where, (dx, dy) in pos.items():
            x, y = cx + dx * 62, cy + dy * 62
            d.ellipse([(x - 28) * s, (y - 28) * s, (x + 28) * s, (y + 28) * s], fill=DARK, outline=RIM, width=2 * s)
            d.text((x * s, y * s), labels[where], font=font(28 * s), fill=LETTER, anchor='mm')

    def paint(d, s):
        d.rectangle([0, 0, 900 * s, 330 * s], fill=(38, 41, 46, 255))
        d.text((150 * s, 30 * s), 'Original (Xbox 360)', font=font(22 * s), fill=LETTER, anchor='mm')
        d.text((750 * s, 30 * s), 'Switch (gameplay)', font=font(22 * s), fill=LETTER, anchor='mm')
        diamond(d, 150, 170, {'top': 'Y', 'right': 'B', 'bottom': 'A', 'left': 'X'}, s)
        diamond(d, 750, 170, {'top': 'X', 'right': 'A', 'bottom': 'B', 'left': 'Y'}, s)
        rows = ['bottom: A -> B   (e.g. Pass)', 'right:  B -> A   (e.g. Shoot)', 'left:   X -> Y', 'top:    Y -> X',
                'LB/RB/LT/RT -> L/R/ZL/ZR']
        for i, t in enumerate(rows):
            d.text((330 * s, (95 + i * 34) * s), t, font=font(20 * s, False), fill=(215, 215, 215, 255))
        d.text((450 * s, 305 * s), 'Same place under the thumb; the prompt shows the Switch letter.', font=font(17 * s, False),
               fill=(180, 180, 180, 255), anchor='mm')

    render(900, 330, paint).save(os.path.join(PREV, 'positional_mapping.png'))


def main():
    os.makedirs(TEMPL, exist_ok=True)
    os.makedirs(PREV, exist_ok=True)
    # assets/previews/loading_screen_example.png is the photographic card
    # (examples/controller-diagram/make_photo_loading_card.py)
    prompt_selection_template().convert('RGB').save(os.path.join(PREV, 'prompt_selection_example.png'))
    preview_sizing()
    preview_styles()
    preview_positional()
    for d in (TEMPL, PREV):
        for n in sorted(os.listdir(d)):
            print(os.path.relpath(os.path.join(d, n), ROOT))


if __name__ == '__main__':
    main()
