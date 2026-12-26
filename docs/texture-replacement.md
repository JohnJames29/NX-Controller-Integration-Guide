# Finding every prompt and replacing textures safely

Status: draft.

## 1. The UI audit

One replaced atlas never fixes every prompt. Go through the whole game and record each place a button is named or
shown:

| Area | Look for |
|---|---|
| First launch, title, "Press START" | Strings, glyphs, attract-mode videos |
| Main, pause, settings, save/load, confirmation dialogs | Footers ("A Select B Back"), dialog buttons |
| Controller configuration screens | Diagrams, action lists, preset names |
| HUD | Context prompts, skill-move lists, trick icons |
| Tutorials, the manual, hints, loading tips | Strings with button names, diagrams |
| **Controller instructional loading screens** | See [instructional-loading-screens.md](instructional-loading-screens.md) |
| Character, team and side selection; multiplayer lobbies | Controller icons, "Press A to join" |
| Minigames, QTEs | Timed prompts, often separate textures with animation frames |
| Achievement and trophy UI | Descriptions that name buttons ("Win without pressing B") |
| Videos and static images | Prompts baked into FMV or splash images: re-encode, overlay, or accept and document |
| Fonts | Private-use code points that draw button glyphs |

For each entry record: the screen, the form (texture, string, font or video), the identifier (hash, string ID, code
point), what it shows now, what it must show, and the context it describes (menu or gameplay). This list becomes the
manifest's `screens`.

## 2. Finding the assets

* **Texture census.** Count the small textures bound per time window by content hash, then open the screen and diff (Street12-NX: `street12_texture_census`).
* **Texture dump**, keyed by a content hash of the texels, not by guest address. Addresses change every load: Street12-NX saw the HUD textures recreated, at new pointers, on every resume.
* **String tables.** Search the locale for "LB", "RT", "Back", "START", "Cross", the private-use code points and `<button>` tags.
* **RenderDoc** on the PC build of a recompilation: find the draw that shows the prompt and the texture it samples.
* **Binary search.** If a prompt survives every replacement, it may be part of a larger texture: the diagram itself, a baked tip image, or a video.

## 3. Replacing without damaging unrelated assets

* **Key by content hash**, never by name or size alone. Different textures can share a size and format.
* **Keep the format.** Encode to the original's format (DXT1/3/5, BC7, linear or tiled). `tools/nxci_dds.py` writes exact uncompressed BGRA. Convert with your engine's encoder if the loader needs BCn. Street12-NX's generator writes DXT5 directly, choosing endpoints per block to keep a small yellow dash on a dark button from turning off-palette.
* **DXT5 procedure (no port changes needed).** For a loader that expects DXT5 (BC3), as Street12-NX's does:
  1. Prepare the RGBA PNG at the original texture's exact size.
  2. Run `python tools/dxt5.py texture.png <hash>.dds --check`. The header is `DDS `, flags 0x81007, FourCC DXT5 and one mip level, with byte length 128 + (w/4)(h/4)·16: the same layout as Street12-NX's replacement files. The encoder keeps saturated thin details (callout leaders) on their hue, and alpha 0 and 255 exact.
  3. Check the printed PSNR (visible colour about 37–40 dB for controller art), or run `tools/validate_controller_assets.py`. It verifies the format, the length and a Pillow decode against a quality floor.
  4. Copy the file into the port's replacement folder under the original hash name, including `.manual` / `.advanced` variant suffixes. Do this only after approval.

  If the port's loader needs mip levels, generate them before encoding. Street12-NX's files use one level.
* **Keep the dimensions**, or an exact multiple when the loader supports it. Then the UV layout and the HUD placement are unchanged.
* **A texture can be reused** in many places. Before replacing a shared texture, list every screen that binds it. If they need different content, use **context variants** selected at bind time: Street12-NX selects by marker textures seen in the last N frames.
* **A texture can be recreated.** A pointer freed and reused for another texture must never be patched. Street12-NX re-checks the texture header before each write, and drops the entry otherwise.
* **Texture memory addresses.** Street12-NX found that a system-heap address (0xE0000000 and up) maps one page further in physical memory; writing to it corrupted another page. Translate guest addresses exactly as the runtime does.
* **Confirm each texture's on-screen role before overriding it.** A name that looks like a prompt may be world geometry. Barnyard-NX's `enter_icon` was the arrow above doors, and replacing it put an A glyph on the barn door; the change was reverted. Keep an explicit allow-list of overridden names or hashes, each with the screen where it was confirmed. Never override by prefix alone.
* **Fit every variant separately.** Size variants (`_sm`, `_big`) and state variants (`_lit`, pressed, disabled) need their own fitted replacement. Giving them all one file, as Barnyard-NX does, loses the highlight state and risks cropping where the engine addresses the original texture in pixels.
* **Replace the companion quads too.** A controller icon is often drawn with a second quad that moves and scales with it: a player-colour strip, a shadow or a selection glow, cut to the original pad's shape and tinted at the draw. Replace only the icon and the two no longer meet. Street12-NX's Select Sides strip was a dome cut to the Xbox 360 pad's belly, and under the Pro Controller (a flat belly, steep grips) it left a gap at every size of the icon. v1.0.0 fixed it by replacing the strip's own texture (`49d1a59ed6fe3db0`) as well, cut from the new controller's outline, and by restoring the icon's original size (9 rows lower, so the belly sits on the strip quad's top row). `tools/highlight_strip.py` cuts such a strip for any game: the space between the grips under the belly, grown 2 texels under the controller, near white so the game's tint shows. Its report gives the largest gap left (0 when flush). Measure where the strip quad lies on the icon (origin and scale) on a screenshot of the original screen, and check all player colours, entry and re-entry.
* **Log override hits and misses** in debug builds. A Barnyard-NX fallback compared a whole file name against a bare prefix, so two overrides silently never loaded.
* **Create the new texture before releasing the old one** when a screen swaps large replaced textures. Barnyard-NX's loading-card tiles reused freed GPU memory and showed as solid black tiles on Ryujinx until the order was changed.
* **Load once.** Upload replacements and variants at the texture's creation. At bind time, only switch descriptors or fetch constants. Do not re-upload per frame (see [performance.md](performance.md)).

## 4. Prompts that change meaning with context

When the same glyph texture must read differently in menus and in play (Xbox A is Switch A in menus and Switch B in
play), choose one of these approaches:

* **Swap partner glyphs.** Point the A texture at B's texels while gameplay is described (Street12-NX: `street12_glyph_pairs`). This needs no new art, and it is exact when the original's glyphs share a style.
* **Variant files.** Use `<hash>.play.dds` and `<hash>.menu.dds`.
* **Runtime draw.** If the engine draws prompts through code you control, call `ResolvePrompt` and pick the glyph directly. This is the best option in decompilations. For prompts inside text, use inline private-use glyphs ([button-prompts.md](button-prompts.md) §6).
* **Repair baked prompts at runtime.** When prompts are painted into images with no clean source, and the port must not ship edited game art, paint the old prompt out when the texture loads, then draw the new glyph on top. Barnyard-NX does this for its loading cards ([instructional-loading-screens.md](instructional-loading-screens.md), "Cards with prompts baked into the painting").

Detect context from game state where possible. Marker textures (a texture only the live match's HUD binds) work in
recompilations but need care:

* Overlays that hide the HUD look like leaving the match. Use a frame window, as Street12-NX does: 8 frames for "live".
* Several bindings in one frame may need per-bind decisions (Street12-NX's footer rule).

## 5. Glyph atlases and runtime overlays

Most prompts in a console game are not standalone textures. They sit inside large HUD atlases (512×256, 1024×512),
next to glyphs for other platforms that the game never shows. MVP Baseball 2005 NX
([../references/MVP-Baseball-2005-NX.md](../references/MVP-Baseball-2005-NX.md)) replaced its menu, pitching and
baserunning prompts this way without shipping any game art.

**Prefer an overlay to a replacement for atlases.** Ship only your own glyphs, positioned at the original's
coordinates, and draw them over the game's texture when it loads (MVP names these files `<hash>.over.png`, next to
`<hash>.png` for full replacements). The pack then holds no game art, and a small layout difference between versions
moves nothing else in the atlas.

**Make the hash stable.** Hash all of the texture's guest data together with its format, size and palette. The same
texture then has the same name in every run and on both the PC and the Switch, so you can find it on the PC build and
ship it for the Switch. Skip hashing entirely when the replacement folder is empty, so normal play costs nothing. Read
the PNGs with the same decoder on every platform.

**Finding button discs automatically.** Colour alone is not enough:

* Specular highlights make the measured box shorter than the disc, and its top edge shows through. Treat discs as
  round: box height = box width, measured from the bottom.
* Cover the original's outline with a 2–3 px margin.
* Narrow letters push the fill ratio outside the expected range: allow for it.
* Neighbouring discs overlap. Give each pixel between two discs to the nearer one.
* Keep a manual list of boxes for the discs detection misses, and use it over the detected box.

**Square glyphs** need a full square plate, not a rounded shoulder shape ([button-prompts.md](button-prompts.md) §4).

**Linked outline textures.** A controller icon may come with a separate outline texture that the game draws behind it
(MVP's "CPU" outline, also drawn behind each player's icon). Replace both from the same silhouette, or the old shape
shows around the new icon. Fill the original's box on both axes, add a halo and a soft drop shadow, and keep the
outline slightly inside the icon. This is the same problem as the companion quads in §3.

**Test the screens a quick run misses**: two-player screens, and screens shown only in some game states. Log one line
per replaced texture so a hardware log proves each one loaded ([validation-checklist.md](validation-checklist.md) §6).
