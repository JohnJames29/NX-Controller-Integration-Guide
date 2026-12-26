# Examples

| Folder | What it shows | Builds on |
|---|---|---|
| `example_game_tables.h` | The single source of truth for a fictional Xbox 360 football game: menu and gameplay tables, presets | header |
| `controller-manager/` | **nxci-test.nro**, a hardware test harness: modes, players, sources, styles, the applet from a menu item and from the trigger, and the shoulder-combo regression counter | devkitPro (`build.sh`) |
| `controller-pairing/pairing_integration.cpp` | Wiring `PairingTrigger` and `ControllerManager` into a game loop; a menu item; a weak C bridge for recompilers | devkitA64 (syntax-checked) |
| `input-mapping/export_manifest.cpp` | Prints bindings, actions and presets from the C++ tables for `check_controls.py --generated` | host |
| `controller-settings/controls_screen.cpp` | The rows of a Controls page for each preset and prompt style, plus the footer from the menu table | host |
| `prompt-selection/first_launch.cpp` | The first-launch prompt-style choice, persisted; the second launch skips it | host |
| `instructional-screens/controls.example.json` | A complete manifest: two contexts, two presets, a loading card, a footer, a settings page | `tools/check_controls.py` |
| `controller-diagram/fit_spec.example.json` | Fitting the angled Pro Controller photo into a 512×256 texture; two callouts correctly flagged as needing a leader | `tools/diagram_fit.py` |
| `controller-diagram/photo_views.example.json`, `make_street12_candidate_views.py` | Fitting an open-licence Pro Controller photo to the control positions of Street12-NX's loading-screen, Customise Controls and Select Sides textures; masters, anchors and a residual report (writes to `assets/controllers/candidates/generated/`, Public Candidate content; needs the full-resolution cutout from the Photo-Masters release asset, see `docs/asset-distribution.md`) | `tools/photo_fit.py`, `tools/cutout_white.py` |
| `controller-diagram/make_gemini_street12_textures.py`, `gemini_landmarks.json` | The maintainer's Gemini-generated masters: cleaning, landmarks, the six Street12-NX texture candidates with cross-correlation-refined placement and recomputed leaders, templates and example screens (writes to the git-ignored `assets/controllers/candidates/gemini-*`) | `tools/clean_alpha.py`, `tools/diagram_fit.py`, `tools/photo_fit.py`, `tools/validate_controller_assets.py` |
| `controller-diagram/make_gemini_pd_textures.py`, `gemini_pd_landmarks.json`, `street12_targets.json`, `compare_provenance.py` | **Preferred set:** the Gemini images made from public-domain references. Cleaning, landmark placement without forcing the old geometry, a per-callout landing check, recomputed leaders, PNG/DDS/DXT5 textures, templates, examples, and provenance similarity tables with calibration pairs (writes to the git-ignored `assets/controllers/candidates/gemini-pd-*`) | `tools/clean_alpha.py`, `diagram_fit.py`, `photo_fit.py`, `dxt5.py`, `image_similarity.py`, `validate_controller_assets.py` |

The host examples are built and run by `tests/host/build_msvc.bat`, with output in `tests/host/out/`.

Do not deploy `nxci-test.nro` as part of a game. It is a test tool. Copy it to a console only during an approved
hardware test session.
