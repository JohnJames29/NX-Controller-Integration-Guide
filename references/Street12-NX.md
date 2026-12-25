# Street12-NX (FIFA Street, 2012): reference study

The sources inspected are the original and **Ultimate** Street12-NX repositories at v0.91.0 Beta (Ultimate head
`d3c02089`), and the v0.90.0/v0.91.0 release and installer bundles (their textures are byte-identical). This is a
static recompilation of the Xbox 360 game on the ReXGlue SDK, with deko3d rendering. The controller changes up to
v1.0.0 (Ultimate `33d4b46a`, 2026-12-25) are summarised at the end; the rest of this page describes v0.91.0.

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

## v1.0.0 (2026-12-25): controller changes

Inspected in STREET12-NX-ultimate at `33d4b46a` (v1.0.0, 24 commits after `d3c02089`). The v1.0.0 notes name `a2439bd9`
as the code the maintainer confirmed on the Switch OLED (stable 60 fps, stock clocks); v1.0.0 changes only name,
version and logging. Evidence levels below are the project's own; nxci has not re-tested any of it.

* **Select Sides strip (`768127a7`).** Each player is drawn as two quads: the controller icon (`475c92245ee8ea73`) and a
  colour strip under it (`49d1a59ed6fe3db0`, 128×32, tinted per player; only its alpha shows). The strip was cut to the
  Xbox 360 pad's belly, so under the Pro Controller it left a gap. The strip's texture is now replaced too, cut from
  the Pro Controller's outline, and the icon has its original size again, 9 rows lower (box (5, 14, 124, 96), zoom
  0.88). The maintainer confirmed Select Sides on the OLED (H, for Street12-NX). Guide rule:
  [texture-replacement.md](../docs/texture-replacement.md) "Replace the companion quads too"; tool:
  `tools/highlight_strip.py`; measured placement: `examples/controller-diagram/street12_targets.json`.
* **L+R+ZR removed (`288796ed`).** No button combination opens the applet any more; Select Sides is the only trigger.
  The automatic applet after every pad disconnects is still there (`EnumerateDevices`, docked or tabletop, 3 s after
  start, at most once per 5 s), and still does not pause the match first.
* **L+R+ZL GPU lap off by default** (`input_lr_zl_ab_lap = false`, port 715). The code is still in the driver behind
  the setting; the developer windows on L+R + D-pad are off too (`input_lr_dpad_menus = false`).
* **Right-stick skill moves (`f383e8e7`, BSD-3 SDK layer: `sdk/include/rex/input/switch/switch_stick_math.h`).** The
  OLED logs showed 0 right-stick flicks latched in 9 minutes. Two causes:
  * the game's own dead zone (8689 of 32767, 26.5 %, then a quadratic rescale) crushed the Switch sticks' circular
    rim, which Street12-NX measured at about 80–90 % of full scale;
  * the driver polled HID on every guest call, including `EnumerateDevices`, `SetDeviceVibration` and `GetKeystroke`,
    and those calls cleared the latch before the game's real read saw it.

  The fix: a purely radial outer-ring normalisation (`input_stick_outer_ring_pct = 88` in Street12-NX's Switch
  defaults; the angle is unchanged), and a `RightStickFlickTracker` (peak ≥ 55 % of full tilt, latched only from
  near neutral ≤ 30 %, substituted when the stick is back near neutral or the peak is ≥ 1.2× the current radius;
  only the game's `GetDeviceState` consumes it). Not used for sideways single Joy-Cons. Evidence: PC unit test (A),
  Ryujinx (E), and **hardware (H): the maintainer tested v1.0.0's right-stick skill moves on their own Switch OLED and
  reported the fix working (2026-12-25)**. Not recorded: firmware version, controller type, docked or handheld.
  nxci's optional `StickOptions` (docs/performance.md) follow the same design, written independently; that H result
  is Street12-NX's, not nxci's.
* **Disconnect grace** still reports the last state during the 1000 ms grace (S5).
