# Game-specific integration

Status: draft.

nxci needs four facts from the game every frame:

* **is a match live** (pause and replays included);
* **is the pairing screen up**;
* **is an overlay open**;
* **how many humans are being set up**.

It also needs a place to **feed input**. How you obtain these depends on the kind of port.

## 1. Decompilations and source ports

Use the game's own state:

* **Screen enter and exit**: call into your nxci glue from the screen's constructor and destructor, or from its state-machine transitions.
* **Input**: replace the platform pad read (the XInput / `scePad` / `PADRead` equivalent) with `mapper.Map(...)`. Keep the game's own dead zones; nxci passes stick values through raw.
* **Prompts**: route the game's glyph lookup function through `ResolvePrompt`. This is the cleanest case: no texture tricks are needed.

Barnyard-NX (an OpenBarnyard / Toshi-based PC decompilation) belongs here. Its source v0.92.0 shows the pattern
([../references/Barnyard-NX.md](../references/Barnyard-NX.md)):

* **Input**: the platform pad file (`TPad_Switch.cpp`) fills the engine's existing pad state from libnx, so no game code changes.
* **Prompts in text**: input tags resolve command → bound button → private-use glyph character, drawn by the font renderer.
* **Prompts in images**: repaired at texture load, then overdrawn.

To adopt nxci in such a port:

1. Replace the single `PadState` with `ControllerManager`.
2. Feed `mapper.Map(...)` into the same engine pad state.
3. Look up glyphs through `ResolvePrompt`, so a prompt-style choice or remap reaches every text prompt.

## 2. Static recompilations (XEX / XBE / ELF → native)

* **Input** usually reaches the game through the recompiler's XInput (or equivalent) layer. Implement nxci inside the platform input driver; in ReXGlue that is the SDK's `SwitchInputDriver`. Report each nxci player as one device, with the player number = the system number.
* **Game state** has three sources, best first:
  1. **Hook the game's screen-transition function.** WOTW-NX hooks its front-end mode transition (`H_ModeTransition`): main menu (4) → Quick Game / Tournament (11) opens pairing. Player setup (11) → match (12 / 16) re-pairs when the active human count needs more slots. On a failed or cancelled applet, the transition is reverted (`EAX = old`), so the player stays on the previous screen.
  2. **Read guest memory.** Find a field that holds the current screen ID or "in match" (WOTW-NX's `featureScreen()` reads the front-end master object).
  3. **Marker textures.** Use a texture only the target screen binds, identified by content hash. Street12-NX does this for Select Sides (`475c92245ee8ea73`, the per-player controller icon) and for "match live" (`street12_play_markers`, HUD-only textures).

     It is robust to code changes, but frame-window based. An overlay that hides the screen counts as leaving it, so pass `suppressed` while your overlays are open. Use frame counts, not wall time, so that an applet or HOME suspension does not count as time away.

  When none of these tells menus from play reliably, use the single-table fallback in [input-mapping.md](input-mapping.md) §4 (MVP Baseball 2005 NX, [../references/MVP-Baseball-2005-NX.md](../references/MVP-Baseball-2005-NX.md)).
* **Prompts the game resolves itself.** Some games look up "which button is this command on?" in the player's layout
  when they draw a card or hint. If play is turned by position and that lookup table is not, the cards name the wrong
  button: PES18-NX's goal-kick card did until the game's command-to-picture table was turned too
  ([../references/PES18-NX.md](../references/PES18-NX.md)). Check: open one in-match card for each face button and press what it says.
* **App → driver calls**: expose C symbols from the Switch driver and provide weak stubs for the PC build. Street12-NX uses `rex_input_show_controller_applet()` and `rex_input_set_layout_override(int)`. The template is in `examples/controller-pairing/pairing_integration.cpp` (`nxci_request_pairing`).

## 3. Binary-patched or emulated games

When neither source nor a recompiler exists (WOTW-NX's original route used x86 emulation with a JIT), patch the input
read at the instruction level. WOTW-NX's `tools/find_face_patches.py` locates the four bit-field extracts of the face
buttons in a compiled NRO, so a "PlayStation layout" build can be produced by swapping bit indices.

Prefer a runtime setting over separate binaries. WOTW-NX ships two packages (Switch-controls and PlayStation-layout),
so the player cannot change layout without reinstalling.

## 4. Reference-port integration points

| Need | WOTW-NX | Street12-NX | Barnyard-NX |
|---|---|---|---|
| Pairing trigger | Front-end transitions 4→11 and 11→12/16 (hook) | Select Sides icon texture first drawn after 60 frames without it, outside a live match | None (single player, no applet) |
| Cancel behaviour | Revert to the previous screen | Stay on Select Sides | n/a |
| Menu vs gameplay | Not context-switched. One layout everywhere, chosen per package: Switch letters or PlayStation positions | Live-match marker textures → `rex_input_set_layout_override(live)` | Not context-switched. Label mapping everywhere; menus go back with Y |
| Prompt sync | Two string overrides ("PRESS A" / "PRESS + BUTTON"), plus 32×32 SVG/PNG/DDS A/B/X/Y/D-pad glyphs | Glyph partner swap, variants, 21 redrawn textures | Live input map → inline Kenney glyphs; `gc_*`/`ps2_*` overrides; runtime card repair and overlay |
| Player slots | `AssignControllerSlots`: Handheld = P1 when attached, then wireless pads packed in order; otherwise No k → P k | Handheld + No1–No4 separate slots, system numbering | `padInitializeDefault`: Handheld and No1 merged into one player |
| Neutral after applet | All inputs neutral before forwarding | 250 ms, plus the face/±/ZL/ZR buttons released | n/a |
