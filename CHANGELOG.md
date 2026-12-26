# Changelog
## 0.6.0 (2026-12-26): Street12-NX v1.0.0, MVP Baseball 2005 NX and PES18-NX

Named after the PES18-NX integration went smoothly (maintainer decision 2026-12-26: 0.6.0 for a smooth integration,
0.5.0 had there been issues). 1.0 waits for many more ports. nxci itself is still **not hardware-validated** with real
controllers: its new code has PC tests and a devkitA64 build (A), and PES18-NX ran its `PairingTrigger` on a Switch
OLED with one virtual Pro Controller only.

* **Before going public (2026-12-26):** the packager's personal blocklist terms moved to the untracked
  `dist/forbidden-text.local.txt` (the packager refuses to build without it), and the repository history was rewritten
  so no commit carries them; the repository owner's GitHub handle is no longer blocked, so packages may link to the
  repository. The README now calls 0.6.0 a public pre-release, and `docs/licensing.md` says it has not been legally
  reviewed.

### Street12-NX v1.0.0 lessons, optional stick range and latching (2026-12-25)

Street12-NX reached v1.0.0 (Ultimate `33d4b46a`). Its controller changes were inspected (S) and folded in. The
maintainer tested Street12-NX's right-stick fix on a Switch OLED (H for Street12-NX).

* **Optional stick range and tap / flick latching** (maintainer decision 2026-12-25), **off by default**: `include/nxci/stick.h` (`StickOptions`, `NormalizeOuterRing`, `FlickLatch`, `InputLatch`) and `ManagerConfig::stick`. With a latch on, `Update()` also reads each connected source's HID sample ring (`hidGetNpadStates*`, up to 16 samples, same style choice as libnx `padUpdate()`, oriented like the live state), primes it after every reset (start-up, reconnect, controller applet) and folds taps and flicks made between frames into one frame. No heap, no RTTI or exceptions, C++17. A default config behaves as before. 26 host assertions added (3,286 in total); see `docs/performance.md` and hardware items 25 and 28.
* **`.gitattributes`:** LF for text, code, docs and scripts, CRLF for `.bat`, binary assets untouched, whatever `core.autocrlf` says, so package hashes are reproducible. The index already held LF, so only working copies changed.
* **`dist/make_packages.py`:** refuses every argument except `--out DIR` (a stray `--help` used to rebuild the zips in `dist/`).

* **Companion quads:** new rule in `docs/texture-replacement.md`. A controller icon drawn with a second quad (a player-colour strip, shadow or glow) cut to the original pad needs that quad replaced too, cut from the new controller's outline. Street12-NX's Select Sides strip left a gap under the Pro Controller until v1.0.0 replaced `49d1a59ed6fe3db0` as well, and restored the icon's size 9 rows lower.
* **`tools/highlight_strip.py`** (new, BSD-3): cuts such a strip from any replacement icon (the space between the grips under the belly, grown 2 texels, near white), reports the largest gap left, and draws a four-tint preview. On Street12-NX's own v1.0.0 icon it reproduces Street12-NX's strip within 18 of 4,096 texels at the alpha threshold, with gap 0. Three tests added (43 tool tests).
* **Select Sides candidates** (`make_street12_candidate_views.py`): the icon and empty place follow Street12-NX v1.0.0's placement, and the new `select_sides_strip_49d1a59ed6fe3db0.png` (gap 0) and `preview_select_sides_strip.png` are generated. `street12_targets.json` keeps the v0.91 rules (the private Gemini scripts use them) and adds `placement_rule_v1_0_0` and the strip's measured placement. `validate_controller_assets.py` knows the strip's size.
* **References:** `references/Street12-NX.md` gains a v1.0.0 section; `implementation-review.md` records S1 fixed, S2 off by default, S4 and S5 still present, and the right-stick flick fix; hardware item 13 notes Street12-NX's status, and item 27 (icon and strip flush) is new.
* **Latching evidence:** `docs/performance.md` records Street12-NX's OLED skill-move failure (0 right-stick flicks latched in 9 minutes), its two causes, and the maintainer's OLED test of the fix.

### Basic Offence card (2026-12-25)
* The README / docs loading-card example now uses a real Pro Controller picture and calls out every gameplay button
  (ZL, L, Minus, Left Stick, D-pad, ZR, R, Plus, X, A, Y, B, Right Stick), no leader crossing a control or another leader
  (`examples/controller-diagram/make_photo_loading_card.py`, checked by a tool test).
* Maintainer approval: the preferred Gemini set's angled View1 (Evan-Amos public-domain references only) is cleared for
  the guide as `assets/controllers/pro-controller-angled/` (halved, with the Nintendo Switch logo and wordmark painted
  out; CC0 for the maintainer's rights). View2 and every other Gemini file stay private.
* `tools/make_assets.py` no longer writes `assets/previews/loading_screen_example.png`; the vector card stays in
  `assets/templates/loading_screen_template.*`.

### MVP Baseball 2005 NX case study (2026-12-26)

* New `references/MVP-Baseball-2005-NX.md`: the port (v0.3.0, `b62fa121`, GPL-3.0) was built from the v0.2.0-draft
  docs only, with no nxci code, so it is not validation of nxci. Findings M1–M7 in `references/implementation-review.md`.
* `docs/input-mapping.md`: how to find the menu state in a static recompilation, and the single-table fallback (one
  by-position table, truthful redrawn prompts, a by-letter setting). The two-table default is unchanged.
* `docs/input-mapping.md`: the White/Black → L/R, triggers → ZL/ZR default is unchanged; the reverse is documented as a
  narrow exception for games whose UI already labels the triggers L and R.
* `docs/texture-replacement.md` §5: hash-matched runtime overlays for glyph atlases, disc detection rules, square
  plates, linked outline textures. `docs/button-prompts.md`: two glyph styles, no 1 px light rims.
  `docs/controller-illustrations.md`: scale photos down before pure-Python steps; AI renders that resemble official
  photos are treated as those photos. `docs/validation-checklist.md`: two-player screens, state-gated screens, a log
  line per replaced texture. `docs/controller-pairing.md`: port overlays pause the game.
* `references/implementation-review.md`: the stale "no latching" note now reflects `35efaf6`.

### Vector controller diagram removed (2026-12-26)

* Removed `assets/templates/controller_diagram_switch.*` and `loading_screen_template.*` (maintainer decision: the
  vector drawing looked poor next to the photos). `tools/make_assets.py` no longer generates them; it now writes SVGs
  with LF line endings.
* Public controller pictures are now the angled Pro Controller (`assets/controllers/pro-controller-angled/`) and the
  Evan-Amos front views (`assets/controllers/candidates/generated/`). Pick the one whose angle matches the original
  game's controller picture. New controls cards start from `examples/controller-diagram/make_photo_loading_card.py`.
* `examples/controller-diagram/fit_spec.example.json` now fits the angled photo (two callouts flagged for leaders).
* Supersedes the 2026-12-23 decision to keep the vector diagram as the logo-free fallback.
* `AI-PROMPT.md` rule 11 now lists the angled Pro Controller and says which picture fits which original angle;
  `assets/templates` is described as layouts only.

### PES18-NX case study (2026-12-26)

* New `references/PES18-NX.md`: PES18-NX v0.98.0 (GPL-3.0, Xbox 360 static recompilation, eight players) compiles
  nxci's `pairing.h` and `input_map.h`, unchanged, into its own nine-source driver. Its console runs used one virtual
  Pro Controller, so nxci is still not hardware-validated with real controllers. Findings PES1–PES4 in
  `references/implementation-review.md`; hardware items 6, 14 and 15 updated.
* Lessons folded in: no context switch when the game's menus and play read different logical buttons
  (`docs/input-mapping.md` §4); saved custom layouts after a by-letter to by-position update (§5); prompts in the
  game's own picture font redrawn as it is read (`docs/button-prompts.md` §6); style changes that apply from the next
  start (`docs/button-prompts.md`, `docs/controller-settings.md`); prompts the game resolves from the player's layout
  (`docs/game-specific-integration.md` §2); the setup screen reused in the pause menu (`docs/controller-pairing.md`
  §3); side features that still count to the original player limit (`docs/multiplayer.md` §6); two checklist items
  (`docs/validation-checklist.md` §6).

## 0.2.1-draft (2026-12-23): audit fixes
Fixes from a line-by-line audit of 0.2.0-draft (2026-12-22), packaged as 0.2.1-draft by the maintainer's decision so
the fixed build is not confused with the frozen 0.2.0-draft zips, which stay in `dist/` for rollback. Still **not
hardware-validated**: evidence below is S (source) and A (PC builds and tests).

* **Packages:** three zips, `NX-Controller-Guide-v0.2.1-draft-{Private,Public-Candidate,Photo-Masters}.zip`, plus `dist/SHA256SUMS-0.2.1-draft.txt`. The new **Photo-Masters** release asset holds the eight full-resolution public-domain files (40.9 MB) the Public Candidate no longer carries (maintainer decision: option C of `docs/asset-distribution.md`). The Private package keeps them. The private `nxci-test.nro` is rebuilt with the fixes below.
* **`AI-PROMPT.md` is CC0** (maintainer decision), an exception noted in `LICENSE-DOCS.md` and `CREDITS.md`.
* **Latching** stays out of the core (maintainer decision); revisit only if gameplay testing shows dropped taps or flicks.

* **Backend fixes** (`switch/controller_manager.cpp`; see `references/implementation-review.md` N1–N3):
  * the post-applet `NeutralGate` is armed with oriented bits, so a sideways single Joy-Con's confirming press no longer leaks through as A after 120 ms;
  * `pressed` is 0 on the frame `kEvConnected` arrives (`held` unchanged);
  * `Events(p)` right after `ShowPairingApplet()` covers the updates before and after the applet.
* **Original Xbox White/Black** (`buttons.h`): aliases `kXboxWhite`/`kXboxBlack` of the shoulder roles (no new enum values; Xbox 360 callers unchanged), `OrigLabel(kXbox, …)` labels, manifest names in `check_controls.py`, and "White/Black button" rejected in player-facing text.
* **Docs:** digital triggers and pressure-sensitive buttons (0xFF/0), `NpadGc` not accepted, the latching decision (kept out of the core, with a design for later), the hold type, the libnx cancel path (re-checked against libnx master).
* **Licensing consistency:** `candidates/commons-evan-amos/` and `generated/` are Public Candidate content everywhere (README, CREDITS, licensing, controller README, `.gitignore`); `street12/`, `gemini-*` and `_PRIVATE` files stay private.
* **Repository size:** `docs/asset-distribution.md` documents the split; `.gitignore` keeps the eight full-resolution files (40.9 MB, 92.3 % of the old Public Candidate) out of git. Nothing deleted.
* **Tooling:** `tests/host/build.sh` (POSIX twin of `build_msvc.bat`); `PACKAGE.md` gives the full POSIX test command; `dist/make_packages.py --out DIR`, and `.sh` files are packaged executable.
* **`AI-PROMPT.md`:** a copy-pasteable integration prompt with placeholders, linked from the README and getting started (CC0).
* Tests: 3,260 host assertions (9 new); 2 new Python tests (40 in total).

## 0.2.0-draft (2026-12-14): development draft FROZEN
Frozen pending practical integration in a port, hardware testing and the maintainer's approval for public release.
Still **not hardware-validated**.

* **Preferred realistic controller candidates.** The maintainer's second Gemini set, generated from Evan-Amos's public-domain photographs only (shoulder-facing View1, front View2):
  * originals kept untouched (SHA-256 verified);
  * cleaned masters;
  * landmarks (`gemini_pd_landmarks.json`);
  * all six Street12-NX textures as PNG, A8R8G8B8 DDS and **DXT5** DDS;
  * placement by landmarks without forcing Nintendo's geometry;
  * every callout checked to land on its control, and the three known leaders recomputed;
  * templates, example screens and comparison previews.
* **Provenance review.** `tools/image_similarity.py` and `compare_provenance.py`, with calibration pairs:
  * View1 is unrelated to Nintendo's angled photo at pixel level;
  * View2 shows intermediate similarity to Nintendo's front photo and is flagged for the rights reviewer;
  * no legal conclusion is drawn.
* **New tools.**
  * `tools/dxt5.py`: a BC3 encoder, decoder and DDS writer matching Street12-NX's container layout;
  * `tools/image_similarity.py`;
  * DXT5 checks in `validate_controller_assets.py`.

  There are 38 Python tests in total.
* `street12_targets.json`: Street12-NX's control positions as numbers only, derived from the cross-correlation-verified alignment.
* **Disclaimer** (independent, unofficial, not affiliated with or endorsed by Nintendo) added to the README and the licensing doc. CREDITS now covers the Evan-Amos and Gemini candidate sets.
* **Maintainer decision (2026-12-14):** the public-domain-reference Gemini images are approved from a visual and technical development standpoint, and remain the preferred realistic candidates. Public redistribution is pending a final rights review. The logo and wordmark are kept. The provenance (date, new conversation, Evan-Amos references only, prompt summary with its explicit prohibition on Nintendo promotional and commercial product photos) is recorded. The exact prompt is to follow. The model version and reference filenames are unconfirmed.
* **Gemini image provenance documentation: complete** (2026-12-14). It records:
  * the model, **Gemini 4 Hydrogen (Everyday help)**, and thinking level **High (Extra thorough)**, both confirmed by the maintainer's screenshot;
  * the generation date, December 14, 2026, in a new conversation;
  * the exact prompt, verbatim;
  * the three reference photographs: `Nintendo-Switch-Pro-Controller-FL.jpg`, `-BR.jpg` and `-BR-2.jpg` (Evan-Amos, public domain), with Commons-matching SHA-1 values.

  This supersedes the "unconfirmed" note in the entry above. Public redistribution is still pending the final rights review.
* **Packaging and documentation only:**
  * `docs/integration-checklist.md`, a one-page, engine-neutral map of the required integration topics;
  * the `dist/` packages `NX-Controller-Guide-v0.2.0-draft-Private.zip` and `NX-Controller-Guide-v0.2.0-draft-Public-Candidate.zip`, not published.
* The first Gemini set is relabelled a restricted alternative. Nothing was deleted: the Street12-NX photos, both Gemini sets, the Evan-Amos photos and views, and the vector diagram all remain, each documented.

## 0.1.1-draft (2026-12-14)
Still **not hardware-validated**.

* **Barnyard-NX source review** (v0.92.0 archive). It replaces the binary-only notes:
  * `references/Barnyard-NX.md` rewritten;
  * implementation review findings B1–B7;
  * new: inline private-use text glyphs (`docs/button-prompts.md` §6);
  * new: label mapping as a documented exception (`docs/input-mapping.md` §2);
  * new: runtime repair of baked loading-card prompts (`docs/instructional-loading-screens.md`);
  * texture-override safety rules (`docs/texture-replacement.md`).
* **Lessons learned** sections for controller settings and instructional loading screens, from Street12-NX and Barnyard-NX.
* **Authentic Pro Controller images: open-licence research.**
  * Found: a public-domain angled photo and a rear photo (Evan-Amos, Wikimedia Commons). Transparent cutouts were made and kept in `assets/controllers/candidates/`, git-ignored, pending approval.
  * No open front view or verifiable 3D model was found. A shooting specification for an original front photo is in `assets/controllers/README.md`.
  * The existing Street12-NX images stay private and unchanged, by the maintainer's decision.
* New tool `tools/cutout_white.py`, with 2 tests (15 Python tests in total).
* Hardware validation items 22–24.
* **Generated Street12-NX screen views (candidates).** Built from Evan-Amos's public-domain photos:
  * an angled master and a front master;
  * the loading-screen texture (`c5c5aa5b…`) and the Customise Controls texture (`91c12ac7…`), both 512×256;
  * the Select Sides icon (`475c9224…`, 256×128) and the empty-place silhouette (`9d297de2…`, 128×64);
  * control anchors, a fit report and previews.

  They are git-ignored and not used anywhere. The existing Street12-NX images are unchanged.
* New tool `tools/photo_fit.py` (landmark fit: similarity, inside-constrained, affine, homography; supersampled premultiplied rendering), with 4 tests (19 Python tests in total), plus the example spec `examples/controller-diagram/photo_views.example.json` and the generator `make_street12_candidate_views.py`.
* **Gemini-generated controller images** (the maintainer's View1–View4) prepared as the **preferred realistic candidates**:
  * originals kept untouched and verified by SHA-256;
  * cleaned copies (`tools/clean_alpha.py`: stray alpha specks, pinholes, edge halo);
  * landmarks for all four masters (`examples/controller-diagram/gemini_landmarks.json`);
  * the Street12-NX texture candidates for the loading screens, Advanced cards, In-Game Manual (with recomputed leaders), Customise Controls, the Select Sides icon and the empty place, as PNG and A8R8G8B8 DDS;
  * every control within 0.73 px of the console-verified positions;
  * before/after previews, templates and example screens;
  * the reproducible script `make_gemini_street12_textures.py`;
  * provenance and rights notes: View3 and View4 closely reproduce Nintendo's product photographs, and AI generation does not clear rights.
* New tools `tools/clean_alpha.py` and `tools/validate_controller_assets.py`, and `photo_fit.match_offsets` (cross-correlation alignment). 29 Python tests in total, including asset-validation tests that run when the private assets are present.

## 0.1.0-draft (2026-12-13)

First draft. It is **not hardware-validated**.

* `include/nxci`: buttons, console mode and pairing plan (1–8 players, HOS 8.0.0+ cap), `PairingTrigger` (driven by game state, with three policies), `PlayerSlotTable` (system numbering, grace, locking during a match), `BindingTable` / `ContextMapper` / `ResolvePrompt` / `ActionTable`, sideways Joy-Cons, `NeutralGate`, `SettingsStore` and `PromptChoiceScreen`.
* `switch/`: `ControllerManager` (libnx 4.x). It has no allocation in its per-frame path, and it classifies applet cancellation.
* Examples:
  * a buildable hardware-test NRO (`examples/controller-manager`)
  * the pairing integration
  * manifest export
  * the controls-screen model
  * the first-launch flow
  * a diagram-fit spec
* Tools:
  * `prompt_fit.py`
  * `diagram_fit.py`
  * `check_controls.py` (with `--generated`)
  * `make_assets.py`
  * `nxci_dds.py`
* Assets:
  * the Kenney Nintendo Switch set (CC0)
  * an original controller-diagram template, a loading-screen template and a prompt-selection template
  * previews
  * the Street12-NX Pro Controller images, inventoried and kept restricted
* Docs: 15 guides, 3 reference-port studies, an implementation review and the list of hardware validation items.
