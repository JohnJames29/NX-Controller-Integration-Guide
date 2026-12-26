# Validation checklist

Status: draft. Record every result with its **evidence level**:

| Level | Meaning |
|---|---|
| **S** | source inspection |
| **A** | automated PC test (`tests/host`, `tests/tools`, `check_controls.py`) |
| **E** | emulator (Ryujinx / yuzu-derived; controller-applet behaviour in emulators differs from hardware, so never accept E for applet items) |
| **H** | real Switch hardware, with model, firmware, controllers and date |

Never mark an item H unless it was done on hardware. The current state of nxci itself is in
`references/hardware-validation-items.md`.

## 1. Build and automated checks (A)

- [ ] `tests/host/build_msvc.bat` (or g++/clang): 0 failures
- [ ] `python -m unittest discover -s tests/tools`: OK
- [ ] `check_controls.py <manifest> --generated <export>`: 0 errors, and every warning answered
- [ ] The backend and the port compile with `-Wall -Wextra` against the libnx version you ship

## 2. Console modes (H)

- [ ] Handheld: attached Joy-Cons are P1; the applet opens in single mode for one human
- [ ] Tabletop: detached pair / Pro Controller are P1; the applet shows wireless only
- [ ] Docked: Pro Controller, Joy-Con pair, single Joy-Cons
- [ ] Dock during a menu, during a match, and during a paused match. Undock the same way. P1 continues, with no stuck input and no disconnect message within the grace period.
- [ ] Remove the Joy-Cons from the rails during a match (handheld → tabletop)
- [ ] Switch a controller off for 0.5 s, 2 s and 30 s: invisible / disconnect event / reconnect restores the seat

## 3. Pairing applet (H)

- [ ] It opens once on entering the pairing screen, and not again while the player stays there
- [ ] It does **not** reopen after B/cancel on the same screen
- [ ] Leave and come back: it follows the policy (`kWhenChanged`: only when controllers or player count changed)
- [ ] It never opens during a match, a pause, a replay or a cut-scene
- [ ] **Hold every combination of 3 and of 4 of L, R, ZL, ZR** for 2 s, then release in every order, in menus and in a match: the applet does not open, and the game receives every press. The test NRO counts these frames.
- [ ] The explicit "Controllers" menu item works from each menu that offers it
- [ ] Cancel: the screen and assignments are as the documented cancel behaviour says
- [ ] The confirming A press does not reach the game
- [ ] Change Grip/Order inside the applet: the players follow the new LED numbers
- [ ] Inline keyboard open, then pairing: the keyboard closes first, with no error

## 4. Input mapping (H, with A for the tables)

- [ ] Menus everywhere (main, settings, controller settings, pause, multiplayer, character/team, save/load, confirmations, first launch): A confirms, B goes back
- [ ] Gameplay: every action is on its original **position** (bottom = original A, ...), with every preset
- [ ] Hold a face button across menu → match and match → pause: its meaning does not change mid-press
- [ ] Shoulder and trigger combinations and skill moves behave as on the original
- [ ] Stick directions, dead zones, stick clicks; quick taps and flicks at the game's frame rate
- [ ] Triggers: the digital behaviour is documented for each action that was analogue on the original

## 5. Multiplayer procedures (H)

For each player count N the game claims, using N **different** physical controllers:

**N = 2**
1. Docked, 2 Pro Controllers (or 2 pairs): enter the pairing screen, confirm 2 players, start a match.
2. Move each controller separately: each drives only its own character.
3. Switch P2 off mid-match: P2's seat is kept with a reconnect message. Switch it on: P2 is restored and P1 is unaffected.
4. Return to the menu, swap order in the applet, play again: the sides follow the LEDs.
5. Handheld with one extra pad: P1 is the console, P2 the pad (LED 1, documented).

**N = 4**: repeat 1–4 with 4 controllers, mixing a Pro Controller, a Joy-Con pair and two sideways single Joy-Cons (if supported). Also check teams or sides with 2 versus 2.

**N = 8** (only if the game has 8 independent slots, on HOS 8.0.0+):
1. Pair 8 controllers in one applet session. 8 single Joy-Cons is the practical way; it needs 4 pairs.
2. Check each slot drives a distinct character (record a video).
3. Disconnect and reconnect controllers 5 and 8.
4. Check the frame time with 8 players: no input-related regression.

## 6. Prompts and screens (H, with A for the manifest)

- [ ] First launch: the choice screen appears once, navigates by Switch conventions, and saves. A restart does not show it again.
- [ ] Settings → Button prompts: both styles; the change applies without a restart (or the restart is documented); controls unchanged
- [ ] Every entry of the UI audit ([texture-replacement.md](texture-replacement.md) §1) in **both styles**, every preset
- [ ] Each prompt at its original size, alignment, weight and transparency; no clipping or blur; 720p handheld and 1080p docked screenshots
- [ ] Controller diagrams: every callout ends on its button; no stretched picture
- [ ] Controller settings: the labels follow presets; the footer reads A/B correctly on every tab
- [ ] Instructional loading screens: press every listed button in a match and confirm the action
- [ ] Controller settings, loading screens, tutorials, HUD and real gameplay all agree
- [ ] Two-player (and more) screens: every player's controller icon and prompts, not only player 1's
- [ ] Screens that appear only in some game states (for example a baserunning minimap shown only with runners on base). A scripted route may need several attempts when the game is random
- [ ] Each replaced texture logs one line when it loads, and every expected line appears in a hardware log
- [ ] Text edits that replace controller words: read every changed line in every language (a PES18-NX rule removed the word "Switch" from sentences)
- [ ] Automated runs: a setting turns automatic pairing off, because the applet waits for a person; a PC build may stand in for the applet by confirming at once, so the trigger rules show in the log

## 7. Persistence (A + H)

- [ ] The prompt style, and the pairing policy if it is exposed, survive a restart
- [ ] A power-off during a save keeps a valid file (the `.tmp` fallback)
- [ ] A read-only or full SD card: the game continues with the defaults and logs once
