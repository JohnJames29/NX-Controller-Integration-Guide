# NX Controller Integration Guide

> **Status: 0.6.0 (2026-12-26), a pre-1.0 development release; supersedes 0.2.1-draft (2026-12-23) and the frozen
> 0.2.0-draft (2026-12-14).** The code is complete and passes its PC-side tests, and two ports have been built with
> the guide (MVP Baseball 2005 NX, PES18-NX). It has **not** been validated on Switch hardware with real controllers.
> 1.0 waits for many more ports, hardware testing and the maintainer's approval for public release (see [`references/hardware-validation-items.md`](references/hardware-validation-items.md)). Do not treat it as a
> standard until then.

> **Disclaimer.** This guide is an independent, unofficial community project. It is not affiliated with, sponsored
> by or endorsed by Nintendo. "Nintendo", "Nintendo Switch", the Nintendo Switch logo and "Pro Controller" are
> trademarks of Nintendo. Any depiction of the Pro Controller identifies the genuine product's buttons for
> instructional purposes only.

This guide and its reusable code are for native Nintendo Switch homebrew ports, static recompilations and
decompilations. The goal is for a port to feel like a Switch game while keeping the original game's controls, functions
and art direction:

* The **system controller applet** opens at the right moment: on Select Side, character select or multiplayer setup. It never opens during play and never from a button combination.
* **Handheld, tabletop and docked** play, attached and detached Joy-Cons, Pro Controllers and sideways single Joy-Cons are all supported, with **1–8 local players**.
* **Menus follow Nintendo's convention**: A confirms, B goes back.
* **Gameplay keeps the original button positions.** Xbox A (bottom) becomes Switch B (bottom).
* **Every prompt names the button the player must press.** Prompts come from the same table the input uses, and CI checks every screen.
* On first launch, the player picks **Nintendo Switch prompts** (Kenney, CC0) or **original-style prompts**. The choice only changes the art; the controls stay the same.
* Controller diagrams, controller settings pages and **instructional loading screens** are converted without stretching art or breaking callouts.

![Basic Offence loading card: every gameplay button called out on a Pro Controller picture](assets/previews/loading_screen_example.png)

## Quick start

0. For a one-page map of everything a port must implement (pairing, 1–8 players, console modes, disconnects, prompt choice, mappings, illustrations, hardware validation), see [`docs/integration-checklist.md`](docs/integration-checklist.md).
1. Read [`docs/getting-started.md`](docs/getting-started.md). It takes about 15 minutes and covers the whole integration path.
   Working with an AI coding assistant? Fill in and paste [`AI-PROMPT.md`](AI-PROMPT.md).
2. Add `include/` (platform-independent, header-only) and `switch/` (the libnx backend, one `.cpp`) to your build.
3. Write your game's tables once, in the style of [`examples/example_game_tables.h`](examples/example_game_tables.h).
4. Call `ControllerManager::Update()` once per frame. Feed `PairingTrigger` the game state. Map input through `ContextMapper`.
5. Generate the manifest from those tables and check your screens:
   `python tools/check_controls.py your_controls.json --generated generated.json`.
6. Work through [`docs/validation-checklist.md`](docs/validation-checklist.md) on hardware.

```cpp
nxci::nx::ControllerManager pads;              // libnx backend
nxci::PairingTrigger trigger;                  // opens the applet from GAME STATE only
nxci::ContextMapper<8> mapper;                 // menu table (A/B Nintendo) vs gameplay table (positional)

pads.Init({.max_players = 4});
while (appletMainLoop()) {
  pads.Update();
  pads.LockPlayers(match_live);
  mapper.Request(match_live ? nxci::Context::kGameplay : nxci::Context::kMenu);
  if (trigger.Update(on_select_side, match_live, overlay_open, pads.ConnectionSignature(), humans)) {
    auto out = pads.ShowPairingApplet({.humans_wanted = humans});
    trigger.OnAppletClosed(out.result, pads.ConnectionSignature());
  }
  for (int p = 0; p < 4; ++p) feed_game(p, mapper.Map(p, pads.Player(p).held), pads.Player(p).left, pads.Player(p).right);
}
```

## Contents

| | |
|---|---|
| [AI-PROMPT.md](AI-PROMPT.md) | A copy-pasteable prompt, with placeholders, for integrating nxci with an AI coding assistant |
| [docs/getting-started.md](docs/getting-started.md) | Architecture, integration steps, where to adapt |
| [docs/controller-pairing.md](docs/controller-pairing.md) | The applet: init, configure, invoke, close, cancel; triggers per game type; the rules that keep it out of gameplay |
| [docs/console-modes.md](docs/console-modes.md) | Handheld, tabletop and docked; docking and undocking; Joy-Con configurations |
| [docs/multiplayer.md](docs/multiplayer.md) | Sources, slots, numbering, grace, locking during a match, 2/4/8 players |
| [docs/input-mapping.md](docs/input-mapping.md) | Positional gameplay, Nintendo menus, safe context switching, the manifest format |
| [docs/button-prompts.md](docs/button-prompts.md) | Kenney selection, sizing (texture vs visible size), original-style prompts, first-launch choice |
| [docs/controller-illustrations.md](docs/controller-illustrations.md) | Replacing controller pictures without stretching; fitting callouts |
| [docs/controller-settings.md](docs/controller-settings.md) | Adapting a game's own controls page; presets; remapping |
| [docs/instructional-loading-screens.md](docs/instructional-loading-screens.md) | The 9-step method, with Street12-NX as the worked example |
| [docs/texture-replacement.md](docs/texture-replacement.md) | Finding every prompt (the UI audit) and replacing textures safely |
| [docs/game-specific-integration.md](docs/game-specific-integration.md) | Decomp, static recomp and binary-patch hooks; worked notes per reference port |
| [docs/performance.md](docs/performance.md) | Cost budget and rules for frame-paced ports |
| [docs/troubleshooting.md](docs/troubleshooting.md) | Symptoms and causes |
| [docs/validation-checklist.md](docs/validation-checklist.md) | Source, PC, emulator and hardware checks; 2, 4 and 8-player procedures |
| [docs/licensing.md](docs/licensing.md) | Licences, provenance and what must stay private |
| [docs/asset-distribution.md](docs/asset-distribution.md) | Repository size: the three packages, and the Photo-Masters release asset with the eight full-resolution photos and masters |
| [references/](references/) | What WOTW-NX, Barnyard-NX and Street12-NX do, the MVP Baseball 2005 NX case study (built from these docs), the PES18-NX case study (eight players, nxci headers compiled in), an implementation review, and the hardware items still open |

## Repository layout

```text
include/nxci/        platform-independent headers (buttons, pairing, player slots, input/prompt mapping, Joy-Con, settings, optional stick range and latching)
switch/              libnx backend: nxci_switch/controller_manager.h + controller_manager.cpp
examples/            pairing integration, controller-manager test NRO, input mapping + manifest export,
                     prompt selection, controller settings, instructional-screen manifest, diagram fit spec
tools/               prompt_fit.py, diagram_fit.py, check_controls.py, make_assets.py, nxci_dds.py, cutout_white.py, photo_fit.py,
                     clean_alpha.py, validate_controller_assets.py, dxt5.py,
                     image_similarity.py, highlight_strip.py
assets/kenney/       Kenney Input Prompts: Nintendo Switch set (CC0)
assets/templates/    the original prompt-selection screen template (SVG + PNG)
assets/previews/     figures used by the docs
assets/controllers/  controller illustrations: README; candidates/commons-evan-amos/ + generated/ (public domain photos
                     and views, Public Candidate); street12/ (RESTRICTED) and candidates/gemini-* (unapproved, incl.
                     the PREFERRED gemini-pd-* set) are git-ignored and never public
references/          reference-port studies, implementation review, hardware validation items
tests/               host C++ tests (tests/host) and Python tool tests (tests/tools)
```

## What has been verified

* **Source inspection**: WOTW-NX v0.94.1, Street12-NX (original and Ultimate, v0.91.0; the controller changes up to v1.0.0 `33d4b46a`) and Barnyard-NX v0.92.0 (public source archive, commit `8d6a7b4`). MVP Baseball 2005 NX v0.3.0 (`b62fa121`), by xsaja, was built from the v0.2.0-draft docs alone and was the guide's first external test; its source was read as a case study, not as validation of nxci. PES18-NX v0.98.0 compiles nxci's `pairing.h` and `input_map.h` (unchanged) into its own driver; its source and report were read the same way.
* **Against libnx 4.12.0 headers and `hid_la.c`**: every libnx call. The backend and the test NRO compile and link with devkitA64 16.1 and `-Wall -Wextra`.
* **PC tests**: 3,286 host assertions with g++ 15.2 `-Wall -Wextra -Werror` (2026-12-25; the 0.2.0-draft baseline of 3,251 passed under MSVC `/W4 /WX`, which the audit did not re-run), 45 Python tool tests (including asset-validation tests that run when the private candidate assets are present), and the example manifest checked against tables generated from C++. The audited backend and test NRO also rebuild cleanly with devkitA64 16.1.
* **Controller assets**: the preferred realistic candidates (Gemini, public-domain references only) pass `tools/validate_controller_assets.py` (transparency, orientation, texture sizes, DXT5 format and decode quality), and every Street12-NX callout lands on its control. See [`assets/controllers/README.md`](assets/controllers/README.md).
* **Not verified**: nxci with real controllers on Switch hardware. The only console runs of nxci code so far are PES18-NX's `PairingTrigger` with one virtual Pro Controller (Switch OLED, firmware 23.0.0, docked), which is not hardware validation. This is listed item by item in [`references/hardware-validation-items.md`](references/hardware-validation-items.md).

## Licence

The code and tools are under **BSD-3-Clause** ([LICENSE](LICENSE)). The documentation and original templates are under
**CC BY 4.0** ([LICENSE-DOCS.md](LICENSE-DOCS.md)), except [`AI-PROMPT.md`](AI-PROMPT.md), which is **CC0**. The
Kenney assets are **CC0**. Nintendo Switch is a trademark of
Nintendo. This project is not affiliated with or endorsed by Nintendo. See [CREDITS.md](CREDITS.md) and
[docs/licensing.md](docs/licensing.md).

**Controller pictures.** Two kinds are redistributable today. Pick the one whose angle matches the original game's controller picture:

* the angled Pro Controller view on the Basic Offence card, `assets/controllers/pro-controller-angled/` (generated with Gemini from Evan-Amos's public-domain photographs only, Nintendo logo and wordmark painted out; approved 2026-12-25, CC0 for the maintainer's rights);
* Evan-Amos's public-domain photographs and the views made from them, in `assets/controllers/candidates/commons-evan-amos/` and `generated/` (photographer's copyright waived). They show Nintendo's logo and wordmark, which the public-domain dedication does not license; see [`docs/licensing.md`](docs/licensing.md).

Everything else stays private: the Street12-NX photos (`street12/`, restricted Nintendo photography) and every
Gemini-generated set (`candidates/gemini-*`, including the preferred `gemini-pd-*` realistic candidates, apart from the approved View1 copy), pending a
rights review. AI generation does not by itself grant redistribution rights; see `assets/controllers/README.md` for
provenance and the open questions.
