# Input mapping: original positions in play, Nintendo conventions in menus

Status: draft.

## 1. One chain, one source of truth

```text
game action ("Pass") ─preset─► original button (FaceBottom) ─BindingTable[context]─► physical Switch button (B)
```

* `OrigButton` names the original controller's buttons by **position and role**: `kFaceBottom` is Xbox A and PlayStation Cross.
* A `BindingTable` per context says which physical Switch buttons press each original button.
* `ActionTable` holds the original game's presets.
* **Input** uses `MapToOriginal`, and **prompts** use `PrimarySwitchButton` / `ResolvePrompt`. Both read the same table, so they cannot disagree. Tests prove the round trip for every button: the prompt's button, pressed, gives exactly that original button.

## 2. Gameplay: preserve physical positions

Xbox 360 and Switch face buttons have the same positions but different letters. In gameplay, keep the **position**:

| Original Xbox | Position | Physical Switch | Prompt shows |
|---|---|---|---|
| A | bottom | B | B |
| B | right | A | A |
| X | left | Y | Y |
| Y | top | X | X |
| LB / RB | shoulders | L / R | L / R |
| LT / RT | triggers | ZL / ZR | ZL / ZR |
| Back / Start | | − / + | − / + |
| LS / RS click | | L / R stick press | L / R stick |
| Original Xbox **White / Black** | beside the face buttons | L / R | L / R |

**Original Xbox (Duke / Controller S).** It has no LB/RB; its White and Black buttons take those roles, as Xbox 360
backward compatibility and common emulator defaults map them. In code they are aliases, `nxci::kXboxWhite`
(= `kShoulderL`) and `nxci::kXboxBlack` (= `kShoulderR`), and `OrigLabel(OrigPlatform::kXbox, …)` prints "White" and
"Black". No enum value was added, so every `BindingTable` keeps 16 entries and Xbox 360 code is unchanged. The Switch
has no button beside its face buttons, so White/Black cannot keep their physical place: L/R is the closest role
match. If the game uses them for something a player presses together with a face button (a chord under the right
thumb), consider whether ZL/ZR or a documented `"positional_exceptions"` entry fits better. The manifest accepts
`"White"` and `"Black"` as original-button names, and `check_controls.py` rejects "White button" / "Black button" in
player-facing text.

![Positional mapping](../assets/previews/positional_mapping.png)

This table illustrates positional preservation. It is **not** a mandatory mapping: verify the original game's real
behaviour. Some originals already put an action where Switch players expect it, and some ports have a documented reason
to deviate. Record each deviation in the manifest's `"positional_exceptions"`; `check_controls.py` warns about
undocumented ones.

### Label mapping: when it is a reasonable exception

Barnyard-NX maps **by label** (Switch A = Xbox A, on the right), deliberately. Its reasoning holds for some games:

| Prefer positional (default) | Label mapping can be acceptable |
|---|---|
| Timed or simultaneous inputs (sports, fighting, action, rhythm) | Slow-paced adventure, few timed inputs |
| Players likely to know the original's muscle memory | Prompts are baked into many images that cannot be redrawn, and their letters must stay true |
| Prompts can be swapped or redrawn | Single player, no shared layout with other ports |

If you choose label mapping:

* record it as a `"positional_exceptions"` entry covering all four face buttons, with the reason;
* still keep menus on A confirm / B back. Barnyard-NX keeps the original **Y = Back**, which contradicts the Switch convention. Bind B as back too, and show B in the footer;
* offer positional play as a setting rather than a separate build (WOTW-NX W2).

Everything else is preserved untouched: both analogue sticks (HID reports up as +Y, as XInput does), stick clicks,
combinations, and multi-player input.
Two opt-in exceptions, off by default (`ManagerConfig::stick`, [performance.md](performance.md)): an outer-ring
normalisation for games whose large stick dead zone never sees full tilt from a Switch stick, and tap / flick latching for
games that read input at 30 fps or less.

**Triggers and pressure-sensitive buttons.** Every Switch button, ZL and ZR included, is digital. nxci exposes button
bits only, so the game glue must feed any analogue field the original reads as fully pressed (0xFF, or the format's
maximum) or released (0), as both reference ports do. This covers:

* Xbox 360 and original Xbox LT/RT;
* the original Xbox's analogue A, B, X, Y, White and Black (8-bit pressure values in its gamepad report);
* PlayStation 2 pressure-sensitive face, shoulder and D-pad buttons;
* GameCube L/R analogue travel.

Consequences to document per game:

* There is no partial throttle, pressure-sensitive shot or "light press" (for example a soft pass by pressing gently).
* "Half-press" actions become full presses; GameCube-style "analogue L/R before the click" collapses into the click.
* A game threshold above 0 still works.

If an original mechanic depends on the analogue range, map it to a stick axis or accept digital behaviour, and write
that down in the port's controls notes. The GameCube controller adapter's `NpadGc` style, the only Switch input with
analogue triggers, is **not** accepted by `ControllerManager` (see [console-modes.md](console-modes.md) §2).

## 3. Menus: A confirms, B goes back

In menus, the game's **confirm** button goes on Switch A and **cancel** on Switch B:

* Xbox-family originals: `BindingTable::ByXboxLetter()`. Xbox A confirmed and was on the bottom; now it is on the Switch's A, on the right. The game's own "A Select / B Back" prompts are then already correct without any art change. This is Street12-NX's menu table.
* PlayStation or Japanese-region originals: `BindingTable::ConfirmCancelOnAB(confirm, cancel)`.

This applies to every interface listed in the original brief: main, settings, controller settings, pause, multiplayer,
character, team, save/load, confirmations and the first-launch screen. The prompt style never changes it.

## 4. Switching safely between contexts

```cpp
mapper.Request(match_live && !pause_menu_open ? Context::kGameplay : Context::kMenu);
OrigMask m = mapper.Map(player, pads.Player(player).held);
```

`ContextMapper` applies a new context for a player **only when none of the buttons whose meaning changes are held**.
This is Street12-NX's rule ("taken when no face button is held"). Holding B to sprint out of a menu therefore never
turns into A halfway through the press. The shoulders and triggers map the same way in both tables, so they never
delay the switch.

How you detect the context is game-specific (see [game-specific-integration.md](game-specific-integration.md)):

| Moment | Context | Notes |
|---|---|---|
| Front end, settings, team/character select | Menu | |
| Kick-off to final whistle | Gameplay | |
| **Pause menu during a match** | Menu | It is a menu. Request the change on open and close. |
| Controls page or loading card that *describes* gameplay | Menu **input**, gameplay **prompts** | Pass the gameplay table to `ResolvePrompt` for the described actions, and the menu table for the footer. This is Street12-NX's "glyph markers" and footer rule. |
| QTE or minigame inside a match | Gameplay, unless the original treats it as a menu | Check the original. |

**Transitions to test:**

* menu to match;
* match to pause and back, with a button held across each transition;
* match end to results;
* controls page to back.

## 5. Per-player overrides (optional remapping)

`ContextMapper::SetTable(player, context, table)` lets a port offer remapping. Do it **only if** the original game had
remapping, or you have a documented reason, and then:

* Validate the table with `IsBijective()`. A physical button that presses two original buttons is rejected by `check_controls.py`.
* Prompts follow automatically, as long as every glyph goes through `ResolvePrompt` with that player's table. Static textures do **not** follow. That is why Street12-NX's port-level overlay remap (`input_p1_*`) can contradict its loading cards (see `references/implementation-review.md`).

## 6. The controls manifest (CI)

`tools/check_controls.py` validates a JSON manifest:

```jsonc
{
  "menu_confirm": "FaceBottom", "menu_cancel": "FaceRight",
  "bindings": { "menu": { "FaceBottom": "A", ... }, "gameplay": { "FaceBottom": "B", ... } },  // generated
  "actions":  { "pass": { "label": "Pass", "context": "gameplay" } },                         // generated
  "presets":  { "Classic": { "pass": "FaceBottom" } },                                         // generated
  "positional_exceptions": { "FaceTop": "reason" },                                            // optional
  "screens": [                                                                                  // written by hand
    { "id": "loading_card_basic_offence", "describes": "gameplay", "preset": "Classic", "static_texture": true,
      "statements": [ { "action": "pass", "shows": "B" } ],
      "text": [ "Press B to pass" ] },
    { "id": "pause_footer", "describes": "menu", "statements": [ { "orig": "FaceBottom", "shows": "A" } ] }
  ]
}
```

It checks:

* every original button is bound, and no physical button is used twice;
* menu confirm and cancel are A and B;
* gameplay is positional, unless an exception is documented;
* every statement shows the button that really performs the action, under each preset;
* no Xbox or PlayStation names (LB, RT, Cross, "Back button", ...) appear in player-facing text.

Generate the first four parts with `examples/input-mapping/export_manifest.cpp` and pass the result with
`--generated`. The screens are then checked against the real input tables, not against a hand copy.
