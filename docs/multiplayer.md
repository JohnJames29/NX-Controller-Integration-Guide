# Multiplayer controller management

Status: draft. The 8-player logic is tested only on PC. **No 8-player hardware test has been done.**

## 1. Sources and identifiers

There are 9 physical sources:

* index 0 is `HidNpadIdType_Handheld`
* indices 1–8 are `HidNpadIdType_No1..No8`

Each source has its own `PadState`, created with `padInitializeWithMask(&pad, 1ull << id)`. **Never merge sources into one
`PadState` for gameplay.** `padInitializeDefault()` merges No1 and Handheld, which is fine for a title screen but wrong
for players (Street12-NX's 2026-10-07 bug). Physical identity is the `HidNpadIdType`. It is stable for as long as the
controller stays assigned and changes only through the applet (Change Order) or after a re-pair.

## 2. Player numbering

`PlayerSlotTable` numbers players the way the system does, so the LEDs on the controller tell the truth:

| Mode | Player 1 | Player k (k ≥ 2) |
|---|---|---|
| Docked / tabletop | No1 | No k |
| Handheld | Handheld | No (k − 1) |

The **gaps are real.** If No2 is off, player 2 is empty and No3 is still player 3. After the applet runs with
`enable_left_justify`, the system fills the gaps itself. Street12-NX's ilomilo-derived option
`input_switch_player_numbers` moved to this rule from connection order. Under connection order, a controller that woke
late became a different player from the one its LEDs showed, and the profile followed the wrong controller.

The table guarantees:

* no source drives two players
* no player reads two sources
* nothing beyond `max_players` (`NaturalPlayer` returns −1)

## 3. Connection, disconnection and reconnection

Per frame, `Events(p)` returns:

| Event | Meaning | The game should |
|---|---|---|
| `kEvConnected` | The player gained a controller (new, or back after a reported loss). `pressed` is 0 that frame. | Activate the player, or clear "reconnect controller" |
| `kEvDisconnected` | Gone for longer than `disconnect_grace_ms` (default 1000) | Outside a match: free the seat. Inside a match: pause and show "reconnect". |
| `kEvSourceChanged` | The same player now reads another source (docking, Change Order) | Usually nothing. Refresh "P1/P2" icons if the game shows controller types. |

A controller that drops out for less than the grace period produces **no event**, and its input is neutral meanwhile.

## 4. Adding and removing players; preserving teams

* **Outside a match** (`LockPlayers(false)`), players appear and disappear with their controllers. Team or side selection is game data keyed by player index. Because the index follows the system number, a reconnecting controller returns to the same index and keeps its team.
* **Inside a match** (`LockPlayers(true)`):
  * no new player is created mid-match;
  * a lost seat is kept and reported once with `kEvDisconnected`;
  * the controller that returns, or the one the system gives the same number, refills it.
* **After the applet**, numbers may have moved. Re-read `Player(p).source` for every player and update the selection UI. Do not keep "controller X is on team Y" across the applet unless the source is unchanged.

## 5. Menu navigation with several controllers

Outside a match, any present player may usually navigate shared menus. The test NRO ORs `pressed` across players.
Where the original game gives one player ownership of the menu (pause menus often do), respect it: route that player's
input only. A controller that connects while a menu is open is gated by its own `NeutralGate` only after the applet.
For a hot-plugged pad, `ControllerManager` reports its current buttons in `held` but sets `pressed` to 0 on the frame
`Events(p)` carries `kEvConnected`, so a button already down when the pad arrives (often the press that woke it) never
confirms a menu item. It becomes a press only after a release. If your glue derives presses itself from `held`, apply
the same rule.

## 6. How many players may you claim?

Claim N players only when all of the following hold:

1. The game has N **independent** input slots. Read the original's code or data; WOTW-NX's `controller_slots.h` warns: "Never merge two controllers' packets into one fighter".
2. Each slot has been driven by a different physical controller **on hardware**, with distinct inputs reaching distinct characters.
3. The applet was shown with `max = N` and the result matched.

Do not hardcode 4. nxci supports up to 8 (`kMaxPlayers`), and the applet's limit is applied automatically: 8 on HOS
8.0.0+, otherwise 4. The validation procedures for 2, 4 and 8 players are in
[validation-checklist.md](validation-checklist.md) §5.

**Features that count players on their own.** Widening a game beyond its original count (PES18-NX: four to eight,
[../references/PES18-NX.md](../references/PES18-NX.md)) can leave side features counting to the old limit even when the match works. PES 2018 had three: the
reconnect pause (players 1–4 only; PES18-NX extended it), role control (three a side, left as it is) and player
profiles (four, left as they are). List every feature that keeps a per-player count or array (pause on loss, profiles,
roles, statistics, save slots, colours) and decide for each.
