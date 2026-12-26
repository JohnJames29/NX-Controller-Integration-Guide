# PES18-NX (Pro Evolution Soccer 2018, Xbox 360)

Case study of the guide's first eight-player port and the first port to compile nxci code into a real game.

* **Port:** PES18-NX v0.98.0 (local tree `769ef1e6`), GPL-3.0. Static recompilation of PES 2018 for the Xbox 360,
  built on the ReXGlue SDK and the reNut deko3d renderer (renut_nx_ultimate_base).
* **Guide used:** `master` at `30fdeeb` (0.2.1-draft plus Unreleased), with the filled-in `AI-PROMPT.md`. The port's
  integration report, dated 2026-12-26, is the source for this page; the claims marked S were re-checked in the port's
  source for this page.
* **Boundary:** the port is GPL-3.0, so nothing of its code or art is copied here; its techniques are restated in the
  guide's own words. Its hardware results come from **one virtual Pro Controller** (sys-autopilot) and are not
  hardware validation of nxci with real controllers.

## What it uses from nxci

| Part | Used | Evidence |
|---|---|---|
| `pairing.h` (`PairingTrigger`) | Yes: decides when the applet opens at Select Sides (`app/src/pes18_controllers.cpp`) | S |
| `input_map.h` | Yes: the action table the manifest check reads (`app/src/pes18_controls_table.h`) | S |
| `buttons.h` | Yes, through `input_map.h` | S |
| `player_slots.h`, `joycon.h`, `stick.h`, `settings_store.h` | In the tree, not compiled in | S |
| `ControllerManager` (`switch/`) | No: the port's SDK driver already had nine separate sources, so only the rules were followed | S |

All seven headers in `app/src/nxci/` are byte-identical to the guide's `include/nxci/` at `30fdeeb` (S, compared file
by file).

## What it does

| Guide topic | PES18-NX | Evidence (port's report) |
|---|---|---|
| Pairing trigger | `PairingTrigger` at Select Sides, `kWhenChanged`, once a visit | PC run, H (virtual pad) |
| Pairing from a menu | "Controllers" row in the port's settings menu | H (virtual pad) |
| Cancel | Stays on Select Sides; asked again at the next visit | H (virtual pad) |
| No button combinations for pairing | `input_lr_zr_controllers` is off: L+R+ZR goes to the game (`sdk/src/input/switch/switch_input_driver.cpp`) | S, H (virtual pad) |
| Every controller lost | The game pauses first, the applet is offered from the pause | built, not run on hardware |
| Lost controller | Neutral at once, seat kept, 1000 ms grace | S |
| Eight players | Nine sources (Handheld + No1–No8); handheld: the console is player 1, No k is player k + 1 | PC run with eight simulated pads, 4 v 4 |
| Lost controller of players 5–8 | The original's reconnect pause counted players 1–4 only; extended to all eight | PC run: player 5 dropped, match paused, sides kept |
| Two mappings | Menus by letter, the match by position | PC run |
| Prompts | The game's button font, Command Configuration's drawing, Select Sides' controllers, the title's START | PC run, E, H (virtual pad) |
| First-start question | Asked once, saved | E, H (virtual pad) |
| Changing the style later | "Button prompts" row, applies from the next start | S |
| Manifest check | The guide's `check_controls.py`: 0 errors, 0 warnings | A |

Docked frame rate at stock clocks, one match each: 59.86 fps after the work, 59.88 before.

### Gameplay mapping (preset Type 1, the game's default)

| Action | Xbox 360 | Switch in a match |
|---|---|---|
| Low pass / pressure | A | B |
| Shoot / teammate pressure | X | Y |
| Lofted pass / sliding tackle | B | A |
| Through ball / keeper out | Y | X |
| Change player / dash | LB / RB | L / R |
| Manual / special controls | LT / RT | ZL / ZR |

Menus: A confirms, B goes back.

## Lessons folded into the guide

| Lesson | Where |
|---|---|
| A game whose menus and play read different logical buttons needs no context switch: turn only the play buttons | [../docs/input-mapping.md](../docs/input-mapping.md) §4 |
| A saved custom layout from an older by-letter build is turned twice by a by-position update: tell the player to choose the default preset once, never edit the save | [../docs/input-mapping.md](../docs/input-mapping.md) §5 |
| Prompts that are private-use characters of the game's own picture font: redraw the font's pictures in memory as the file is read | [../docs/button-prompts.md](../docs/button-prompts.md) §6 |
| A style change that cannot apply until the next start, because the game keeps its glyphs in GPU memory | [../docs/button-prompts.md](../docs/button-prompts.md) first-launch flow, [../docs/controller-settings.md](../docs/controller-settings.md) §1 |
| Prompts the game resolves itself from the player's layout ("which button is this command on?") | [../docs/game-specific-integration.md](../docs/game-specific-integration.md) §2 |
| The setup screen reused inside the pause menu: list every caller | [../docs/controller-pairing.md](../docs/controller-pairing.md) §3 |
| Going from four to eight players, side features still count to four | [../docs/multiplayer.md](../docs/multiplayer.md) §6 |
| A text rule that replaced controller words also removed "Switch" from sentences; an automated run needs automatic pairing turned off; a PC build can stand in for the applet | [../docs/validation-checklist.md](../docs/validation-checklist.md) §6 |

Its review findings are in [implementation-review.md](implementation-review.md#pes18-nx).

## Still open on hardware (from the port's report)

* Each action on its button with a real controller, in attack and defence.
* Eight real controllers with this version; players 5–8 removed and returned; the frame rate. An earlier build
  (v0.91.0) was reported by the maintainer to work with seven single Joy-Cons and one full controller, with no log.
* Every controller lost in a match: pause first, then the applet.
* Dropouts of 0.5 s, 2 s and 30 s; docking and undocking in a match.
* Handheld at 720p with this version; the saved style after a restart.
* No applet during a replay or a cut-scene.
