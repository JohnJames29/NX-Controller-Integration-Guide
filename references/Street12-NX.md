# Street12-NX (FIFA Street, 2012): reference study

The sources inspected are the original and **Ultimate** Street12-NX repositories at v0.91.0 Beta (Ultimate head
`d3c02089`), and the v0.90.0/v0.91.0 release and installer bundles (their textures are byte-identical). This is a
static recompilation of the Xbox 360 game on the ReXGlue SDK, with deko3d rendering.

## Controller stack

| Area | File | What it does |
|---|---|---|
| Driver | `sdk/src/input/switch/switch_input_driver.cpp` (≈1,640 lines, BSD-3) | libnx HID, 5 slots (Handheld + No1–No4), per-player Xbox←Switch tables, sideways Joy-Cons, latching, rumble thread, menu shortcuts, applet |
| Mode / plan | `sdk/include/rex/input/switch/switch_pairing_plan.h` | `DetectConsoleMode`, `PlanControllerSupport` (from WOTW-NX), `AssignPlayerNumber` |
| Context controls and glyphs | `app/src/renut_engine/street12_glyphs.cpp` (GPL-3) | Live-match markers → layout override; glyph partner swap; footer rule; manual/advanced diagram variants; Select Sides pairing marker |
| Prompt and diagram art | `tools/street12_make_glyphs.py` (GPL-3) | 21 redrawn textures; photo placement (`DIAGRAM_FIT`, `CUSTOMISE_FIT`); leader lines; its own DXT5 encoder |
| Overlay menu | `app/src/game_menu.cpp` | Settings, Achievements, and P1–P4 Controls tabs (per-player remap), opened with **+ and −** |
| Text | `app/src/street12_locale.cpp` | Patches `locale.big` (e.g. "Controller 1", "your Nintendo Switch console") |

## Pairing

* **Trigger.** The Select Sides screen's controller icon texture (`street12_pairing_marker = 475c92245ee8ea73`) is first drawn after 60 frames (about 2 s at 30 fps) without it, outside a live match. That calls `rex_input_show_controller_applet()` → `RequestControllerApplet()` on the UI thread.
* **Plan.** WOTW-NX's rules: handheld solo `{1,1,single}`; handheld multiplayer `{0,3}`; otherwise `{1,4}`. `take_over`, `left_justify` and `joy_dual` are on. `hidLaShowControllerSupportForSystem(..., false)`.
* **After the applet.** It re-polls every slot, clears latches, arms a gate (the face buttons, ±, ZL and ZR stay hidden until released, with a minimum of 250 ms), and re-numbers connections.
* **Console-verified** (per the project's notes): shown on each entry to Select Sides, docked and handheld; returns with the correct assignment; not shown in matches.
* **Also reaches the applet:**
  * **L+R+ZR** (fires when ZR is released, if ZL was not pressed during the same L+R hold), in `DispatchMenuShortcuts`;
  * an **automatic path**: in docked or tabletop mode, when every pad has gone (or on a switch from handheld to another mode with no pads), at most once per 5 s.

## Input mapping

* Per-player `ButtonTable`s, two layouts each: [0] by letter, [1] by position.
* `rex_input_set_layout_override(live)` chooses the layout. Live = a HUD-only marker texture was bound within 8 frames. The switch happens only when no face button is held.
* Triggers are digital (0xFF / 0).
* The stick dead zone is optional (`input_stick_deadzone`).
* The overlay remap (`input_pN_*`) applies to both layouts.

## Prompts, diagrams and loading screens

These are documented in [../docs/instructional-loading-screens.md](../docs/instructional-loading-screens.md) and
[../docs/controller-settings.md](../docs/controller-settings.md). The images are inventoried in
[../assets/controllers/README.md](../assets/controllers/README.md).

## Best practices worth reusing

* System player numbering, with Handheld and No1 kept separate.
* A disconnect grace period.
* A context switch only when no face button is held.
* A neutral gate after the applet.
* Prompts that follow context through glyph partner swaps, plus the footer rule.
* Diagram placement by a fitted uniform transform, with leaders and context variants instead of stretching.
* Latching taps and flicks that happen between game reads.
* Weak C symbols between the app and the driver.

## Weaknesses

See [implementation-review.md](implementation-review.md#street12-nx).
