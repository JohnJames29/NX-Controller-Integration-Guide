# Barnyard-NX (Barnyard, 2006 PC): reference study

Status: draft. Source-reviewed 2026-12-14. Nothing here has been checked on hardware by this guide.

**Source.** The v0.92.0 GitHub source archive from the port's public Releases page (tag `v0.92.0`, commit
`8d6a7b4`, published 2026-12-12; 5,220 files). v0.92.0 has no binary assets attached; v0.90.0 has a
`Barnyard-NX-Source.zip`, which was not needed. The archive was read in a scratch folder and is not copied into this
guide (see `private/README.md`). The earlier binary-only notes are superseded.

The port is a native Switch build of **OpenBarnyard**, a decompilation of the PC game on the Toshi engine. It renders
through OpenGL on Mesa and shares the input code of the project's WebAssembly build: `TInputWASMDeviceController`
reads a `PadState`, which the browser fills on the web and libnx fills on the Switch. It is a **single-player** game.

## Controller stack

| Area | File | What it does |
|---|---|---|
| HID backend | `Toshi/Source/Platform/Switch/Input/TPad_Switch.cpp` (99 lines) | `padConfigureInput(1, HidNpadStyleSet_NpadStandard)`, `padInitializeDefault`, one `PadState`; maps 16 Switch buttons to the engine's XInput-style bits, sticks normalised by `JOYSTICK_MAX`, Y inverted |
| Button names in text | `OpenBarnyard/Source/Input/AInputMapManager.cpp:267` `Switch_GetButtonName` | Doodad → "A", "ZL", "L Stick"… for every input tag in the game's strings |
| Inline prompt glyphs | `Toshi/Source/GUI/TSwitchPrompts.{h,cpp}`, `T2GUIFont.{h,cpp}` | Kenney glyph atlas embedded in the NRO; glyphs are private-use characters drawn by the font renderer |
| Text → glyph | `OpenBarnyard/Source/Locale/ALocale.cpp:333–359` `FormatInputTags` | `%c_Map[Command]` tags resolve through the **live input map** (command → doodad → glyph) |
| Glyph texture overrides | `OpenBarnyard/Source/Assets/AMaterialLibrary.cpp:79–115`, `nx/glyphs/make-glyphs.ps1` | Name-based override of `gc_*`, `ps2_*` and `PC_Arrow_Keys` textures with Kenney A/B/X/Y and D-pad |
| Loading cards | `OpenBarnyard/Source/Platform/Switch/ASwitchLoadingPrompts.cpp`, `ASwitchLoadingPromptLayouts.inc` | Paints out the PC keyboard prompts baked into each card **at load time**, then draws Switch glyphs on top |
| Controls page | `OpenBarnyard/Source/GameInterface/AControlOptionsState.cpp` | Hides the mouse-only sensitivity slider; keeps Invert camera Y |
| Prompt choice | `OpenBarnyard/Source/Input/AInputHandler.h:180` | `IsControllerUsed()` and `IsControllerXInput()` return true on Switch, so the keyboard glyph set is never picked |

## Pairing and players

* **No controller applet.** No `hidLa*` call exists in the source.
* `padConfigureInput(1, …)` plus `padInitializeDefault` reads Handheld and No.1 as one player. Any controller works for player 1.
* There is no disconnect handling. A controller that goes away reads as neutral, and the game is not paused.
* `HidNpadStyleSet_NpadStandard` includes the single Joy-Con styles, but nothing rotates a sideways Joy-Con's buttons or stick. Whether a lone sideways Joy-Con is usable is unverified ([hardware item 22](hardware-validation-items.md)).

For a single-player game this is acceptable. The guide's applet, slot table and sideways handling are for multiplayer
ports or when the setup should be explicit.

## Input mapping: **by label**

`TPad_Switch.cpp:52` maps `HidNpadButton_A` → Xbox A, B → B, X → X, Y → Y, L/R → LB/RB, ZL/ZR → LT/RT.

* **Benefit:** the letters in the original prompts and strings name the right Switch button without any glyph changes. The game's menus confirm with A (right, as on Switch) and go back with **Y**, the original PC/Xbox binding (`docs/known-issues.md`: "A Select / Y Back").
* **Cost:** the face-button **positions** move. Xbox A is the bottom button, but Switch A is on the right. For a slow-paced adventure with few timed inputs, the port judged that letter consistency matters more than muscle memory. The guide's default (positional gameplay, Nintendo menus) suits action and sports games better. [../docs/input-mapping.md](../docs/input-mapping.md) §2 ("Label mapping") lists when to pick each.
* **Validation practice worth copying:** the port dumped the game's runtime bindings on Switch (`Controls_Win.trb`). It compared them with every game state's command handling and found no mismatches. Then it checked each menu live in Ryujinx.

## Kenney button prompts

Barnyard-NX is the only reference port that uses **Kenney Input Prompts** (1.5A, CC0). The licence is shipped in
`nx/glyphs/License-Kenney.txt` and `web/release/licenses/`, and it is credited in the README and the installer.

### 1. Inline glyphs in text (the font renderer)

Its strongest prompt technique, and the one this guide now recommends for engines whose text is drawn by the port's
own font code. See [../docs/button-prompts.md](../docs/button-prompts.md) §6.

* `nx/glyphs/make-prompt-atlas.ps1` packs 27 Kenney `Default` glyphs into a 512×256 atlas: 8 columns of 64 px cells, each glyph drawn at 60×60 with a 2 px margin, in engine doodad order. It also covers the D-pad directions, ±, stick presses, the L/R sticks and their directions, L/R/ZL/ZR.
* The atlas is embedded in the executable with `.incbin` (`TSwitchPrompts.cpp`), so prompts cannot go missing with the data folder. If it fails to load, an error is logged.
* Each doodad maps to a private-use character, `U+E000 + (doodad − BUTTON_DPAD_UP)`. `FormatInputTags` writes that character into the string, so wrapping, centring and width measurement all treat the glyph as text.
* **Visible-box sizing.** On first use, `GetBounds` scans each cell's alpha (≥ 16) and stores its ink box with 1–2 px padding. The width comes from the ink box, not from the 64 px cell. The prompt height is 0.86 × the font's cap height (`'H'`). The glyph is centred on the cap centre, and its advance is the ink width plus 0.12 × the height (`T2GUIFont.h:122–138`, `T2GUIFont.cpp:180–198`). This is the same principle as `tools/prompt_fit.py`: size by what is visible.
* **Colour.** Any non-black text colour draws the glyph white with the text's alpha, so a white glyph keeps its look inside coloured text. Black (shadow passes) stays black.

### 2. Glyph texture overrides

* The game's own glyph textures are replaced by name, through the community-patch override loader: `Data\Textures\<name>`, plus a Switch-only fallback to `Data\Textures\Misc\` for names starting with `gc_`, `ps2_` or `PC_Arrow_Keys.`.
* By label: GameCube A / PS2 cross → Switch A; B / circle → B; X / square → X; Y / triangle → Y; PC arrow keys → D-pad.
* `make-glyphs.ps1` writes 32-bit TGA files.
* **All 25 files are the same 64×64 glyph.** `gc_A` and `gc_A_sm` are identical, and so are `ps2_cross`, `_big`, `_big_lit` and `_big_old`. So:
  * the **highlighted (`_lit`) state** is lost;
  * the small and large variants share one image. If a texture section addresses the original small texture in pixels, the glyph could be cropped. The port's notes flag the same risk for `PC_Arrow_Keys`.

  This could not be checked without game data ([hardware item 23](hardware-validation-items.md)).
* **Lesson from a reverted change (`docs/known-issues.md`).** `enter_icon.tga` looked like a prompt but is the world-space arrow above doors. Overriding it turned the barn door arrow into an A glyph. Before replacing a texture, **confirm its on-screen role**, not just its name.
* **Lesson from a fixed bug.** The `Misc` fallback once compared the whole file name against a bare prefix, so two overrides never loaded. Log every override hit and miss in debug builds.

### 3. Loading and instruction cards

The cards are 638×477 paintings, split into six DDS tiles. Their PC keyboard prompts are baked into the paint. There
was no clean source to redraw from, and the port must not ship modified copyrighted art (its web installer works only
on the user's own game files). So the port repairs the cards **at runtime**:

1. `ReplaceBakedPrompts` runs when a 6-tile `bkg_*` texture library loads (`AMaterialLibrary.cpp:36`). It validates the DDS headers and tile sizes (256/128 × 256, 24- or 32-bit), and gives up on anything unexpected.
2. **Layouts.** Each card has a hand-measured table of prompt rectangles (half-scale coordinates) with one to three buttons each. There are 28 base layouts and 135 localized tables (`ASwitchLoadingPromptLayouts.inc`); the release notes count 166 updated cards.
3. **Inpainting** (`RepairPaper`):
   * a colour test classifies "paper" pixels;
   * gold caption text near a rectangle is protected;
   * each masked run starts as a linear blend between paper samples to its left and right;
   * 32–96 relaxation passes follow, anisotropic on shaded rows;
   * edges are optionally feathered;
   * tile seams are mirrored so bilinear filtering does not show them.
4. **Overlay** (`Draw`, from `AGUIPicture`). Each rectangle gets its Switch glyphs, sized from the ink-box widths and clamped to 25–33 px high. They are shrunk to fit, and centred between the detected gold caption edges. Each glyph is drawn three times — shadow (`0x80352317`, offset 1.7/2.8), a four-way outline (`0xFF3A291D`, ±1.45) and a cream fill (`0xFFFFF1CB`) — so it matches the painted style.
5. **Results.** The port's notes record faint repair traces on shaded rows ("Veggie camera row"). There are per-card special cases for bicycle, Whack-a-Rac, sunglasses, Barntender, inventory, text messages and Barn Pool. The CPU repair runs once per card load, and the overlay is drawn each frame.

The minigame instruction screen replaced the English-only "Press enter or the space bar" with "A / +" glyphs, which
need no translation. A also dismisses the screen, as well as + (`AMiniGameInstructionState.cpp:54–58, 133–137`).

### 4. Loader robustness on emulator

`AGUISystem.cpp:196`: when cards changed, the new tiles reused the freed tiles' GPU memory, and Ryujinx then sampled
whole 256×256 tiles as black. Loading the new picture **before** releasing the old one fixed it. The same order is
recommended for any replaced texture that swaps often (see [../docs/texture-replacement.md](../docs/texture-replacement.md)).

## Controller settings

* There is no remap UI, and none was added (consistent with [../docs/controller-settings.md](../docs/controller-settings.md) §1).
* The mouse sensitivity slider is hidden on Switch, because it never affected the pad.
* The Invert camera Y label is hard-coded in six languages in C++, because the game's locale has no matching string. It works, but the text sits outside the locale table, so translators cannot find it. A port-side string table is better.

## Best practices worth reusing

* Prompts in text resolved from the **live input map**: one source of truth for bindings and prompts.
* Inline private-use glyphs with ink-box sizing, cap-height scaling and an embedded atlas.
* Runtime repair of baked prompts, so the port never redistributes modified game art.
* Glyph styling (shadow, outline, fill) matched to the host art.
* Language-free glyph prompts instead of translated "Press …" strings.
* Binding audit against dumped runtime data, then live checks per menu.
* The Kenney CC0 licence and credit shipped with the release.

## Weaknesses

See [implementation-review.md](implementation-review.md#barnyard-nx).
