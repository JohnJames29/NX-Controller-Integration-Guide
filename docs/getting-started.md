# Getting started

Status: draft. Read this first. It shows the architecture, the integration steps, and the places where you must adapt
the code to your game. If an AI coding assistant does the integration with you, start its session with
[`../AI-PROMPT.md`](../AI-PROMPT.md), filled in for your game.

## 1. Architecture

```text
                    ┌──────────────── platform independent (include/nxci, header-only, host-testable) ─────────────┐
 libnx HID ──► ControllerManager ──► PlayerSlotTable ──► ContextMapper ──► original-controller bits ──► the game's input
 (switch/)     (poll, mode, applet)  (who is player N)   (menu / gameplay  (OrigMask)                   (XInput packet,
                                                          BindingTables)                                  PAD struct, ...)
                                                              │
 game state ──► PairingTrigger ──► ShowPairingApplet          └──► ResolvePrompt / ActionTable ──► glyphs, controls page,
 (screen, match live, overlay)                                                                    loading cards, manifest
```

There are three layers, and they must stay separate:

| Layer | Where | Depends on |
|---|---|---|
| Platform independent | `include/nxci/*.h` | the C++17 standard library only |
| Switch specific | `switch/` | libnx 4.x |
| Game integration | your port | your engine / recompiler and the two layers above |

## 2. Integration steps

1. **Build.** Add `include/` and `switch/` to your include path and compile `switch/controller_manager.cpp`. The code needs C++17; the README's designated-initialiser snippets need C++20. The library needs no RTTI and no exceptions.
2. **Write the tables once.** See `examples/example_game_tables.h`:
   * The menu table: `BindingTable::ByXboxLetter()` for Xbox-family originals, or `ConfirmCancelOnAB(confirm, cancel)` for the others.
   * The gameplay table: `BindingTable::Positional()`, plus any exception you can justify.
   * The original game's presets as an `ActionTable`. Read them from the game's data; never guess.
3. **Initialise** once at boot: `ControllerManager::Init({.max_players = N})`. N is the number of independent local slots the game really has (see [multiplayer.md](multiplayer.md)).
4. **Each frame**, at the frame boundary, on the thread that feeds the game:
   * `Update()`
   * `LockPlayers(match_live)`
   * react to `Events(p)`
   * `mapper.Request(context)`
   * `mapper.Map(p, Player(p).held)`, then hand the result to the game
5. **Pairing.** Feed `PairingTrigger::Update()` from game state. When it returns true, call `ShowPairingApplet()` and then `OnAppletClosed()`. See [controller-pairing.md](controller-pairing.md).
6. **Prompts.** Make every glyph the game draws go through `ResolvePrompt(table_described, orig_button, style)`. For static art, see [instructional-loading-screens.md](instructional-loading-screens.md).
7. **First launch.** Use `SettingsStore` with `PromptChoiceScreen` (`examples/prompt-selection`).
8. **CI.** Export the tables (`examples/input-mapping/export_manifest.cpp`), list what each screen shows, and run `tools/check_controls.py --generated`.
9. **Hardware.** Run `examples/controller-manager` (nxci-test.nro) and then your port through [validation-checklist.md](validation-checklist.md).

## 3. Where you must adapt

| What | Why it is game-specific |
|---|---|
| `max_players` | Only claim slots the game can drive independently. Verify each one. |
| The pairing screen signal | A decomp hook, a recomp function hook, or a texture marker (see [game-specific-integration.md](game-specific-integration.md)) |
| `match_live` | It must cover the pause menu and replays, which are still a match |
| The menu/gameplay context boundary | Some games have in-match menus that use menu conventions (pause), and menus that describe gameplay (controls pages) |
| The confirm and cancel buttons | Japanese-region and PlayStation originals differ |
| The sideways Joy-Con `SL`/`SR` meaning | It depends on the game's controls |
| Glyph keys to art | Atlas cells, font codes, texture hashes |
| Static textures that show buttons | One variant per preset, or runtime labels |

## 4. Build commands

```sh
# Switch backend + test NRO (devkitPro shell)
examples/controller-manager/build.sh            # -> nxci-test.nro (do not ship; a test harness)
# PC tests (Windows, VS 2022 Build Tools)
tests\host\build_msvc.bat                       # host tests + host examples
# PC tests (Linux, macOS, MSYS2, WSL)
sh tests/host/build.sh                          # the same, with any C++17 compiler (CXX=clang++ to choose)
python -m unittest discover -s tests/tools      # tool tests (Pillow, NumPy)
# Any POSIX host with g++/clang++
c++ -std=c++17 -Wall -Wextra -Iinclude tests/host/test_main.cpp -o nxci_tests && ./nxci_tests
```
