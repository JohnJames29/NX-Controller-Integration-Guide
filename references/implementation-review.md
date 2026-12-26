# Implementation review: weaknesses and improvements

Status: draft. Every finding below comes from source inspection unless marked otherwise. Severity:

* **High**: wrong or interrupting behaviour a player will meet.
* **Medium**: inconsistency or fragility.
* **Low**: polish.

## Street12-NX

| # | Severity | Finding | Where | Recommendation |
|---|---|---|---|---|
| S1 | **High** | **L+R+ZR opens the pairing applet** (on ZR release, unless ZL was pressed in the same L+R hold). This is the reported "three or four shoulder buttons open pairing" bug. LB+RB+RT is a normal hold in a football game. | `switch_input_driver.cpp` `DispatchMenuShortcuts` | Remove the shortcut. Pair only from Select Sides and an explicit menu item (nxci `PairingTrigger`). |
| S2 | **High** | **L+R+ZL toggles a GPU A/B profiling lap** in release builds | same | Compile out of release builds, or move behind a debug-only cvar |
| S3 | Medium | Shoulder combos are not exclusive: while L+R are held, every ZL/ZR press is tracked as a shortcut candidate. The game still receives the buttons, but the action fires after the gameplay input. | same | Removed with S1 and S2 |
| S4 | Medium | **Automatic applet when every pad disconnects** (docked or tabletop), from `EnumerateDevices`. It can appear mid-match without pausing the game first. | `EnumerateDevices` | Pause the match first, then show the applet from the game's pause path |
| S5 | Medium | During the 1000 ms disconnect grace period the **last state** is reported, so a held button (sprint) stays held after the controller has gone | `Poll` grace branch | Report neutral during the grace period (nxci does) |
| S6 | Medium (inferred, not observed) | The pairing trigger depends on the Select Sides icon texture being drawn. Anything that stops the game drawing that icon for more than 60 game frames while the player is still on Select Sides counts as leaving. That could be a game sub-dialog, or an overlay if it pauses the game's rendering. When the icon returns, the applet **re-opens**. | `street12_glyphs.cpp` `kPairingGapFrames` | Pass "overlay/dialog open" as a suppression input; prefer a code hook on the screen transition if one is found |
| S7 | Medium | Policy is "every entry": going back from team select to Select Sides asks again even when nothing changed | same | `kWhenChanged` |
| S8 | Medium | Cancelling the applet is not distinguished from confirming it (only `R_FAILED` is logged). Because the trigger is passive, the game simply stays on Select Sides, which is acceptable, but the port cannot react to a cancel. | `ShowControllerApplet` | Classify `LibnxError_LibAppletBadExit` as cancelled (nxci does) |
| S9 | Medium | **The overlay remap (P1–P4 Controls) desynchronises prompts.** The glyph swap is a fixed A↔B, X↔Y pair, and the diagrams and cards are static. Any `input_pN_*` override changes input only. | `game_menu.cpp`, `street12_glyphs.cpp` | Remove the remap, or drive glyph selection from the per-player table and warn that static cards show defaults |
| S10 | Medium | The remap rows are labelled **"Xbox A", "Xbox LB" …**, names a Switch player cannot see | `game_menu.cpp` `MakeControls` | Label by game action ("Pass") or by the default Switch button |
| S11 | Low | The face-button layout and the applet use only 4 players (`kPlayerCount = 4`, `std::clamp(…, 1, 4)`) | `switch_pairing_plan.h` | Fine for FIFA Street (4 players), but parameterise it in the shared SDK (nxci supports 1–8, with the HOS 8.0.0 cap) |
| S12 | Low | Input is polled per guest read (`FindSlot` → `Poll`), so two reads in one frame can see different states, and the press-latching mechanism is needed to recover lost taps | `GetDeviceState` | Poll once per frame and serve the cache; keep latching for sub-frame taps |
| S13 | **High (licensing)** | The **Pro Controller pictures are Nintendo product photographs** with Nintendo logos, shipped inside the public release textures. Their provenance is not recorded. | `tools/art/*.jpg`, `c5c5aa5b…`, `91c12ac7…`, `475c9224…`, `9d297de2…` | Replace them with a cleared picture (the angled Pro Controller in `assets/controllers/pro-controller-angled/` fits the same `DIAGRAM_FIT` method) in the next release |
| S14 | Low | Advanced Offence and Defence cards were "deferred" in v0.90 and fixed in v0.91 with a marker variant. The marker is a census-picked texture, which is fragile if the game reuses it elsewhere. | notes | Keep the variant, and add a regression capture of each card to the release checklist |
| S15 | Low | The handheld multiplayer LED mismatch (No1 lights player 1 but is player 2) is not explained to players | — | Add a one-line note on the multiplayer screen |

Status in Street12-NX v1.0.0 (`33d4b46a`, source inspection; see [Street12-NX.md](Street12-NX.md#v100-2026-12-25-controller-changes)):

* **S1 fixed**: the L+R+ZR shortcut is removed (`288796ed`).
* **S2 mitigated**: L+R+ZL is off by default (`input_lr_zl_ab_lap = false`, port 715); the code remains behind the setting.
* **S3 gone with S1 and S2** in default settings.
* **S4 and S5 still present.**
* **S12**: still polled per guest read; the right-stick flick loss it caused is fixed (the maintainer confirmed it on the Switch OLED) by a tracker that only the game's real read consumes, plus outer-ring stick normalisation (`f383e8e7`).
* **New, fixed**: the Select Sides colour strip left a gap under the Pro Controller until its texture was replaced too (`768127a7`).

**What Street12-NX does better than anything else surveyed:**

* the fitted diagram placement with leaders and context variants;
* the context-dependent glyphs, including the footer rule;
* the latching of taps and flicks;
* the console-verified Select Sides trigger.

These are the foundations of the guide.

## WOTW-NX

| # | Severity | Finding | Where | Recommendation |
|---|---|---|---|---|
| W1 | Medium | **Gameplay positions are not preserved by default.** The "Switch controls" package maps by letter (Xbox A = Switch A, on the right), so muscle memory from the original is lost. The positional layout exists only as a separate "PlayStation layout" download. | `controller_mapping.h`, packaging | One build. Gameplay positional by default; the letter layout, if offered, as a setting. |
| W2 | Medium | **Layout is a separate binary** (patched NRO), not a setting, so changing it requires a reinstall | `find_face_patches.py` | A runtime setting saved in the config |
| W3 | Medium | Menus and gameplay share one table: with the PlayStation layout, **menu confirm is B** ("Ordinary PlayStation menu confirmation remains B"), against the Switch convention | `CONTROLS.md` | Use separate menu and gameplay tables (nxci `ContextMapper`) |
| W4 | Low | **ZL+ZR+Plus emergency exit** ships in release. It is unlikely in play, but it is a button combination that quits the game. | `gameHostPoll` | Debug builds only, or require a long hold plus a confirmation |
| W5 | Low | With Joy-Cons attached, wireless pads are **packed** behind P1, so LED numbers and game players can differ, and they shift when a middle pad disconnects | `AssignControllerSlots` | System numbering (nxci) |
| W6 | Low | Applet cap hard-limited to 4 | `PlanControllerSupport` | Parameterise (nxci) |
| W7 | Low | The prompt art is a simple generic disc. It is correct, but it is not matched to the game's cartoon UI and offers no Nintendo/original choice. | `assets/switch_controls` | Kenney filled glyphs fitted with `prompt_fit.py`, plus the first-launch choice |

**What WOTW-NX does better:**

* cancel restores the previous screen;
* closing the keyboard before the applet;
* pure, host-tested mapping modules;
* the clearly documented sideways Joy-Con chord rules (SL alone on release = Tag; SR = Block; SL+SR = Taunt).

## Barnyard-NX

Source v0.92.0 (`8d6a7b4`), reviewed 2026-12-14 (see [Barnyard-NX.md](Barnyard-NX.md)). The game is single player.

| # | Severity | Finding | Where | Recommendation |
|---|---|---|---|---|
| B1 | Medium | **Menus go back with Y** (the original binding kept by label mapping). Switch players expect B. | `TPad_Switch.cpp`, menu input maps | Also accept B as back in menus and show B in the footer (nxci menu table) |
| B2 | Medium | **All glyph variants share one 64×64 image.** `_lit` (highlight) and `_old` lose their meaning, and `_sm` gets the same art as the large size. If a texture section addresses pixels of the original small texture, the glyph is cropped (unverified). | `make-glyphs.ps1`, `nx/glyphs/Misc` | Fit each variant to its own original box (`prompt_fit.py`), and keep a visible highlight for `_lit` |
| B3 | Medium | Loading-card repair is **heuristic**. It uses colour thresholds, seven per-card special cases and 163 hand-measured layout tables, and faint traces remain on shaded rows (port notes). A new localisation or card needs new measurements. | `ASwitchLoadingPrompts.cpp`, `…Layouts.inc` | Keep it: it avoids shipping modified art. Add a capture-based regression check per card and locale (screenshot diff around each rectangle). Generate layout tables with a tool, not by hand. |
| B4 | Medium | **Name-prefix overrides** can hit textures that are not prompts. `enter_icon` was overridden and turned the world-space door arrow into an A (since reverted). | `AMaterialLibrary.cpp` fallback | Use an explicit allow-list of texture names, each confirmed on screen. Log override hits. |
| B5 | Low | No pairing applet and no disconnect handling. A controller lost mid-play reads neutral, and the game does not pause. | `TPad_Switch.cpp` | For single player, at least pause on loss of the only controller (`PlayerSlotTable` `kEvDisconnected`) |
| B6 | Low | A lone sideways Joy-Con is accepted by the style set but not rotated (unverified on hardware) | `TPad_Switch.cpp` | Use `OrientSideways`, or exclude the single Joy-Con styles from `padConfigureInput` |
| B7 | Low | New UI text (Invert camera Y, six languages) is hard-coded in C++ outside the locale system | `AControlOptionsState.cpp` | A port string table, looked up by the game's language |

**What Barnyard-NX does better:**

* **inline private-use glyphs in the font renderer**, with ink-box sizing and cap-height scaling (adopted in [../docs/button-prompts.md](../docs/button-prompts.md) §6);
* text prompts resolved through the **live input map**;
* **runtime repair of baked prompts**, so no modified game art is redistributed;
* glyph styling matched to the painted cards;
* language-free "A / +" instead of a translated "Press …";
* a binding audit against the dumped runtime bindings;
* load-before-release for swapped textures, which fixed black tiles on Ryujinx.

## MVP Baseball 2005 NX

Source v0.3.0 (`b62fa121`), reviewed 2026-12-26 (see [MVP-Baseball-2005-NX.md](MVP-Baseball-2005-NX.md)). Built from the
guide's v0.2.0-draft documents only, with no nxci code, so none of this is evidence about nxci itself. Up to four
players.

| # | Severity | Finding | Where | Recommendation |
|---|---|---|---|---|
| M1 | Medium | **Menus confirm with B.** One by-position table serves menus and play; the footers are redrawn truthfully ("B Advance"). The port's own overlay selects with A, so the two disagree. | `switch/input.cpp`, `switch/menu.cpp` | Detect the menu state and use the two tables ([../docs/input-mapping.md](../docs/input-mapping.md) §4). Until then, the shipped single table is the documented fallback; make the overlay follow it or show its own buttons |
| M2 | Low | **Triggers on L/R, White/Black on ZL/ZR**, the reverse of the guide's default, because the game labels its triggers "L" and "R" | `switch/input.cpp` | Acceptable as the documented exception (input-mapping §2). Record it in the manifest and check that held actions sit on ZL/ZR |
| M3 | Medium | **No pairing applet.** Players 2–4 must pair in System Settings before starting the game | no `hidLa*` call | Open the applet from Select Team (game state), plus a menu item ([../docs/controller-pairing.md](../docs/controller-pairing.md)) |
| M4 | Low | Player 1 is `padInitializeDefault`: the handheld Joy-Cons and No.1 drive player 1 together | `input::Init` | One `PadState` per source ([../docs/multiplayer.md](../docs/multiplayer.md)) |
| M5 | Low | No hold type set, while `HidNpadStyleSet_NpadStandard` accepts single Joy-Cons: a lone sideways Joy-Con is not rotated (unverified on hardware) | `input::Init` | `hidSetNpadJoyHoldType(Horizontal)` and `OrientSideways`, or exclude the single Joy-Con styles |
| M6 | Low | No disconnect handling beyond neutral input, and a button held while a controller connects counts as a press | `input::Read` | `PlayerSlotTable` events; pause on loss of the only controller |
| M7 | Medium | **− + R3 opens the settings overlay over a running game** (input is withheld from the game, but play continues) | `menu::Filter` | Pause the game while the overlay is open, or open it from the pause menu ([../docs/controller-pairing.md](../docs/controller-pairing.md) §4) |

**What MVP Baseball 2005 NX does better:**

* **runtime overlays for glyphs inside atlases** (`<hash>.over.png`), so no game art ships (adopted in [../docs/texture-replacement.md](../docs/texture-replacement.md) §5);
* a content hash stable across runs and between the PC and Switch builds, and no hashing at all when nothing is replaced;
* automatic detection of button discs, with a manual list for misses;
* a scripted pad with a second player, for testing two-controller screens.

## PES18-NX

v0.98.0 (local tree `769ef1e6`), reviewed 2026-12-26 from the port's integration report and its source (see
[PES18-NX.md](PES18-NX.md)). Compiles nxci's `pairing.h` and `input_map.h` (byte-identical to `30fdeeb`) into its own
nine-source driver; no `ControllerManager`. Eight local players. Hardware runs used one virtual Pro Controller.

| # | Severity | Finding | Where | Recommendation |
|---|---|---|---|---|
| PES1 | Medium | **A button combination still opens the port's settings menu** (`input_menu_combo`, A+B+X+Y+L+R; that menu holds the Controllers row). The L+R+ZR applet shortcut is off. Whether the game pauses while the menu is open was not checked | `app/src/game_menu.cpp`, `switch_input_driver.cpp` | Pause the game while the menu is open, or open it from the pause menu (recommendation 12) |
| PES2 | Low | The prompt style changes from the next start, because the game keeps its font in GPU memory | `app/src/pes18_prompts.cpp` | Documented; the settings row says so ([../docs/button-prompts.md](../docs/button-prompts.md)) |
| PES3 | Low | Role control (three a side) and player profiles (four) still count to the original limits with eight players | game code | Left as the original; listed in [../docs/multiplayer.md](../docs/multiplayer.md) §6 |
| PES4 | Low | No real controller used with this version; all H results come from a virtual Pro Controller | report | Run [PES18-NX.md](PES18-NX.md)'s open list with real controllers |

**What PES18-NX does better:**

* no context switch at all, because the game's menus and play read different logical buttons ([../docs/input-mapping.md](../docs/input-mapping.md) §4);
* prompts redrawn inside the game's own picture font as it is read, in every language, with no game art shipped ([../docs/button-prompts.md](../docs/button-prompts.md) §6);
* the game's own command-to-picture table turned with the match, so its cards name the right buttons;
* the pause menu's copy of Select Sides told apart from the front end's, so pairing never opens mid-match.

## nxci itself (line-by-line audit, 2026-12-22)

Evidence level S (source) and A (PC build/tests) only. Fixed in 0.2.1-draft:

| # | Severity | Finding | Where | Resolution |
|---|---|---|---|---|
| N1 | Medium | After the applet, the `NeutralGate` was armed with **raw** `padGetButtons()` bits but filtered **oriented** bits. A sideways single Joy-Con that confirmed the applet with its raw Down (its A) and kept holding it leaked an A press once the 120 ms minimum ran out. | `ShowPairingApplet` | Arm with the oriented bits (shared `ReadOriented()`); host test documents the contract |
| N2 | Low | On the `kEvConnected` frame, `pressed` held every button already down on the new controller, so a wake-up press could confirm a menu item; the docs left it to each game | `Update` | `pressed` is 0 on that frame (`held` unchanged) |
| N3 | Low | The update made before the applet opened overwrote the frame's events, and the one after it overwrote those again | `ShowPairingApplet` | `Events(p)` right after the call is the union of both |
| N4 | Low | `OrigButton` had no original-Xbox White/Black | `buttons.h`, `check_controls.py` | Aliases `kXboxWhite`/`kXboxBlack` of the shoulder roles (no new enum values), labels, manifest names |

Checked and found correct: `LibnxError_LibAppletBadExit` → `kCancelled` (only `R_SUCCEEDED` is confirmed; any other
code is `kFailed`); the `applet_busy_` guard (set before, cleared on the single exit path, re-entry returns
`kSkipped`); the `.tmp` fallback (remove-then-rename, `Load()` falls back only when the main file is missing); the
gate's timing and release rules; the sideways rotation tables (match SDL and both ports); no button combination opens
the applet, a debug UI or quits (the test NRO's single `+` quit is a test-harness control, not a combination, and the
NRO must not ship). Kept as is: Vertical hold type when single Joy-Cons are disabled. Added later (`35efaf6`,
2026-12-25): optional stick-range normalisation and tap / flick latching, both off by default (`ManagerConfig::stick`,
see `docs/performance.md`).

## Cross-project recommendations for future ports

1. **No button shortcuts** for any system UI during play, in release builds.
2. **Two tables**: menus (A/B Nintendo) and gameplay (positional), switched safely, with **prompts resolved from the same tables**.
3. **One build, runtime settings** for prompt style and any layout option, persisted with atomic writes.
4. **Pairing from game state**, at the natural setup screen, plus an explicit menu item, with the `kWhenChanged` policy and a defined cancel behaviour.
5. **System player numbering**; grace with neutral input; seats locked during matches.
6. **CI manifest**: generate the bindings from code, list every screen, and fail the build on mismatches or foreign button names.
7. **Redistributable art only** in public releases (original drawings, Kenney CC0), with provenance recorded per file.
8. **Hardware evidence logged per item**, with the model, firmware and controllers used.
9. **Override textures by an explicit, screen-confirmed list**, never by name similarity alone (Barnyard-NX B4), and fit every size or state variant separately (B2).
10. **Prefer text-rendered prompts** where the port owns the font code (Barnyard-NX). Use texture swaps where it does not (Street12-NX).
11. **Draw glyphs over atlases at load time** rather than shipping edited atlases (MVP Baseball 2005 NX), keyed by a content hash that is the same on the PC and the Switch.
12. **Port overlays pause the game**, whatever opens them (MVP Baseball 2005 NX M7, PES18-NX PES1).
13. **Look for separate logical menu and play buttons first**: when the game has them, turn only the play buttons and skip the context switch (PES18-NX).
