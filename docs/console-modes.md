# Console modes and controller configurations

Status: draft.

## 1. Three modes, two operation modes

`appletGetOperationMode()` returns only `AppletOperationMode_Handheld` or `AppletOperationMode_Console` (docked).
**Handheld and tabletop share `Handheld`.** The difference between them is whether Joy-Cons are attached to the rails:

| Mode | Operation mode | Handheld npad (`HidNpadIdType_Handheld`) |
|---|---|---|
| Handheld | Handheld | connected, style has `HidNpadStyleTag_NpadHandheld` |
| Tabletop | Handheld | not connected |
| Docked | Console | ignored: the rails cannot be read while docked |

```cpp
nxci::ConsoleMode m = nxci::DetectConsoleMode(docked, handheld_attached);
```

Do **not** infer "attached" from docked/undocked alone. WOTW-NX's notes say: "Docking alone never determines
attachment."

`ControllerManager` re-detects the mode every frame. Doing so is cheap, because `appletGetOperationMode()` returns a value that
`appletMainLoop()` keeps up to date. `ModeChangedThisFrame()` reports changes.

## 2. Supported configurations

| Configuration | Source | Style | nxci handling |
|---|---|---|---|
| Joy-Cons attached | Handheld | NpadHandheld | Player 1 in handheld mode |
| Joy-Con pair, detached | No1..No8 | NpadJoyDual | A normal two-handed controller |
| Pro Controller | No1..No8 | NpadFullKey | A normal two-handed controller |
| Single Joy-Con, sideways | No1..No8 | NpadJoyLeft / NpadJoyRight | Turned into a small two-handed controller (see below), only if `single_joycon_sideways` is set |
| Other licensed pads | No1..No8 | usually FullKey (also `NpadSystemExt`) | Treated as FullKey when they report it. A pad that reports only `SystemExt`/`System` is outside NpadStandard and is not accepted by `padConfigureInput`. |
| GameCube adapter | No1..No8 | NpadGc | **Not accepted.** `ControllerManager` configures only NpadStandard / NpadFullCtrl, and `PlayerInput` carries no analogue trigger values. Supporting it means changing the backend's style set and reading the trigger values (`hidGetNpadStatesGc`), then hardware-validating it: out of scope for 0.2. Triggers stay digital (see [input-mapping.md](input-mapping.md) §2). |

**Sideways single Joy-Con** (`OrientSideways`):

* The four buttons under the right thumb become A (right), B (bottom), X (top) and Y (left), by place.
* The stick becomes the left stick, rotated a quarter turn.
* SL and SR become `sideways_sl_as` / `sideways_sr_as`. The default is ZL/ZR, as in Street12-NX. WOTW-NX maps them per game.
* − or + becomes + (pause).

There is no second stick and no D-pad. **A game that needs either cannot claim single Joy-Con support**. Set
`single_joycon_sideways = false`, which also removes the single styles from `padConfigureInput`.

## 3. Docking and undocking at runtime

| Transition | What happens | nxci behaviour |
|---|---|---|
| Handheld → docked | The rails stop reporting. The Joy-Cons usually reappear as a wireless pair, often on No1. | Player 1's source changes from Handheld to No1: `kEvSourceChanged`, with no disconnect during the grace window. |
| Docked → handheld (Joy-Cons back on the rails) | No1 (the pair) disappears and Handheld appears | Player 1 moves back to Handheld |
| Docked → tabletop (console lifted, nothing attached) | Wireless pads keep working | No change |
| Mode change mid-match | | `LockPlayers(true)` keeps every seat. The returning or replacement source refills its own seat. |

Street12-NX found two related problems on hardware, and both are handled here:

* When the Handheld and No1 shared one slot, a second controller drove player 1.
* A short Bluetooth or style hiccup reached the game as a disconnect. The fix is a 1000 ms grace period.

nxci differs from Street12-NX in one way: during the grace period the player's input is **neutral**, not the last
state. With Street12-NX's behaviour, a held sprint button stayed held for up to a second after a controller dropped.

## 4. Things to verify on hardware

See [validation-checklist.md](validation-checklist.md) §2. In summary:

* every docking transition with each configuration
* the applet in each mode
* LED numbering after Change Order
* a 10-second Bluetooth drop (switch the controller off)
