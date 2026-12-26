# MVP Baseball 2005 NX (original Xbox, static recompilation): case study

Status: draft. Source-reviewed 2026-12-26 through the GitHub API. Nothing here has been checked on hardware by this
guide.

**Source.** [xsaja/mvpbaseball05-nx](https://github.com/xsaja/mvpbaseball05-nx), release v0.3.0 (2026-12-25), `main`
at `b62fa121`. The port is a static recompilation of the original Xbox executable, rendering through deko3d on the
Switch and Vulkan on the PC. It supports up to four players. Its code is **GPL-3.0**: nothing from it is copied into
this guide. The techniques below are described in our own words, and no game art is reproduced.

**Thanks to xsaja**, the port's developer, for testing the guide on a real port and for the notes on applying it.
Most of the lessons below are theirs; see [../CREDITS.md](../CREDITS.md).

## What this case study is, and is not

* The developer built the port's controls from the guide's **v0.2.0-draft documents only**. The port contains no
  `nxci` header or source file and none of the guide's code.
* It therefore shows that the documents can be followed by someone outside the project. It is **not** validation of
  `nxci`'s code, on hardware or otherwise, and closes no item in
  [hardware-validation-items.md](hardware-validation-items.md).
* The developer's own testing (PC Vulkan end to end, then the NRO) is reported by them and not repeated here.
* The port's controller icon was made from the guide's Evan-Amos views (see
  [../assets/controllers/README.md](../assets/controllers/README.md)).

## Controller stack

| Area | File | What it does |
|---|---|---|
| HID backend | `switch/input.cpp` | `padConfigureInput(4, HidNpadStyleSet_NpadStandard)`; player 1 is `padInitializeDefault` (handheld and No.1 merged), players 2–4 are No.2–No.4; every face, shoulder and trigger button is fed to the game as an analogue value of 0xFF or 0; rumble per player |
| Mapping | `switch/input.cpp`, `buttons_by_name` setting | By position by default (Switch B = Xbox A, and so on); a setting maps A/B/X/Y by letter instead |
| Extra buttons | `switch/input.cpp` | Switch L/R = Xbox triggers, ZL/ZR = White/Black (the reverse of this guide's default, see M2) |
| Port overlay | `switch/menu.cpp` | **− + R3** opens a settings overlay; the game keeps running behind it; no input reaches the game while it is open |
| Texture replacement | `switch/texture_dump.cpp`, `switch/texture_pack.cpp` | Dump and replace by content hash; `<hash>.png` replaces a texture, `<hash>.over.png` is drawn over the game's own texture |
| Glyph tooling | `tools/make_glyphs.py`, `tools/cutout_white.py` | Glyphs drawn from Kenney's CC0 letters, fitted to each original's visible box; a controller picture on white turned into a cut-out |
| Test input | `game/src/common/pad_script.cpp` | A scripted pad, with a second player for two-controller screens |

## Mapping as shipped

| Switch | Xbox | Notes |
|---|---|---|
| B (bottom) | A | Also confirms in menus (M1) |
| A (right) | B | Also goes back in menus |
| X (top) | Y | |
| Y (left) | X | |
| L / R | left / right trigger | The game's own prompts already call the triggers "L" and "R" |
| ZL / ZR | White / Black | Black is redrawn as ZR on the pitch HUD |
| − / + | Back / Start | |

## What it gets right

* **Gameplay by position.** The pitch-location and throw-to-base diamonds still point the way the thumb moves.
* **Prompts show the button pressed**, in both menus and play, drawn from Kenney's CC0 glyphs. The P1/P2 controller
  icon and its "CPU" outline are replaced with a Pro Controller picture.
* **No game art shipped.** Glyphs inside large HUD atlases are drawn over the game's own texture at load, so the pack
  holds only the developer's own drawings.
* **Zero cost when unused.** Nothing is hashed when the replacement folder is empty.
* **No hidden shortcuts** for quitting: closing the game is a menu item only.

## Where it differs from the guide

The findings, with severities, are in [implementation-review.md](implementation-review.md#mvp-baseball-2005-nx).
In short: one by-position table for menus and play (menus confirm with B), White/Black and the triggers swapped
relative to the default, no pairing applet, player 1 merged with the handheld, no hold type set, no disconnect grace,
and a button combination that opens a settings overlay over a running game.

## Lessons folded into the guide

| Lesson | Where |
|---|---|
| Finding the menu state in a recompilation, and the single-table fallback | [../docs/input-mapping.md](../docs/input-mapping.md) §4 |
| Triggers labelled L/R by the original UI: the narrow exception to White/Black → L/R | [../docs/input-mapping.md](../docs/input-mapping.md) §2 |
| Hash-matched runtime overlays for glyph atlases; disc detection; square plates; outline companions | [../docs/texture-replacement.md](../docs/texture-replacement.md) §5 |
| Two glyph styles for Kenney's silhouettes; no 1 px light rims | [../docs/button-prompts.md](../docs/button-prompts.md) §4 |
| Scaling large photos down before slow image processing | [../docs/controller-illustrations.md](../docs/controller-illustrations.md) §4 |
| Two-player screens, state-gated screens, a log line per replaced texture | [../docs/validation-checklist.md](../docs/validation-checklist.md) §6 |
| Port overlays pause the game | [../docs/controller-pairing.md](../docs/controller-pairing.md) §4 |

## The developer's suggestions and what the guide did with them

* **Overlays as the main method for atlases:** adopted.
* **Disc detection rules** (round discs measured from the bottom, a 2–3 px margin over the outline, pixels between
  neighbours given to the nearer disc, a manual list for misses): adopted.
* **Two visual styles and the 1 px rim warning:** adopted.
* **Linked outline textures** and **square plates for square glyphs:** adopted.
* **Testing checklist:** adopted.
* **Treat AI renders that closely resemble official photos as official photos:** already the guide's policy (the
  Gemini front view, View2, stays private); now stated in
  [../docs/controller-illustrations.md](../docs/controller-illustrations.md) §1.
* **Scale photos down before a pure-Python pass:** adopted.
* **"White/Black → ZL/ZR, triggers → L/R" as the general rule:** not adopted. The default stays White/Black → L/R and
  triggers → ZL/ZR; the port's choice is documented as an exception for games whose UI already labels the triggers
  L and R.
