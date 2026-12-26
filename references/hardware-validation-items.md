# Items that need physical hardware validation

Nothing in nxci itself has been run on a Switch. The behaviour the reference ports confirmed on their consoles is
marked "ref-H". It still needs re-testing with nxci, because nxci's code is new.

| # | Item | Why it cannot be settled on PC | Status |
|---|---|---|---|
| 1 | `nxci-test.nro` boots, and lists Handheld, No1–No8 and the styles correctly | Real HID | open |
| 2 | Handheld / tabletop / docked detection, including handheld → tabletop by detaching Joy-Cons during play | Real operation mode and rails | ref-H (Street12-NX logs: handheld, docked) |
| 3 | The applet plan per mode: single mode in handheld solo, min 0 / max cap − 1 in handheld multiplayer, 1..cap otherwise | Applet UI | ref-H (both ports, handheld single; Street12-NX docked) |
| 4 | Cancel → `LibAppletBadExit` → `kCancelled` | Applet exit code | open (inferred from libnx source) |
| 5 | `hidLaSetExplainText` captions appear in the player boxes | Applet UI | open |
| 6 | 8 players: the applet accepts 8 on HOS ≥ 8.0.0, and 8 sources map to 8 players | Needs 8 controllers | open (PES18-NX v0.98.0: 8 simulated pads on the PC only; an earlier v0.91.0 build was reported to work with seven single Joy-Cons and one full controller, no log) |
| 7 | Pre-8.0.0 firmware caps at 4 | Old firmware | open (low priority) |
| 8 | The NeutralGate swallows the confirming A; there is no stuck stick after the applet. Repeat with a **single sideways Joy-Con** confirming the applet and still held (the gate is now armed with oriented bits) | Timing on hardware | ref-H (Street12-NX gate, WOTW-NX neutral); the sideways case is open |
| 9 | Disconnect grace: 0.5 s off is invisible, 2 s off gives one disconnect event, and reconnect restores the seat with neutral input during grace | Bluetooth | ref-H for grace (Street12-NX/sasrt-nx); neutral-during-grace is new and open |
| 10 | Docking or undocking mid-match keeps P1 with no stuck input | Dock | open |
| 11 | System player numbering after Change Order | Applet + LEDs | ref-H (ilomilo-nx via Street12-NX) |
| 12 | Sideways single Joy-Con orientation of buttons and stick, and SL/SR as configured | Hardware | ref-H (Street12-NX, WOTW-NX tables) |
| 13 | **3 and 4 of L/R/ZL/ZR held in a match never open the applet** (the nxci test NRO counts these frames), and Street12-NX with S1/S2 removed | Hardware regression of the reported bug | open for nxci; Street12-NX v1.0.0 removed S1 and turned S2 off by default (S), with "L+R+ZR does not trigger pairing" on its OLED checklist |
| 14 | The applet never appears during a match, pause or replay with `PairingTrigger` | Game integration | open per port (PES18-NX: no applet from shoulder combinations in the menu or in play, H with a virtual Pro Controller; replays, cut-scenes and the pause menu's Side Settings open) |
| 15 | `kWhenChanged`: no re-ask on returning to the screen with the same controllers, and a re-ask after adding one | Game integration | partial: `PairingTrigger` compiled into PES18-NX v0.98.0 opens the applet at Select Sides and a cancel asks again at the next visit (Switch OLED, firmware 23.0.0, docked, one **virtual** Pro Controller); real controllers and adding one open |
| 16 | The context switch never changes a held button's meaning (menu ↔ match ↔ pause) | Timing | ref-H (Street12-NX rule) |
| 17 | Kenney-fitted prompts at 720p handheld / 1080p docked: size, alignment, weight, no halo | Display | open per port |
| 18 | The diagram template fitted into a real game texture: callouts on the buttons | Per game | open per port |
| 19 | The settings file survives a power-off during a save (`.tmp` fallback on the SD card) | FAT/exFAT behaviour | open |
| 20 | Rumble, if a port adds it with nxci players | Not part of nxci 0.1 | n/a |
| 21 | Performance: no frame-time change from `Update()` with 8 players | Profiling | open |
| 22 | Reference check: Barnyard-NX with one sideways Joy-Con. Its code has no rotation, so are the buttons and stick usable? This informs the guide's advice to rotate or exclude single Joy-Con styles. | Real Joy-Con orientation | open (emulator not representative) |
| 23 | Reference check: Barnyard-NX `gc_*_sm`, `ps2_*_big_lit` and `PC_Arrow_Keys` overrides draw uncropped, and highlighted states stay distinguishable | Needs game data; an emulator is enough | open |
| 24 | The **preferred** texture candidates (`candidates/gemini-pd-textures/*.dxt5.dds`: Basic, Advanced and Manual cards, Customise Controls, Select Sides icon and empty place) in a **private** Street12-NX test build. Check: legibility (the subtle ZL/L/ZR/R labels at 512×256), contrast on the game's backgrounds, every callout landing on its control, the three recomputed leaders (0 stray leaders), and that the DXT5 files load like the originals. Run at 720p handheld and 1080p docked. The first Gemini set and the Evan-Amos views are fallbacks. | Display + per-game callouts + loader | open (PC: every callout lands on its control; DXT5 decodes at 36.7–39.8 dB; needs approval for a test build) |

| 25 | Optional tap / flick latching (`StickOptions::latch_taps`, `latch_flicks_*`, off by default; `docs/performance.md`). With them on, at 30 fps: a quick tap and a right-stick flick between two frames reach the game exactly once; nothing latches at start-up, after a reconnect, or from presses inside the controller applet; a held stick or a circle never reports a stale peak; with them off, input is unchanged | Sub-frame HID samples (`hidGetNpadStates*` ring) | open for nxci (A only); ref-H: Street12-NX v1.0.0 right-stick flicks, maintainer on the OLED |
| 26 | A hot-plugged or woken controller whose button is held on arrival: `pressed` is 0 on the `kEvConnected` frame, so it never confirms a menu item | Bluetooth connect timing | open |
| 27 | A replaced controller icon and its companion quad (player-colour strip) meet with no gap in every player colour, at entry and re-entry, 720p handheld and 1080p docked (`tools/highlight_strip.py`) | Per game | ref-H (Street12-NX v1.0.0 Select Sides, maintainer on the OLED); the guide's Evan-Amos candidate strip: open |
| 28 | Optional stick range (`StickOptions::outer_ring_pct`, off by default): with it on, full tilt on a Pro Controller, a Joy-Con pair and the handheld rails reaches the game's maximum in every direction, the direction is unchanged, and a resting stick still reads neutral; measure each controller's rim to choose the % | Stick hardware | open for nxci (A only); ref-H: Street12-NX v1.0.0 at 88 %, maintainer on the OLED |

How to run the test NRO (when a hardware session is approved):

1. Build it with `examples/controller-manager/build.sh`.
2. Copy `nxci-test.nro` to the SD card manually.
3. Launch it from hbmenu.

It logs to `sdmc:/nxci-test.log`. The screen shows:

* the mode and the controller signature;
* each player's source, style, sticks and buttons;
* how many times the applet was opened by the trigger and by the menu item;
* the number of frames in which 3 or more shoulder buttons were held during "gameplay".
