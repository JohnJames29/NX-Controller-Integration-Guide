# WOTW-NX (Tom & Jerry: War of the Whiskers): reference study

The source inspected is the v0.94.1 "SaltyNX Audio Fix" candidate (the newest local package), from the source
archive shipped with it. The port runs the original Xbox (x86) game through an emulation/JIT engine, with native
platform hooks.

## Controller stack

| Area | File | What it does |
|---|---|---|
| Slots | `source/runtime/platform/controller_slots.h` | `AssignControllerSlots`: with Joy-Cons attached, Handheld = P1 and then connected wireless pads are **packed** in order. Otherwise No k → P k. `PlanControllerSupport` is the origin of the handheld single/multi rule. |
| Mapping | `source/runtime/platform/controller_mapping.h` | `OrientController` (sideways Joy-Cons, with game-specific SL/SR: a stick click acts as a shoulder modifier); `MapController(sample, ps2)` builds the 24-byte Xbox packet; `InputHistory` keeps per-slot packet numbers |
| Applet | `source/main.cpp` `showControllerPairing()` | A busy guard; closes the inline keyboard first; `hidLaShowControllerSupportForSystem(..., false)`; logs `rc`, `player_count` and `selected_id`; then `resetControllerSlots()` and neutral flags for every port |
| Triggers | `source/runtime/platform/feature_guest.inc` (`H_ModeTransition`), `tournament_guest.inc` | Main menu → Quick Game / Tournament (4→11) opens pairing for 4. Player setup → match re-pairs for 2 or 4 when the active human count needs it, unless already paired for that count. **On failure or cancel, the transition is reverted.** |
| Layout packages | `CONTROLS.md`, `tools/find_face_patches.py` | Two downloads: *Switch controls* (by letter: Xbox A on Switch A) and *PlayStation layout* (by position: Xbox A on Switch B). The second is made by patching four `ubfx`/`sbfx` instructions in the NRO. |
| Prompts | `assets/switch_controls/{A,B,X,Y,DPAD}.{svg,png,dds}` | 32×32 simple dark discs with a light ring and a letter (DejaVu Sans), drawn new (`CREDITS.md`), plus string overrides: "PRESS A" or "PRESS + BUTTON" |
| Shortcuts | `gameHostPoll` | **ZL+ZR+Plus** is an emergency exit, kept in the release. The older L+R+Minus host menu was removed in v0.94. |

## Best practices worth reusing

* The handheld single-mode versus multi-mode plan, with min 0 so attached P1 is kept.
* **Cancel restores the previous screen.** The player is never stranded on a screen that needs controllers.
* No repeat pairing when the slot count is already satisfied.
* The keyboard applet is closed before the controller applet.
* Pure, host-testable mapping modules (`controller_mapping.h` has no Horizon dependency), with native tests for both layouts.
* "Docking alone never determines attachment."

## Weaknesses

See [implementation-review.md](implementation-review.md#wotw-nx).
