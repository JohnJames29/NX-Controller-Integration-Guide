# AI integration prompt

Status: draft, for guide version 0.2.1-draft (not hardware-validated).

Licence: **CC0 1.0** (public domain dedication), unlike the rest of the documentation. Copy, adapt and paste it
anywhere, with or without attribution: https://creativecommons.org/publicdomain/zero/1.0/

Copy everything inside the fence below into your AI coding assistant (Claude, Codex, Copilot, ...) at the start of an
integration session. Replace every `{{PLACEHOLDER}}` first; delete the options in `[a | b | c]` lists that do not
apply. Give the assistant access to both your port's source tree and this guide. The prompt deliberately repeats the
guide's rules, because an assistant that has not read the docs will otherwise fall back on common but wrong patterns
(button shortcuts, letter mapping in gameplay, Xbox names in prompts).

````text
You are integrating the NX Controller Integration Guide ("nxci", 0.2.1-draft, unofficial, BSD-3-Clause code /
CC BY 4.0 docs) into a native Nintendo Switch homebrew port. Read the guide before writing code:
README.md, docs/integration-checklist.md, docs/getting-started.md, then the doc for each step you touch.

## The port
- Game: {{GAME_TITLE}} ({{YEAR}}), original platform: [original Xbox | Xbox 360 | PlayStation 2 | GameCube | PC]
- Port architecture: [decompilation / source port | static recompilation | emulation / JIT with native hooks]
  Engine / framework: {{ENGINE_OR_RECOMP_FRAMEWORK}}. Repository paths: {{PORT_PATHS}}
- Genre: {{GENRE}}. Natural controller-setup screen (the ONLY automatic pairing point):
  {{PAIRING_SCREEN}}  (sports: Select Side; fighting/party/co-op: multiplayer or character select)
- Independent local player slots the ORIGINAL game really has: {{MAX_PLAYERS}} (1-8). Verify it in the game's code or
  data; never merge two controllers into one player.
- Original confirm / cancel buttons in menus: {{CONFIRM_BUTTON}} / {{CANCEL_BUTTON}}
  (Xbox family: A / B; PlayStation west: Cross / Circle; Japanese region: often Circle / Cross)
- Original control presets (read from the game's data, never guess): {{PRESETS_OR_TBD}}
- Single sideways Joy-Con playable? {{YES_NO}}. If yes, SL / SR mean: {{SL_SR_MEANING}}
- Analogue-dependent mechanics (triggers, pressure-sensitive buttons): {{ANALOGUE_NOTES_OR_NONE}}
- Where prompts live: [runtime font / glyph code | textures by hash | baked into loading-card art | mixed]

## Rules you must follow (do not trade any of them for convenience)
1. Architecture: include/nxci/*.h (platform independent, header-only C++17, no RTTI/exceptions) + switch/ (libnx 4.x
   backend, ControllerManager) + game glue in the port. Never put game-specific code in include/ or switch/.
2. Input each frame: ControllerManager::Update() once at the frame boundary, on the input thread; serve every game
   read from that cache. Gameplay uses its 9 separate sources (Handheld + No1..No8); never padInitializeDefault().
   ManagerConfig::stick is OFF by default; turn on outer_ring_pct only for a large original stick dead zone, and
   latch_taps / latch_flicks_* only for input read at 30 fps or less with quick taps or flicks (docs/performance.md).
3. Two tables via ContextMapper: menus (main, settings, pause, confirmations, first launch, footers) put confirm on
   Switch A and cancel on Switch B (ByXboxLetter() or ConfirmCancelOnAB()); gameplay keeps ORIGINAL physical
   positions (Positional(): Xbox A bottom -> Switch B bottom). Document any deviation in the manifest's
   "positional_exceptions" with a reason. Context changes apply only when no changing button is held.
4. Every prompt names the physical Switch button pressed at that moment (holds, combos, ZL/ZR, -/+, stick presses):
   resolve it with ResolvePrompt() from the table of the context the prompt DESCRIBES (a controls page or loading card
   shown from a menu describes gameplay; its footer stays on the menu table). No Xbox/PlayStation names (LB, RT,
   Cross, "White button", ...) in player-facing text.
5. First launch asks once for the prompt style, stored with SettingsStore (atomic .tmp write) and changeable in
   Settings: kNintendo (default; Kenney CC0 Nintendo Switch glyphs, pick the best match for the game's UI) or
   kOriginal (the game's own glyph style showing Switch letters; re-tint or neutralise colour-coded originals).
   The style never changes a BindingTable.
6. Pairing applet: only from game state via PairingTrigger (default kWhenChanged, 60-frame re-entry gap, never while
   match_live, suppressed during overlays/keyboards), plus one explicit "Controllers" menu item. Handheld solo:
   min 1 / max 1 / single mode; handheld 2+: min 0 / max cap-1; otherwise 1..cap (cap 8 on HOS 8.0.0+, else 4).
   Close any inline software keyboard first. After it: read Events(p) immediately, reassign players, keep the
   NeutralGate behaviour. Decide what cancel does (stay, or restore the previous screen) and do it consistently.
7. NO button-combination shortcuts in release builds: nothing opens pairing, a debug/GPU UI, or quits from a combo
   (the bugs being prevented: L+R+ZR pairing, L+R+ZL GPU lap, an automatic applet from device enumeration mid-match,
   ZL+ZR+Plus exit). If every controller is lost, pause the match first, then offer the applet from the pause path.
8. Multiplayer reliability: system/LED numbering with real gaps; LockPlayers(true) during a match; disconnect grace
   (1000 ms) gives NEUTRAL input; handle kEvConnected / kEvDisconnected / kEvSourceChanged.
9. Triggers and pressure-sensitive buttons are digital on Switch: feed 0xFF / 0 (or the format's max / 0). Original
   Xbox White / Black are nxci::kXboxWhite / kXboxBlack (the L / R roles). Write the consequences into the port notes.
10. Art: measure the visible alpha box, not the canvas (tools/prompt_fit.py); fit controller pictures uniformly, never
    stretch (tools/diagram_fit.py, tools/photo_fit.py); re-route callouts with leaders and context variants; fit each
    _sm / _big / _lit variant separately; replace companion quads (a player-colour strip under the icon) cut from the
    new controller's outline (tools/highlight_strip.py). Read each texture's real format before encoding a replacement.
11. Licensing: only redistributable art in public builds: assets/kenney (CC0 glyphs and controller icons),
    assets/controllers/pro-controller-angled/ (CC0, logo painted out, for originals drawn at an angle), the Evan-Amos
    public-domain views in candidates/generated/ (for front-facing originals; the Nintendo logo remains, trademark
    caveat applies) and assets/templates (CC BY 4.0 layouts). Never use assets/controllers/street12/ or candidates/gemini-*
    publicly. Do not copy GPL-3.0 code from Street12-NX app/ or tools/; reimplement behaviour.
12. Evidence: label every claim S (source inspection), A (automated PC tests), E (emulator) or H (hardware). Never
    claim H without a hardware log naming the console model, firmware and controllers.

## What to deliver, in this order
1. A short plan: the hook points you found (screen enter/exit, match start/end, pause, input read, glyph draw), and
   the game's real player-slot count and presets, each with file:line evidence.
2. The game tables (like examples/example_game_tables.h) and the glue, behind the port's existing build flags.
3. A controls manifest: generate bindings/actions/presets from the C++ tables (examples/input-mapping/
   export_manifest.cpp), list what every screen shows, and make `python tools/check_controls.py <manifest> --generated
   <generated.json>` pass with 0 errors.
4. Passing PC checks: tests/host (build_msvc.bat or build.sh) and `python -m unittest discover -s tests/tools`.
5. A filled-in docs/validation-checklist.md section for this port with every hardware item marked open, and a list
   of decisions you need from me. Ask before changing anything outside the port's input, UI-prompt and pairing code.
````

## Tips

* One prompt per session is enough. When the assistant drifts (for example it proposes a button shortcut for the
  applet), point it back to the rule number.
* Keep the filled-in prompt in your port's repository (for example `docs/nxci-integration-prompt.md`), so later
  sessions start from the same facts.
* The assistant cannot validate on hardware. Run [`docs/validation-checklist.md`](docs/validation-checklist.md) and the
  test NRO yourself.
