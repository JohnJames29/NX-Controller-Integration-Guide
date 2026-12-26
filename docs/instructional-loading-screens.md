# Controller instructional loading screens

Status: draft. Street12-NX is the worked example. Its results were console-verified in the Street12-NX notes;
everything nxci adds is PC-verified only.

These screens show a controller illustration beside explanations of gameplay actions (pass, cross, shoot, sprint,
skill moves). Replacing button icons is not enough. The picture, the callouts, the labels and the action text must all
agree with the **actual gameplay mapping**.

![Basic Offence example card](../assets/previews/loading_screen_example.png)

The example calls out **every gameplay button** (Home and Capture are system buttons). Each leader stops at its
control's rim and crosses no other control or leader; Plus and Y, hidden behind other controls seen from the right,
get elbow leaders along a row above the face buttons. It is built by
`examples/controller-diagram/make_photo_loading_card.py`, which refuses a layout with a crossing or rows closer than
46 px. For your own card, use the picture whose angle matches the original's: the angled Pro Controller, or an Evan-Amos
front view (`assets/controllers/candidates/generated/`).

## The method (9 steps)

### 1. Locate the screen's assets

Dump every texture the screen binds:

* a texture dump (the renderer's `dump_textures`, or RenderDoc on the PC build);
* a **census**: textures of 256×256 or smaller bound in a time window, counted by content hash. Street12-NX's `street12_texture_census` is an example.

Load the screen several times; the tips and glyphs may change per load.

### 2. Identify the parts

For each part of the screen, record:

| Part | Typical form | Street12-NX |
|---|---|---|
| Controller illustration | One texture | `c5c5aa5b2918104c` (512×256 DXT5). The same texture is shared by every card. |
| Callout markers and lines | Drawn by the game at fixed positions, or a separate texture | Drawn by the game. The Advanced cards add a 256×32 "Tactics" line texture, `add92b73bf683862`. |
| Action labels ("Shoot") | A text string from the locale table | `data/loc/locale.big` |
| Button glyphs in labels | Glyph textures | 32×32 A/B/X/Y and the shoulder glyphs |
| Title and tip text | Strings | locale |

### 3. Decide what each part is: texture, string, font or embedded image

* **Strings**: patch the locale table. Street12-NX patches `locale.big` (Huffman `t3db`, CRC-32) into a cache copy through a VFS override (`street12_locale.cpp`).
* **Fonts with button glyph codes**: remap the code points.
* **Glyph textures**: replace or swap them.
* **Text baked into the illustration**: redraw the texture.

### 4. Establish the real gameplay mapping

Read the original's preset data and the port's gameplay table. **Do not trust the original card's letters**, because
they name Xbox buttons. Street12-NX's console check found the profile on "Custom A" (Shoot on Y). The port's rule then
required Select Sides to use Classic, so the cards and the controls agreed.

### 5. Prepare the replacement illustration

* Use a redistributable picture ([controller-illustrations.md](controller-illustrations.md)).
* Fit it with one uniform scale and offset to the original pad's control positions, **by position** (`tools/diagram_fit.py`). Street12-NX used `DIAGRAM_FIT = (1.092, −11.0, −19.5)`.
* Use the angled view when callouts point at the shoulders and triggers.
* To place an open-licence **photograph** instead of a drawing, fit it by its control landmarks with `tools/photo_fit.py`, and keep it undistorted ([controller-illustrations.md](controller-illustrations.md) §1a).

### 6. Update the instructional labels

* **Glyphs.** Show the gameplay button. Street12-NX swaps the A↔B and X↔Y glyph textures while a diagram is on screen (`street12_glyph_markers`), so "Pass" shows B.
* **Footer.** Keep the footer's menu letters (B Back). See [controller-settings.md](controller-settings.md).
* **Text.** Remove Xbox names ("LT", "Back") from strings. `check_controls.py` flags them.

### 7. Preserve the original dimensions and layout

* Keep the canvas size and the picture's place.
* Never stretch the illustration.
* For callouts the fit cannot reach, add **leader lines** in the callout's own style, inside the texture. Street12-NX added leaders for:
  * Move Player → the left stick well;
  * Tactics → the D-pad's left arm;
  * Through Pass / Rush GK → X.
* When different screens share one texture but need different leaders, use **context variants**:
  * `c5c5aa5b….dds` is the base (Basic Offence and Defence cards);
  * `.manual.dds` is used while the In-Game Manual's footer (B glyph plus ZR glyph) was bound within the last 2 frames;
  * `.advanced.dds` is used while the Advanced cards' 256×32 Tactics line texture was bound within the last 2 frames.

  Street12-NX's texture tool uploads every variant once and rewrites the texture's fetch constant at bind time to show the right one (`street12_glyphs.cpp`, `kMaxVariants = 4`). There is no per-frame upload.

### 8. Integrate

* Put the files in the port's replacement pack, named by content hash: `textures/replace/<hash>.dds`, plus `.play/.menu/.manual/.advanced` variants.
* Use the **original's format**. Street12-NX's loader matches the game texture's own format (DXT5 here).
* Keep variant files beside the base file.

See [texture-replacement.md](texture-replacement.md).

### 9. Validate every line against real input

1. List the screen in the manifest, with every `{action, shows}` pair and every text line.
2. Run `tools/check_controls.py --generated`.
3. On hardware, open each card and **press every listed button in a match** to confirm it does what the card says.
4. Do this per preset, and per prompt style if the card shows glyphs.
5. Capture 720p handheld and 1080p docked screenshots, and check arrows, overlaps and readability.

Street12-NX's console checks (per its notes) covered:

* the Basic Offence and Basic Defence cards ("0 stray leaders");
* the Advanced Offence card (Through Pass → X, Tactics → D-pad left);
* the Advanced Defence card (Closed Leg Jockey → ZL, Tactics → D-pad left, Rush GK (Hold Down) → X);
* Customise Controls (all four face-button lines);
* the In-Game Manual's page 3.

## Cards with prompts baked into the painting (Barnyard-NX)

Some games paint their instructions as one picture, with the PC keys drawn into it. Barnyard-NX's 638×477 cards
(six DDS tiles each) are an example. When there is no clean source and the port must not redistribute edited game art,
repair the card **at runtime** ([../references/Barnyard-NX.md](../references/Barnyard-NX.md) §3):

1. **Hook the texture load.** Validate the format and tile sizes, and do nothing on any surprise. A different game version then degrades to the original card, not to a corrupted one.
2. **Store one rectangle per baked prompt**, with the Switch buttons it should show. Barnyard-NX has 28 base tables plus 135 per-language ones, because the localized paintings move the prompts.
3. **Paint each rectangle out:**
   * classify the background ("paper") by colour;
   * protect nearby caption text;
   * fill each masked run from the paper on either side, then relax it;
   * feather the edges on bright paper;
   * copy the result into the neighbouring tile's border, so filtering does not show the seam.
4. **Draw the Switch glyphs** over the repaired area every frame:
   * size them from the glyph's ink box, clamped to a readable height (25–33 px on a 480-line card);
   * shrink a multi-button group to fit;
   * centre it on the detected caption column;
   * style it like the painting (shadow, outline, fill).

Lessons from that implementation:

* **Expect faint traces** on shaded or textured backgrounds. Barnyard-NX notes them on the Veggie camera row. Check each card at full size on a 1080p display, not only at 720p.
* **Special cases accumulate.** Barnyard-NX has seven card families with their own placement rules. Plan for a per-card override table from the start, and generate the rectangle tables with a measuring tool instead of by hand.
* **Re-measure after any localisation change.** A per-language table can silently miss a moved prompt.
* **Prefer glyph-only text** over a translated word. "A / +" replaced "Press enter or the space bar" with no translation needed.

## Lessons learned from the reference ports

From Street12-NX (console-verified, per its notes):

* **Check the active preset before drawing anything.** The card's letters must follow the preset the player will actually use. The console check found the profile on "Custom A", so the port fixed the preset at Select Sides to match the cards.
* **A shared fit is not enough for every callout.** Manual Lob Pass ended between two buttons until it got its own leader. Fix callouts one at a time; never rescale the whole controller.
* **One texture can serve several screens with different callouts.** The basic cards, the Advanced cards and the In-Game Manual share `c5c5aa5b…`. Context variants (`.manual`, `.advanced`) were needed. The Advanced cards were deferred in v0.90 and fixed in v0.91 only when a marker texture was found.
* **Footer prompts are menu prompts.** The footer bound its glyphs last in the frame. Treating them as gameplay glyphs produced "A BACK / B SELECT" until the last-bind rule was added.
* **Count stray leaders on each card**, not just correct ones. "0 stray leaders" was a release criterion.
* **Photos need provenance.** The angled photo's raw source had mirrored shoulder labels, so it had to be corrected before use. Its licence was never recorded. Record source and licence when the image is first chosen (`assets/controllers/README.md`).

From Barnyard-NX (source only; no hardware evidence reviewed):

* runtime repair keeps edited game art out of the release;
* text prompts that come from the live input map need no per-card maintenance; only the baked ones do.

## Visual requirements

* Keep the original art direction, scale and fonts.
* No arrow may end between two buttons. Street12-NX's Manual Lob Pass marker had to be fixed with its own leader.
* No text may overlap the picture.
* Text must be readable in handheld. At 720p, keep labels at 22 px or more and inside a 5 % safe area (64 px left and right, 36 px top and bottom).
* Use `examples/controller-diagram/make_photo_loading_card.py` as the starting layout for games that need a new card. It refuses a layout where a leader crosses another control or leader.
