# Controller pairing (the system controller applet)

Status: draft. The API use is verified against libnx 4.12.0 headers and `hid_la.c`. The behaviour on hardware is
**inherited from the reference ports' console notes and has not been re-tested with nxci**.

## 1. The applet in libnx

| Step | Call | Notes |
|---|---|---|
| Initialise HID | `hidInitialize()` | Reference counted. libnx's default `__appInit` already does it; taking a reference protects ports that replace `__appInit` (Street12-NX's driver found `padUpdate` could abort with 2345-0008 otherwise). |
| Declare the players and styles | `padConfigureInput(max_players, HidNpadStyleSet_NpadStandard)` | `max_players` is 1–8. NpadStandard covers the Pro Controller, Joy-Con pair, handheld and single Joy-Cons. Use `HidNpadStyleSet_NpadFullCtrl` if single Joy-Cons cannot play the game. |
| Set the Joy-Con hold type | `hidSetNpadJoyHoldType(HidNpadJoyHoldType_Horizontal)` | Do this **before** the applet opens: libnx reads the hold type into the applet's private argument when it opens. Horizontal is what lets the applet accept a single sideways Joy-Con. `ControllerManager::Init` sets Horizontal when `single_joycon_sideways` is on (the default) and Vertical when it is off, because then single Joy-Cons are not accepted at all. |
| Build the argument | `hidLaCreateControllerSupportArg(&arg)` | Defaults: min 0, max 4, take-over, left-justify and joy-dual on. |
| Configure it | `arg.hdr.player_count_min/max`, `enable_single_mode`, `enable_take_over_connection = 1`, `enable_left_justify = 1`, `enable_permit_joy_dual = 1` | See the plan below. |
| Optional captions | `hidLaSetExplainText(&arg, "Home", (HidNpadIdType)i)` and `arg.enable_explain_text = 1` | The text is UTF-8, at most 0x80 bytes, and `i` < 8. |
| Show it | `hidLaShowControllerSupportForSystem(&info, &arg, false)` | This is what both reference ports use. `false` avoids qlaunch's general Controllers menu. `hidLaShowControllerSupport()` (the application variant) "seems to only display the UI when needed" (libnx docs). |
| Result | `R_SUCCEEDED(rc)` means confirmed. `rc == MAKERESULT(Module_Libnx, LibnxError_LibAppletBadExit)` means the player closed it (B / cancel). Any other value is a failure. | libnx turns every non-zero applet result into `LibAppletBadExit` (`hid_la.c`; re-checked against libnx master on 2026-12-22). So `kCancelled` also covers any error the applet itself reports; `kFailed` means the applet could not be launched or its reply not read. `info` is copied whenever the applet replied, cancel included, so log it but act on it only when confirmed. |
| Close | Nothing to close: the call blocks until the applet exits | Then re-read every pad and arm the neutral gate (§5). |

`ControllerManager::ShowPairingApplet()` performs all of these steps, logs the plan and the result, and returns a
`PairingOutcome`.

**Player cap.** The applet accepts 8 players on HOS 8.0.0+ and 4 before that. On older systems, libnx clamps
`player_count_*` above 4 to 4 (`hid_la.h`). `PlanPairing(..., hosversionAtLeast(8,0,0))` does the same.

## 2. The plan per console mode

`PlanPairing(mode, game_max_players, humans_wanted, hos8)`:

| Mode | Humans | min | max | single_mode | Why |
|---|---|---|---|---|---|
| Handheld (Joy-Cons attached) | 0–1 | 1 | 1 | on | Only single mode lets the applet accept the Handheld npad. It overrides the count limits. |
| Handheld | 2+ | 0 | cap − 1 | off | Multi-player mode cannot select the Handheld npad. The attached Joy-Cons stay player 1 outside the applet. min 0 lets player 1 keep playing alone. |
| Tabletop / docked | any | 1 | cap | off | Wireless controllers only. |

This is WOTW-NX's `PlanControllerSupport`, which Street12-NX v0.91 mirrored. Both ports' logs show
`mode=handheld … min=1 max=1 single=true -> selected npad 32` (32 = `HidNpadIdType_Handheld`). nxci keeps the same
rules but makes the cap configurable, up to 8.

**Known limitation (not fixable from the game).** In handheld multiplayer, the first wireless pad is No1, so its LEDs
show player 1, but the game makes it player 2 (the console itself is player 1). Tell players this on the multiplayer
screen, or ask them to detach the Joy-Cons and use tabletop mode.

## 3. When the applet opens: game-state triggers

The applet opens **only** on the frame the player arrives at the game's natural controller-setup point.

| Game type | Trigger | Reference |
|---|---|---|
| Sports | Entering **Select Side** (before team selection) | Street12-NX: Select Sides |
| Fighting | Entering multiplayer or character select | WOTW-NX: Quick Game / Tournament (it is a fighting/party game) |
| Party | Entering multiplayer | |
| Co-op | Entering multiplayer or player select | |
| Other | The game's own controller or multiplayer setup screen | |

Always also provide an **explicit menu item** ("Controllers") in the multiplayer or settings menu. That is the only
other way to open the applet.

`nxci::PairingTrigger` implements the rules. Call it once per frame:

```cpp
if (trigger.Update(on_pairing_screen, match_live, overlay_open, pads.ConnectionSignature(), humans)) {
  auto out = pads.ShowPairingApplet({.humans_wanted = humans});
  trigger.OnAppletClosed(out.result, pads.ConnectionSignature());
}
```

* `match_live == true` blocks it completely. This includes the pause menu, replays and cut-scenes inside a match.
* One visit is one chance. The screen has to be absent for `reentry_gap_frames` (60 by default) before a visit counts as new. A fade, a one-frame flicker or your own overlay does not make a new visit.
* `suppressed` (overlay, keyboard, another applet) delays the visit's chance without spending it.
* The policy decides whether a new visit asks again:
  * `kEveryEntry` asks on every visit. This is Street12-NX's behaviour.
  * `kWhenChanged` asks only if the connected-controller signature or the wanted player count changed since the last confirmation. This is the default, because it does not nag a player who keeps returning to Select Side with the same controllers.
  * `kOncePerSession` asks on the first visit only.
* Cancelling spends the visit. Nothing loops back on the same screen.

**List every caller of the setup screen.** A game can reuse its setup screen inside the pause menu: PES 2018 opens
Select Sides again as the pause menu's Side Settings. A trigger tied to the screen alone would open the applet
mid-match. PES18-NX tells the two apart by the argument each caller passes to the screen's constructor, and pairs only
from the front end's copy.

## 4. What must never happen

These rules are tested in `tests/host/test_main.cpp` (`TestPairingTrigger`, `TestShoulderCombosNeverPair`).

* **No button combination opens the applet.** In Street12-NX (all versions up to v0.91.0, `DispatchMenuShortcuts`), **L+R+ZR** opened the applet when ZR was released, and **L+R+ZL** toggled a GPU test. Pressing three or four of L, R, ZL and ZR during play is ordinary in sports and fighting games, so these shortcuts both interrupted matches and stole the game's own combinations. nxci has no input parameter on the trigger at all, and no shortcut replaces it.
* No other gameplay combination is added in its place.
* The applet never opens during an active match. This includes Street12-NX's other automatic path, which opened the applet when every pad had disconnected (see the exception below).
* The applet never opens repeatedly while the player stays on one screen.
* Single-player play is never interrupted. If there is one human and the controllers have not changed, `kWhenChanged` does not ask.
* **A port's own overlay pauses the game.** Open a settings overlay from the game's pause menu or as a menu item. If a button combination opens it, pause the game while it is open, pick a combination the game never uses in play, and never leave gameplay running underneath. MVP Baseball 2005 NX v0.3.0 opens its overlay with − + R3 over a running game ([../references/MVP-Baseball-2005-NX.md](../references/MVP-Baseball-2005-NX.md)).

**The one acceptable automatic case.** If every controller is gone (all batteries flat), the game cannot continue. In
that case, **pause the match first** and then show the applet. Nintendo's own games behave this way. Implement it in
your pause path, not in the input driver. Street12-NX's driver opens it from `EnumerateDevices` without pausing.

## 5. Returning from the applet

1. Re-read every pad. `ShowPairingApplet()` calls `Update()`.
2. **Neutral gate.** The A press that confirmed the applet is often still held. `NeutralGate::Arm()` hides every button held at that moment until it is released, and hides the sticks until they return to centre. It also blocks all input for at least 120 ms. Street12-NX used 250 ms; WOTW-NX waited for all inputs to be released. The gate must be armed with the same bits it later filters: for a sideways single Joy-Con those are the **oriented** bits (its raw Down is its A). `ShowPairingApplet()` does this; a port with its own applet path must too.
3. **Reassign players.** Player numbers may have changed (Change Grip/Order). Read `Events(p)` **right after** `ShowPairingApplet()` returns (it covers the updates made before and after the applet; the next `Update()` replaces it), handle `kEvSourceChanged` and `kEvConnected`, then re-read `Player(p).source`.
4. **On cancel**, keep whatever the applet left connected. `enable_take_over_connection` keeps existing pads. Choose one game behaviour and keep it:
   * stay on the screen (the default, as in Street12-NX), or
   * restore the previous screen (as WOTW-NX does).
5. **Only one library applet at a time.** Close an inline software keyboard before opening the controller applet (WOTW-NX found this).

## 6. Threading

`ShowPairingApplet()` blocks the calling thread until the applet exits. Call it at a frame boundary, from the thread
that owns input. That is the UI thread for recompilers whose UI thread pumps events, which is where Street12-NX calls
it. Never call it while holding a lock the render or audio thread needs. Game audio keeps running unless you pause it.
