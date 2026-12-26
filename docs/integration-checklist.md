# Integration checklist (any port)

Status: 0.6.0 (not hardware-validated). This is a one-page map of what every port must implement. Each section names the
nxci API and points to the detailed guide. Nothing here assumes a particular engine, input system or texture format.
Street12-NX, WOTW-NX and Barnyard-NX appear only as worked examples.

## 1. Native Switch controller pairing

* **Use the system applet:** `ControllerManager::ShowPairingApplet(PairingRequest)`. It wraps `hidLaShowControllerSupportForSystem`. Its plan comes from `PlanPairing(mode, game_max, humans, hos8)`:
  * handheld solo uses single mode;
  * handheld multiplayer uses min 0 / max cap − 1;
  * otherwise the range is 1..cap.

  The cap is 8 on HOS 8.0.0 and later, 4 before.
* **Trigger it from game state only.** `PairingTrigger::Update(on_pairing_screen, gameplay_active, suppressed, controller_signature, humans_wanted)`:
  * open it at the natural setup screen (side, character or multiplayer selection), plus an explicit menu item;
  * the default policy is `PairingPolicy::kWhenChanged`;
  * **never** open it from a button combination, and never during gameplay.
* **Handle the result.** `PairingResult::kConfirmed`, `kCancelled` (the libnx `LibAppletBadExit`) or `kFailed`. Decide what cancel means in your game: stay, or go back a screen. After the applet, `NeutralGate` swallows the button that closed it.
* Details: [controller-pairing.md](controller-pairing.md), [game-specific-integration.md](game-specific-integration.md) (how to get the screen signal in decompilations, recompilations and patched binaries).

## 2. Up to eight independent local players

* Set `ManagerConfig::max_players` to the number of **independent** local slots the game really drives (1–8). Never claim more than the game supports, and do not hard-code 4.
* Players follow the **system numbering** (the controller LEDs), through `PlayerSlotTable`:
  * docked or tabletop: No k → P k;
  * handheld: the Handheld controller → P1, and No k → P k+1.
* Lock seats during a match: `LockPlayers(match_live)`.
* Test with 2, 4 and 8 controllers ([validation-checklist.md](validation-checklist.md)).
* Details: [multiplayer.md](multiplayer.md).

## 3. Handheld, tabletop and docked

* `ControllerManager::Mode()` returns `ConsoleMode::kHandheld`, `kTabletop` or `kDocked`, and `ModeChangedThisFrame()` reports a switch.
* The applet plan, the player numbering and the sideways Joy-Con handling all follow the mode:
  * attached Joy-Cons count as one Handheld controller;
  * detached pairs or a Pro Controller in tabletop and docked;
  * single sideways Joy-Cons through `OrientSideways`, only if `single_joycon_sideways` is enabled **and** the game is playable that way.
* Details: [console-modes.md](console-modes.md).

## 4. Disconnection and reconnection

* A drop-out shorter than `ManagerConfig::disconnect_grace_ms` (default 1000 ms) is hidden. Meanwhile the player's input is **neutral**; it is never the last held state.
* After the grace period, `Events(p)` reports `kEvDisconnected`; a returning controller gives `kEvConnected`, and a different one in the same seat gives `kEvSourceChanged`.
* Recommended reaction:
  * pause the match when a player's controller disconnects;
  * offer the pairing applet from the pause menu, never automatically mid-match;
  * keep the seat reserved while the match is locked.
* Details: [multiplayer.md](multiplayer.md), [troubleshooting.md](troubleshooting.md).

## 5. First-launch prompt style

* On the first launch, `PromptChoiceScreen` asks for **Nintendo Switch prompts** (Kenney, CC0) or **original-style prompts**. `SettingsStore` persists the choice (`Style()`, `SetStyle()`) with crash-safe writes.
* Defaults: `PromptStyle::kUnset` shows the screen; A confirms; the choice can be changed later in Settings. **The style only changes the art. Controls never change with it.**
* Details: [button-prompts.md](button-prompts.md) §2; example: `examples/prompt-selection/first_launch.cpp`.

## 6. Menu and gameplay mappings

* There are **two tables**, switched by `ContextMapper` only while no face button is held:
  * **Menus**: Nintendo convention, A confirms and B goes back. Use `BindingTable::ByXboxLetter()` for Xbox-family originals, or `ConfirmCancelOnAB(confirm, cancel)` for others.
  * **Gameplay**: original **positions** (`BindingTable::Positional()`): Xbox A (bottom) → Switch B (bottom). Document every exception, such as a deliberate letter mapping ([input-mapping.md](input-mapping.md) §2).
* **Prompts come from the same tables** (`ResolvePrompt`, `ActionTable`), so the text can never disagree with the input. Export the tables and check every screen in CI with `tools/check_controls.py --generated`.
* No button combination may open system UI during play in release builds.
* Details: [input-mapping.md](input-mapping.md), [controller-settings.md](controller-settings.md).

## 7. Controller illustrations and texture adaptation

1. **Audit every screen** that shows a controller or a button ([texture-replacement.md](texture-replacement.md) §1).
2. **Pick an illustration you may use:**
   * the logo-free angled Pro Controller `assets/controllers/pro-controller-angled/pro_controller_angled.png` for a tilted original;
   * a public-domain Evan-Amos view (`assets/controllers/candidates/generated/`) for a front-facing original;
   * or approved photorealistic candidates (see `assets/controllers/README.md`).
3. **Fit without stretching.** Use one uniform scale and offset to the original's control positions (`tools/diagram_fit.py`, `tools/photo_fit.py`). Then check **each callout** lands on its control, and add or recompute leader lines individually ([controller-illustrations.md](controller-illustrations.md)).
4. **Encode in the original texture's own format and size.** Read the format from the game's texture; do not assume one:
   * `tools/nxci_dds.py` writes uncompressed DDS;
   * `tools/dxt5.py` writes DXT5/BC3 DDS for loaders that expect it;
   * convert with your engine's encoder for anything else.
5. **Validate the assets:** `tools/validate_controller_assets.py` checks transparency, orientation (not mirrored), texture sizes, DDS headers and decode quality.

Glyph sizing: [button-prompts.md](button-prompts.md) §4. Loading screens: [instructional-loading-screens.md](instructional-loading-screens.md).

## 8. Hardware validation

PC tests are not enough. Before a port can claim support, every item in
[../references/hardware-validation-items.md](../references/hardware-validation-items.md) and
[validation-checklist.md](validation-checklist.md) must be checked on real hardware:

* pairing per mode, cancel and the neutral gate;
* 2, 4 and 8 players and LED numbering;
* dock and undock mid-match;
* disconnection grace and reconnection;
* sideways Joy-Cons;
* shoulder-button combinations never opening the applet;
* the context switch;
* prompts and illustrations at 720p handheld and 1080p docked;
* the settings file surviving a power cut;
* frame time with 8 players.

Start with the test harness `examples/controller-manager` (`nxci-test.nro`), then the port itself. Record the
console model, firmware and controllers used for each result.
