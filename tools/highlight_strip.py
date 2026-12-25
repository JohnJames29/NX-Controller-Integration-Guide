# SPDX-License-Identifier: BSD-3-Clause
"""Cut a player-colour strip from a replacement controller icon's own outline.

Some player-selection screens draw each player as two quads that move and scale together: the controller icon and a
colour strip under it, tinted per player when it is drawn (only the strip's alpha shows). The original strip is cut
to the original console pad's belly. Swap only the icon for a Switch controller and a gap opens between the two at
every size, because the Pro Controller's belly is flat and its grips are steep. Street12-NX v1.0.0 fixed this by
replacing the strip's texture too, cut from the new controller's outline. This tool does the same for any game.

The strip covers the space between the grips, from the controller's belly down to `--floor`, grown `--pad` texels
under the controller so no background or soft edge shows between the two. It is near white (`--colour`), so the
game's tint gives the player colour.

Placement: strip texel (u, v) lies at icon texel (x0 + scale * u, y0 + scale * v). Measure x0, y0 and scale on a
screenshot of the original screen (the strip quad's corners against the icon quad's).

  python tools/highlight_strip.py icon.png strip.png --size 128x32 --origin 22.1,63.5 --scale 0.985 --floor 82
      [--top 56] [--pad 2] [--colour 235] [--preview preview.png] [--report report.json]

The icon is the replacement texture as the game will draw it (RGBA). The report gives the strip's visible box and
the largest gap left between the controller and the strip, in icon texels (0 when they are flush).
"""
import argparse
import json

import numpy as np
from PIL import Image

SS = 8  # supersampling of the outline


def _upsample_alpha(icon, k):
    a = icon.getchannel('A')
    return np.asarray(a.resize((a.width * k, a.height * k), Image.BILINEAR)).astype(np.float32)


def belly_space(body):
    """The pixels between the grips under the controller's belly: below the controller's top edge in their column,
    and between its leftmost and rightmost body pixels in their row, but not body themselves."""
    h, w = body.shape
    cols = body.any(axis=0)
    first_row = np.where(cols, body.argmax(axis=0), h)  # first body row of each column (h: none)
    rows = body.any(axis=1)
    left = np.where(rows, body.argmax(axis=1), w)
    right = np.where(rows, w - 1 - body[:, ::-1].argmax(axis=1), -1)
    yy, xx = np.mgrid[0:h, 0:w]
    return (yy > first_row[None, :]) & (xx >= left[:, None]) & (xx <= right[:, None]) & ~body


def grow(mask, r):
    """`mask` grown by r pixels in every direction (a square), one axis at a time."""
    for axis in (0, 1):
        out = mask.copy()
        for d in range(1, r + 1):
            out |= np.roll(mask, d, axis) & _valid(mask.shape, axis, d)
            out |= np.roll(mask, -d, axis) & _valid(mask.shape, axis, -d)
        mask = out
    return mask


def _valid(shape, axis, d):
    """True where np.roll(…, d, axis) brought a pixel from inside the image (no wrap-around)."""
    v = np.ones(shape, bool)
    idx = [slice(None)] * 2
    idx[axis] = slice(0, d) if d > 0 else slice(shape[axis] + d, None)
    v[tuple(idx)] = False
    return v


def cut_strip(icon, size, origin, scale, floor, top=0.0, pad=2.0, colour=235, threshold=128):
    """The strip (RGBA, `size`) for `icon` (RGBA). See the module docstring for the parameters (icon texels)."""
    k = SS
    body = _upsample_alpha(icon, k) >= threshold
    space = belly_space(body)
    space[:int(round(top * k))] = False  # holes of the picture higher up (between the sticks, say)
    if pad > 0:
        space = grow(space, int(round(pad * k)))
    space[int(round(floor * k)):] = False
    w, h = size
    # Strip supersample (i, j) -> icon supersample: (x0 + scale * i / k) * k = x0 * k + scale * i.
    m = (scale, 0, origin[0] * k, 0, scale, origin[1] * k)
    big = Image.fromarray(space.astype(np.uint8) * 255).transform((w * k, h * k), Image.AFFINE, m, Image.BILINEAR)
    alpha = np.asarray(big).astype(np.float32).reshape(h, k, w, k).mean(axis=(1, 3))
    out = np.zeros((h, w, 4), np.uint8)
    out[..., :3] = colour
    out[..., 3] = np.round(alpha).astype(np.uint8)
    return Image.fromarray(out, 'RGBA')


def strip_on_icon(icon, strip, origin, scale):
    """The strip's alpha in icon texels (float, icon size), as the game places it."""
    a = Image.fromarray(np.asarray(strip.getchannel('A')))
    inv = (1 / scale, 0, -origin[0] / scale, 0, 1 / scale, -origin[1] / scale)  # icon texel -> strip texel
    return np.asarray(a.transform(icon.size, Image.AFFINE, inv, Image.BILINEAR)).astype(np.float32)


def max_gap(icon, strip, origin, scale, floor, threshold=128):
    """The largest run of background texels (neither controller nor strip at `threshold`) between the controller's
    lowest body texel and the strip, over the columns where the strip shows, above `floor`. 0: flush."""
    body = np.asarray(icon.getchannel('A')) >= threshold
    s = strip_on_icon(icon, strip, origin, scale) >= threshold
    worst = 0
    for x in np.nonzero(s.any(axis=0))[0]:
        top_strip = int(np.argmax(s[:, x]))
        above = np.nonzero(body[:top_strip, x])[0]
        if not len(above):
            continue
        gap = top_strip - (int(above[-1]) + 1)
        if top_strip < floor:
            worst = max(worst, gap)
    return worst


def preview(icon, strip, origin, scale, path, tints=((200, 20, 20), (20, 60, 200), (30, 160, 40), (230, 200, 0)),
            zoom=3, bg=(96, 104, 104)):
    """The icon over its strip in each tint, side by side, on a plain background, scaled `zoom` times."""
    sa = strip_on_icon(icon, strip, origin, scale)
    w, h = icon.size
    drawn = np.maximum(np.asarray(icon.getchannel('A')).astype(np.float32), sa) > 0
    ys, xs = np.nonzero(drawn)
    m = 4  # the cell: what is drawn, plus a margin
    box = (max(0, xs.min() - m), max(0, ys.min() - m), min(w, xs.max() + 1 + m), min(h, ys.max() + 1 + m))
    cw, ch = box[2] - box[0], box[3] - box[1]
    sheet = Image.new('RGBA', (cw * len(tints), ch), bg + (255,))
    for i, t in enumerate(tints):
        tinted = np.zeros((h, w, 4), np.uint8)
        tinted[..., :3] = np.array(t, np.float32) * (np.asarray(strip)[..., :3].mean() / 255)
        tinted[..., 3] = np.round(sa).astype(np.uint8)
        cell = Image.new('RGBA', (w, h), (0, 0, 0, 0))
        cell.alpha_composite(Image.fromarray(tinted, 'RGBA'))
        cell.alpha_composite(icon)
        sheet.alpha_composite(cell.crop(box), (i * cw, 0))
    sheet.resize((sheet.width * zoom, sheet.height * zoom), Image.NEAREST).save(path, optimize=True)


def _pair(text, conv=float, sep=','):
    a, b = text.lower().split(sep)
    return conv(a), conv(b)


def main(argv=None):
    p = argparse.ArgumentParser(description=__doc__.split('\n\n')[0])
    p.add_argument('icon')
    p.add_argument('out')
    p.add_argument('--size', default='128x32', help='strip texture size, WxH')
    p.add_argument('--origin', required=True, help='x0,y0: icon texel of the strip texel (0, 0)')
    p.add_argument('--scale', type=float, required=True, help='icon texels per strip texel')
    p.add_argument('--floor', type=float, required=True, help="the strip's lower edge, in icon rows")
    p.add_argument('--top', type=float, default=0.0, help='ignore space above this icon row')
    p.add_argument('--pad', type=float, default=2.0, help='texels grown under the controller')
    p.add_argument('--colour', type=int, default=235)
    p.add_argument('--preview')
    p.add_argument('--report')
    a = p.parse_args(argv)
    icon = Image.open(a.icon).convert('RGBA')
    origin = _pair(a.origin)
    strip = cut_strip(icon, _pair(a.size, int, 'x'), origin, a.scale, a.floor, a.top, a.pad, a.colour)
    strip.save(a.out, optimize=True)
    rep = {'strip': a.out, 'size': list(strip.size), 'visible_box': list(strip.getchannel('A').getbbox() or []),
           'max_gap_texels': max_gap(icon, strip, origin, a.scale, a.floor)}
    if a.preview:
        preview(icon, strip, origin, a.scale, a.preview)
    if a.report:
        with open(a.report, 'w', encoding='utf-8', newline='\n') as f:
            json.dump(rep, f, indent=1)
    print(json.dumps(rep))
    return rep


if __name__ == '__main__':
    main()
