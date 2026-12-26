# Button prompts

Status: draft.

## 1. The rule

**A prompt names the physical button the player must press, at the moment it is shown.** If the screen says A, the
player presses Switch A. The same applies to B/X/Y, L/R/ZL/ZR, +/−, the D-pad, the sticks and stick presses,
combinations ("ZL + A") and hold or release instructions ("Hold ZR").

Visual authenticity never justifies keeping a misleading Xbox or PlayStation label. When original-style art cannot
show a Switch control (there is no "ZL" or "−" in an Xbox atlas), draw a matching one.

Prompts come from `ResolvePrompt(table_described, orig_button, style)` (see [input-mapping.md](input-mapping.md)):

| Field | Meaning |
|---|---|
| `physical` | The Switch button |
| `label` | Its printed name |
| `glyph` | The key for the art in the chosen style, e.g. `nintendo/b`, `original/zl` |

## 2. Two prompt styles, chosen at first launch

| Style | Art | Use |
|---|---|---|
| `kNintendo` | Kenney "Nintendo Switch" glyphs | Default selection on the first-launch screen |
| `kOriginal` | The game's own glyph art, **showing Switch letters** | For Xbox 360 games, the Xbox look (shape, ring and typography) with the Switch's letter. For PlayStation and other originals, adapt it the same way. |

**Original style is not original labels.** An Xbox 360 game shows Xbox A in gameplay. The player presses Switch B, so
the original-style glyph must read **B**.

When the original atlas already contains every letter in the same style, the cheapest route is to show the partner
glyph. Street12-NX swaps the A↔B and X↔Y glyph textures while the match is live.

Xbox glyphs are colour-coded (green A, red B, ...). If the swapped glyph's colour now contradicts the letter, re-tint
it or use the neutral (black) variant the game also ships.

### First launch flow

`examples/prompt-selection/first_launch.cpp`:

1. `SettingsStore::Load`. If `prompt_style` is set, apply it and skip the screen.
2. Otherwise show the choice screen (`assets/templates/prompt_selection_template.*`). It has:
   * two cards, each previewing the same three actions in its style;
   * D-pad or stick left/right to choose, and **A** to confirm;
   * no action on B (there is nowhere to go back to);
   * a footer drawn with Nintendo glyphs.
3. Save immediately, then apply.
4. Settings → "Button prompts" changes it later and writes the same key.
   It applies without a restart where the game reloads its glyphs. Where it keeps them in GPU memory after loading
   (PES18-NX's font), it applies from the next start, and the settings row must say so.

![Prompt selection](../assets/previews/prompt_selection_example.png)

The choice **never** touches a `BindingTable`.

![Prompt styles](../assets/previews/prompt_styles.png)

## 3. Choosing Kenney assets

`assets/kenney/nintendo-switch/` is an unmodified copy of Kenney's *Input Prompts* 1.5a, Nintendo Switch set (CC0). It contains:

* `Default/` 64×64 PNG and `Double/` 128×128 PNG, 112 glyphs each
* `Vector/` SVG
* `Fonts/`: a TTF/OTF with a character map, for engines that draw prompts as text
* `nintendo-switch_sheet_*`: sprite sheets with XML atlases

Contents:

* filled and `_outline` variants of the buttons;
* `switch_buttons_<dir>`: the face-button diamond with one highlighted;
* the D-pad states;
* the sticks with directions and press;
* SL/SR, Home and Capture;
* `controller_switch_pro`: a CC0 silhouette icon, not a labelled diagram.

The glyphs are **white silhouettes**: tint them (`prompt_fit.py --tint`) or place them on a dark plate.

Kenney also publishes *Input Prompts Pixel* and *Pixel 1-Bit* (CC0) at kenney.nl. Choose per game; do not force one
style on every port:

| Original UI | Recommended |
|---|---|
| Realistic sports / modern HUD (Street12-NX) | Filled `Double` or `Vector`, tinted to the HUD's prompt colour, possibly on the game's own plate |
| Cartoon / bold outlines (WOTW-NX) | Filled glyphs; `_outline` if the HUD uses outlined shapes |
| Pixel art / low resolution | Kenney *Pixel* or *Pixel 1-Bit*, scaled by integers only |
| Thin, light typography | `_outline` variants (lower visual weight) |

To acquire the pack: download "Input Prompts" from https://kenney.nl/assets/input-prompts and verify `License.txt`
(CC0). The copy here is from 1.5a. Its zip SHA-256 is in CREDITS.md.

## 4. Size and visual quality: texture size is not display size

A 32×32 prompt texture whose glyph covers only (3,2)–(27,26) is drawn with transparent margins. **The game scales the
whole canvas**, so:

* A replacement that fills its canvas looks about 33 % larger in game at the same resolution.
* A replacement stretched to a wide canvas (a 64×32 "LB" plate) is distorted.
* A replacement at 2× resolution must have its glyph at 2× the coordinates, or the HUD layout moves.

![Sizing](../assets/previews/prompt_sizing_before_after.png)

`tools/prompt_fit.py` measures the original's visible (alpha) box and places the replacement's visible box exactly
there. It keeps the aspect ratio and resizes with premultiplied alpha, which avoids dark or light fringes:

```sh
python tools/prompt_fit.py --original dump/4f9b2aae61500021.png --icon assets/kenney/nintendo-switch/Double/switch_button_l.png \
    --fit height --scale 2 --tint 255,255,255 --out replace/4f9b2aae61500021.png --preview cmp.png
```

| `--fit` | When |
|---|---|
| `box` (default) | Round or square glyphs |
| `height` | Wide plates in a text line: keeps the HUD row height |
| `width` | Glyphs in fixed-width columns |
| `area` | Very different shapes (a circle replacing a rounded square): matches the visual mass |

The tool also prints the **visual weight** (mean alpha in the box). A large difference means a filled glyph is
replacing a ring, or the reverse. Choose the other Kenney variant.

**Kenney's glyphs are white silhouettes with the letter cut out.** Used as they are, the game's background shows
through the letter. Pick one of two styles and use it everywhere:

* a dark, Switch-like button with a white letter: put a dark disc or plate behind the silhouette;
* a white button with a dark letter: fill the cut-out letter.

Avoid a 1 px light rim around a dark button. At 32 px it breaks into stray dots on diagonals. Use a rim of 2 px or
more, or none (MVP Baseball 2005 NX, [../references/MVP-Baseball-2005-NX.md](../references/MVP-Baseball-2005-NX.md)).

**Square originals need square replacements.** A rounded shoulder glyph placed on a square original's box leaves the
original's corners showing. Draw a full square plate with the letter on it.

Checklist per prompt:

* size, aspect ratio, position, alignment and padding match the original;
* visual weight matches;
* no clipping at the canvas edge;
* transparency is correct (premultiplied resize; no halo on dark or light backgrounds);
* the texture format matches the original's (see [texture-replacement.md](texture-replacement.md));
* it is checked in game at 720p handheld and 1080p docked.

## 5. Before-and-after examples from the reference ports

Street12-NX redrew 21 prompt textures. Its generator records the original placement it measured:

* LB/RB plates: 64×32 canvas, visible (2,2)–(29,19).
* LT/RT: two sizes, 32×32 with visible (3,2)–(26,25) and (3,2)–(23,21).
* Back: 32×32 with visible (3,3)–(24,19).

Each was redrawn in the original's style (black body, light ring, white Roboto Bold lettering), with Switch names
(L/R, ZL/ZR, −, L/R stick), at exactly those boxes. The A/B/X/Y glyphs were not redrawn: they are swapped in play.

The before and after images contain the game's art, so they stay private and are listed in
`assets/controllers/README.md`. The public examples above are synthetic.

Barnyard-NX (source v0.92.0) is the only reference port that ships Kenney glyphs. It uses them three ways
([../references/Barnyard-NX.md](../references/Barnyard-NX.md)):

1. **Inline text glyphs:** a 27-glyph atlas from `Default/` (§6).
2. **Same-name texture overrides:** the `gc_*` and `ps2_*` glyph textures are replaced by one 64×64 Kenney glyph per letter. The `_sm`, `_big`, `_lit` and `_old` variants all receive the same file. Do not copy that shortcut:
   * fit each variant to its own original box with `prompt_fit.py`;
   * keep the highlight state of `_lit` variants, for example a brighter tint or the `switch_buttons_<dir>` highlighted art.
3. **Glyphs drawn over painted loading cards:** a shadow, a four-way dark outline and a cream fill, so a white Kenney silhouette reads like the painted lettering around it. Matching the host art this way is often better than dropping in a plain white glyph.

## 6. Inline glyphs in text (font-rendered prompts)

When the port controls the font renderer (decompilations, source ports), draw prompts **as characters of the text**
rather than as separate sprites. Barnyard-NX does this, and it removes the layout problems of overlaid icons. Line
wrapping, centring, width measurement and the game's own `[button]` tags keep working.

1. Reserve private-use code points, one per logical button: `U+E000 + index`. Write them into strings where the game's input tags resolve. **Resolve the tag through the live binding table** (action → button → glyph), not through a fixed letter, so a remap or preset change updates the text automatically.
2. Pack the glyphs into one atlas with a margin. Barnyard-NX uses 64 px cells with 60 px glyphs. Embedding the atlas in the executable (`.incbin`) avoids a missing-file failure; log an error if it does not load.
3. Measure each glyph's **ink box** (alpha ≥ 16) once. Use the ink box for UVs and width, never the cell.
4. Size from the font, not from the texture:
   * height ≈ 0.86 × cap height (`'H'`);
   * centre the glyph on the cap centre;
   * advance = ink width + 0.12 × height.

   This keeps glyphs optically level with capitals at every font scale.
5. Colour rule:
   * draw the glyph in its own colour, with the text's alpha;
   * keep black for shadow passes, so drop shadows still work.
6. If the engine has fonts with different cap heights, test each font that prompts can appear in, at 720p handheld.

The same idea works with Kenney's own font (`Fonts/`), if the engine can render TTF/OTF: map the game's button tags
to Kenney's character map. Check that the font's metrics put the glyph on the baseline the way step 4 does.

### When the prompts are the game's own picture font

In some games the prompts are already characters: private-use code points of a small picture font in one data file,
and the port does not own the renderer. PES18-NX ([../references/PES18-NX.md](../references/PES18-NX.md)) redraws that font's pictures in memory as the file is
read, which changed the text prompts in all seven of PES 2018's languages at once:

* unpack the original file in memory, draw the new glyphs over the old pictures, and return the result to the read; the
  disc's files do not change and no game art ships;
* check the file's size and CRC first, and leave an unknown version alone;
* repacked data can be larger than the original: find room the console version never reads (PES18-NX used other
  platforms' controller pictures in the same file).
