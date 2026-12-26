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

**Narrow exception: an original UI that already labels its triggers L and R.** MVP Baseball 2005 NX
([../references/MVP-Baseball-2005-NX.md](../references/MVP-Baseball-2005-NX.md)) maps the Xbox triggers to Switch L/R and
White/Black to ZL/ZR, because the game's own prompts call the triggers "L" and "R". Weigh both sides before copying it:

* **Redraw.** The default needs every trigger prompt redrawn as ZL/ZR. The exception keeps the original "L"/"R" true,
  but White and Black then need ZL/ZR glyphs instead. MVP redrew its L/R plates in the Switch style anyway, so the
  saving was small.
* **Ergonomics.** ZL and ZR sit under the index fingers, where the original's triggers were. Actions held for a long
  time or pressed together with a face button (sprint, a modifier, a charge) belong there. Put the original's trigger
  actions on L/R only if they are short presses.
* **Players' expectations.** Black on ZR sits where Xbox 360 players expect RT, which is how players and porters end up
  mistaking Black for RT.

If you take the exception, record all four buttons in `"positional_exceptions"` with the reason, and say which button
is which in the port's controls notes.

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

**Best case: no switch at all.** Before looking for the menu state, check whether the game reads different *logical*
buttons in menus and in play (separate menu-confirm and gameplay actions in its input code). PES18-NX found this in
PES 2018: turning only the match's four face buttons by position gives both mappings at once, with no `ContextMapper`,
no neutral gate at pause and nothing to go wrong at kick-off ([../references/PES18-NX.md](../references/PES18-NX.md)).

How you detect the context is game-specific (see [game-specific-integration.md](game-specific-integration.md)):

| Moment | Context | Notes |
|---|---|---|
| Front end, settings, team/character select | Menu | |
| Kick-off to final whistle | Gameplay | |
| **Pause menu during a match** | Menu | It is a menu. Request the change on open and close. |
| Controls page or loading card that *describes* gameplay | Menu **input**, gameplay **prompts** | Pass the gameplay table to `ResolvePrompt` for the described actions, and the menu table for the footer. This is Street12-NX's "glyph markers" and footer rule. |
| QTE or minigame inside a match | Gameplay, unless the original treats it as a menu | Check the original. |

### Finding the menu state in a static recompilation

The two tables need the game to tell you when it is in a menu. In a decompilation you read the state directly; in a
recompilation, use the sources in [game-specific-integration.md](game-specific-integration.md) §2, best first:

1. **Hook the screen-transition function**, or the function that switches the game's own controller mapping between
   front end and play. Many games keep separate input maps for the two, and the switch point is exactly the moment you
   need.
2. **Read a guest-memory field** that holds the current screen or a pause flag. Find it by watching memory while you
   move between screens in the PC build.
3. **Marker textures**: a texture only the in-play HUD binds, by content hash, over a window of frames.

Check every transition in the list below, plus the pause menu, before trusting the detection.

**Fallback when the menu state cannot be detected reliably.** Use one by-position table everywhere, redraw every
prompt, menus included, so it shows the button actually pressed (footers then read "B" for confirm), and offer a
by-letter setting for players who prefer A to confirm. Record the deviation in `"positional_exceptions"` and in the
port's controls notes. MVP Baseball 2005 NX v0.3.0 ships this way. It is second best: menus then confirm with B,
against the Switch convention. Any UI the port adds must follow the same choice, or state its own buttons on screen.
MVP's own overlay selects with A while the game's menus confirm with B.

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

**A player's saved custom layout.** When an update moves a port from by-letter to by-position play, a custom layout
the player made in the older build to put actions back in their places is now turned twice. Do not edit the save.
Tell the player to choose the default preset once, in the release notes and on the README's first screen
(PES18-NX).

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
