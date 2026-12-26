# Controller illustrations

Status: **draft**. Last reviewed 2026-12-14.

This folder holds six kinds of controller illustration:

| Folder | Contents | Redistribution |
|---|---|---|
| `street12/` | The Nintendo Switch Pro Controller photographs used by Street12-NX, plus the derived textures and cutouts | **Restricted. Kept out of git by `.gitignore`, so they must not be published.** |
| `candidates/commons-evan-amos/`, `candidates/generated/` | Openly licensed photographs of the genuine Pro Controller found in the 2026-12-14 search, their cutouts, and the **generated Street12-NX screen views** built from them (see "Openly licensed replacement candidates" and "Generated Street12-NX screen views" below) | The photographer's copyright is waived (public domain). The Nintendo trademarks shown are not licensed. **Public Candidate content:** shipped in the Public Candidate package with that caveat; publication waits for the maintainer's approval of the package. Files marked `_PRIVATE` are excluded. The eight full-resolution photos and masters ship separately, in the Photo-Masters release asset (and the Private package), never in git ([`docs/asset-distribution.md`](../../docs/asset-distribution.md)). |
| `candidates/gemini-generated/`, `gemini-cleaned/`, `gemini-textures/`, `gemini-templates/` | The maintainer's first Gemini set (View1–View4) and everything made from it ("Gemini-generated controller images, first set" below) | **Restricted pending a rights review:** View3 and View4 closely reproduce Nintendo's product photographs. Kept out of git. |
| `candidates/gemini-public-domain-reference/`, `gemini-pd-cleaned/`, `gemini-pd-textures/`, `gemini-pd-templates/` | **PREFERRED realistic candidates:** the maintainer's second Gemini set, generated from Evan-Amos's public-domain photos only (shoulder-facing View1, front View2), with cleaned masters, the six Street12-NX textures (PNG, DDS, DXT5), templates and examples ("Gemini images from public-domain references only" below) | **Pending the maintainer's final rights approval.** Kept out of git. |
| `pro-controller-angled/` | **Approved 2026-12-25:** the angled Gemini view made from Evan-Amos's public-domain photos (View1 of the preferred set, halved), with its control anchors. Used by the README's Basic Offence card | **Public Candidate.** CC0 for whatever rights the maintainer holds; Nintendo logo and wordmark painted out, design not licensed (see below) |

**Maintainer decision (2026-12-14):**

* Keep the Street12-NX images, their original high-quality versions and the cutouts **privately**.
* Do not modify Street12-NX or replace its images yet.
* Keep the original diagram in `../templates/` as the publicly redistributable alternative (superseded 2026-12-26: the diagram was removed, see below).
* Review the photographs' redistribution rights later.
* Do not use any candidate in place of the existing images without the maintainer's approval.

Public ports should use the angled Pro Controller (`pro-controller-angled/`), an Evan-Amos view (`candidates/generated/`), whichever matches the original's angle, or Kenney's CC0 `controller_switch_pro` icon (`../kenney/`). Use the Street12-NX photographs only in private builds. Use them publicly only if you obtain permission, as described below.

**Maintainer decision (2026-12-25):** the angled view of the preferred Gemini set (`View1`, generated from
Evan-Amos's public-domain photographs only) is cleared for the guide and the Public Candidate, as
`pro-controller-angled/pro_controller_angled.png` (2336×1752 master halved to 1168×876, with the Nintendo Switch logo
and wordmark painted out so the picture carries no Nintendo mark). It replaced the vector
drawing on the README's Basic Offence card, which now calls out every gameplay button (Home and Capture are system
buttons). The front view (`View2`) is **not** cleared: it stays private, flagged for its similarity to Nintendo's front
photo. The rest of the Gemini sets stay git-ignored. Rebuild with
`python examples/controller-diagram/make_photo_loading_card.py` (`--publish` re-derives the picture from the private
master). The vector controller diagram and vector card were removed on 2026-12-26: they looked poor next to the photos.

---

## Street12-NX Pro Controller images (restricted)

### What they are

Both "approved" images are official Nintendo product photographs of the Nintendo Switch Pro Controller. They show
the Nintendo Switch logo and the Nintendo Switch wordmark.

* `pro_controller_approved.jpg` is the angled view. It shows the shoulder buttons ZL/L/R/ZR and the USB-C edge, on a black background.
* `pro_controller_front_approved.jpg` is the straight-on front view. It sits on a light grey/white checkerboard that is painted into the pixels (it has no alpha). This pattern is typical of images taken from stock "transparent PNG" aggregator sites.

Neither file carries author, copyright or licence metadata (no EXIF/XMP, only a JFIF header at density 1:1). The Street12-NX history records only that they are "the user's approved Pro Controller pictures" (commit `f77157d3`, 2026-12-05). It gives no original URL, photographer or licence.

### Redistribution assessment

**Rights could not be established. Treat both images as Nintendo copyright and trademark material and do not redistribute them.**

* The photographs are almost certainly Nintendo marketing or product photography. They are not covered by any licence found in the Street12-NX repositories (`LICENSE` GPL-3.0, `THIRD_PARTY_NOTICES.md`), and they are not listed there.
* The Nintendo Switch logo and wordmark that appear in both images are registered trademarks.
* The derived DDS textures have **already shipped** in the Street12-NX release packages and installer bundles (see the table below). That does not grant any right to republish them. It also means existing public releases carry the same exposure. Consider replacing them with an original diagram in a future release (see `references/implementation-review.md`).
* To use them publicly, you need written permission from the rights holder. Otherwise, use the guide's own pictures: the logo-free angled Pro Controller (`pro-controller-angled/`) or the public-domain Evan-Amos views (`candidates/generated/`).

### Inventory

All dimensions are in pixels. SHA-256 values are given in full so copies can be verified.

#### Source photographs

| File here | Original location | Format | Size | Bytes | SHA-256 |
|---|---|---|---|---|---|
| `street12/pro_controller_approved.jpg` | STREET12-NX-ultimate `tools/art/pro_controller_approved.jpg` | JPEG, RGB, no alpha, black background | 1679 × 937 | 142,480 | `cf42b8c9b342f9638134336e311d42e39495d737410ead95ba71e6b922f20cad` |
| `street12/pro_controller_front_approved.jpg` | STREET12-NX-ultimate `tools/art/pro_controller_front_approved.jpg` | JPEG, RGB, no alpha, painted checkerboard background | 1200 × 896 | 170,610 | `df8f420ae274108902576dace8314cbc47c8bfea029289600b44eae185078dfb` |
| `street12/source/Nintendo Switch Pro Controller Front View.png` | The maintainer's Downloads folder (downloaded 2026-12-05 08:23, 17 minutes before the JPEG was committed) | PNG, RGBA, real alpha | 1679 × 937 | 1,658,400 | `0199d9057612e865b6bf02ca3d24fe30e4c294c5eabc4c001905998d43a79713` |

The PNG is the **raw source of the angled image**, despite its "Front View" name. A pixel diff against `pro_controller_approved.jpg` shows the same photograph, re-framed (shifted and rescaled). The PNG's shoulder labels are wrong: they are mirrored, and ZL/ZR are misplaced. The approved JPEG has correct ZL / L / R / ZR labels. So the approved JPEG is an edited derivative: corrected labels, flattened onto black, saved as lossy JPEG.

* For any future rework, use the **approved JPEG**, or the cutout made from it (below), because its labels are correct.
* Keep the PNG only as a record of where the image came from. It has higher bit depth, but its labels are incorrect.

No higher-quality original of the **front** image was found. The searches covered both Street12-NX repositories, the v0.90.0 and v0.91.0 release folders, both installer folders, the Pages repository, and the maintainer's Downloads, Pictures and Desktop folders. The original STREET12-NX repository contains no Pro Controller images. Its only controller picture is an unrelated DualSense scan in `.deps/restreet/`.

#### Prepared cutouts (made for this guide)

These are lossless transparent PNGs at the photographs' full resolution, made with the same background rules that Street12-NX's `tools/street12_make_glyphs.py` applies at build time:

* Angled: the near-black pixels (max channel ≤ 6) connected to the corners become transparent. Pixels inside the controller keep alpha 255.
* Front: the light pixels (min channel ≥ 170) connected to the corners become transparent. The mask is then shrunk by 2 px and feathered by 1 px.

| File | Size | Visible bounding box (x0, y0, x1, y1) |
|---|---|---|
| `street12/prepared/pro_controller_angled_cutout.png` | 1679 × 937 RGBA | (181, 116, 1498, 830) |
| `street12/prepared/pro_controller_front_cutout.png` | 1200 × 896 RGBA | (56, 108, 1143, 861) |

They carry the same restriction as the source photographs.

#### Compiled game textures that contain the photographs

Street12-NX's generator scales and places the photographs into replacement textures named after the game texture's content hash. They are all 512×256, 256×128 or 128×64 DXT5 DDS files. `derived-dds/decoded-png/` holds lossless PNG decodes for inspection.

The files are byte-identical in STREET12-NX-ultimate `dist/switch/street12-nx/textures/replace/`, STREET12-NX `desktop-installer/engine/bundle/.../textures/replace/`, the v0.91.0 release `switch-files/.../textures/replace/` and the final installer export.

| File | Where the game shows it | Size | Visible alpha bbox | Picture | Placement in generator |
|---|---|---|---|---|---|
| `c5c5aa5b2918104c.dds` | Controller instructional loading screens ("CONTROLS – BASIC OFFENCE / DEFENCE" cards) | 512 × 256 | (1, 10, 406, 230) | angled | `DIAGRAM_FIT = (1.092, -11.0, -19.5)` |
| `c5c5aa5b2918104c.manual.dds` | In-Game Manual controls pages 3–4. Shown while the manual's footer is drawn. Adds leader lines to Move Player, Tactics and Through Pass / Rush GK | 512 × 256 | (1, 10, 406, 230) | angled | `DIAGRAM_FIT` + leaders |
| `c5c5aa5b2918104c.advanced.dds` | Advanced Offence / Advanced Defence loading cards. Shown while the 256×32 Tactics callout texture `add92b73bf683862` is bound. Adds leaders to Tactics and Through Pass / Rush GK | 512 × 256 | (1, 10, 406, 230) | angled | `DIAGRAM_FIT` + leaders |
| `91c12ac7ab9c27f8.dds` | Customise Controls and the pause menu's Controls page (the game's own copy of the diagram) | 512 × 256 | (2, 6, 413, 229) | angled | `CUSTOMISE_FIT` (`DIAGRAM_FIT` refined: every face-button marker within 4.5 px of 17.5 px from its button) |
| `475c92245ee8ea73.dds` | Select Sides, each player's controller icon (also the pairing-applet trigger marker) | 256 × 128 | (12, 5, 116, 77); v1.0.0: (12, 14, 116, 86) | front | uniform fit to box (5, 5, 124, 87), zoom 0.88, top-aligned; v1.0.0: box (5, 14, 124, 96), same size, 9 rows lower |
| `49d1a59ed6fe3db0.dds` (v1.0.0) | Select Sides, the player's colour strip under each icon (tinted per player at the draw) | 128 × 32 | (3, 0, 83, 19) | front (alpha outline only) | the space between the grips under the belly, grown 2 texels, near white (235); strip texel (u, v) at icon texel (22.1 + 0.985u, 63.5 + 0.985v) |
| `9d297de2f1e68c6e.dds` | Select Sides, empty player places (silhouette + light bar) | 128 × 64 | (6, 0, 128, 57) | front (alpha outline only) | silhouette of the front cutout, grain, bar rows 38–57 |

The original Xbox 360 diagram in `c5c5aa5b…` and `91c12ac7…` occupied the box (11, 7, 382, 228) of the 512×256 texture. The replacement is deliberately placed by a fitted uniform scale and offset rather than by stretching it to that box. See `docs/controller-illustrations.md` for the method.

Preview sheets made while the Street12-NX work was in progress are listed for reference only. They were not copied here because they duplicate the inventory above:

* `out/polish/photo_preview.png`: 1024×768. It shows the angled photo at loading-card scale and at icon scale.
* `out/polish/pro_big.png`: 800×480.
* `out/polish/pro_small.png`: 390×276.

These two show the earlier hand-drawn diagram, which has been superseded.

### Rules for using these files

1. Keep `assets/controllers/street12/` out of every public commit, archive and release. The root `.gitignore` excludes it. Do not force-add it.
2. Do not upscale the photographs beyond their native resolution for larger textures. Above roughly 2× the visible size, start from a higher-resolution source (the Photo-Masters pack).
3. Do not stretch either photograph non-uniformly. Fit it with one uniform scale and offset (`tools/diagram_fit.py`), and add leader lines where a callout cannot reach its button.

---

## Openly licensed replacement candidates (research, 2026-12-14)

**Goal.** Find photographs or accurate 3D models of the **genuine** Nintendo Switch Pro Controller that:

* permit modification and redistribution;
* keep its exact shape, proportions, colours, button placement, labels and logo;
* provide both a front view and an angled view, on transparent backgrounds.

A generic controller drawing does not qualify.

### Where we searched

* **Wikimedia Commons**: `Category:Nintendo Switch Pro Controller`, plus a full-text file search for "Switch Pro Controller" (licences read from each file page).
* **Openverse**: aggregates Flickr, Commons and other CC sources.
* **Sketchfab**: downloadable models, licence read through the public API.
* Web search for GrabCAD, CGTrader and 3dmodels.org.

### Result: angled view found, front view not found

| Candidate | View | Size | Licence (as stated by the source) | Accuracy | Verdict |
|---|---|---|---|---|---|
| **Evan-Amos, `File:Nintendo-Switch-Pro-Controller-FL.jpg`** (Commons, 2017-06-19, Nikon D7100) | Angled, from front left and above | 4500 × 3500 JPEG, pure white seamless background | **`{{PD-self}}`**: released into the public domain by the photographer. No conditions; credit requested as a courtesy. | Genuine standard Pro Controller. Exact shape and colours, A/B/X/Y and the D-pad arrows legible, Home ring, − and + buttons, and the faint printed Nintendo Switch logo and wordmark | **Best angled candidate.** Cutout made. |
| Evan-Amos, `File:Nintendo-Switch-Pro-Controller-BR-2.jpg` (same series) | Rear, showing L/R/ZL/ZR from behind | 4500 × 3500 | `{{PD-self}}` | Genuine | Useful as a shoulder-button inset. Cutout made. |
| Evan-Amos, `…-BR.jpg`, `…-FL-2.jpg` | Rotated front from the far side; rear | 4500 × 3500 | `{{PD-self}}` | Genuine | Not needed (FL and BR-2 cover these views) |
| Tim Whitehouse, `File:Nintendo.Swtich.Pro.Controller.Black.jpg` | Roughly top-down (rotated 90°) | 3024 × 4032 phone photo | CC0 | Genuine, but worn stick caps, perspective distortion, on blue fabric, uneven light | **Not recommended.** Rectifying it would compromise accuracy. |
| TaurusEmerald, Smash Bros and Zelda editions (Commons) | Front-ish, on a table | ≈ 3400 × 2500 | CC BY-SA 4.0 | Special-edition colours, not the standard controller | Not suitable (wrong colourway; share-alike) |
| Flickr `12173213@N00` ×3 (via Openverse) | Various | 1024 × 768 | CC BY-SA 2.0 | Low resolution | Not suitable |
| Sketchfab `7b739b6bde5445e3ba4b861ed84fdfdf` "Nintendo Switch Pro Controller" | Any (3D) | 316,786 faces, 4 textures | Marked CC BY | Realistic, textured, with the Switch logo | **Not recommended.** Anonymous uploader (`wffefefefesfrte4t4`), published 2026-07-29, no description. The uploader's right to license it cannot be verified; it may have been extracted from a commercial or game asset. |
| Sketchfab `5e09103601b04f469ca6dbe5cfde00d9` (PixelTaku), `42c991b68d3b421bba7bb04700e005e4`, `58fb550e9e754f0e835e47c448f60ba3` | 3D | 4.7k–145k faces | CC BY | Untextured or approximate shape | Not accurate enough |
| GrabCAD "Nintendo Switch Pro Controller Scan" | 3D scan | — | GrabCAD's own terms (not an open licence) | — | Not usable for redistribution |
| CGTrader, 3dmodels.org | 3D | — | Commercial licences | — | Not open |

**No openly licensed, accurate, straight-on front photograph or model of the standard Pro Controller was found.**

### Candidate files (`candidates/commons-evan-amos/`, Public Candidate)

| File | Size | SHA-256 | Notes |
|---|---|---|---|
| `Nintendo-Switch-Pro-Controller-FL.jpg` | 4500 × 3500, 3,138,535 B | `8d9ee6499fb29c8887f0b6d6796d28acbb6149ed8b9fb08791e8aea9513e9d90` | Unmodified download. SHA-1 `f9d00faeb7ff3fb7e84951ec1cc2e184c6f39fd5` matches Commons. |
| `Nintendo-Switch-Pro-Controller-BR-2.jpg` | 4500 × 3500, 2,879,639 B | `2f7a2641577000678b45e04938b9fda0f3c714e6b89b6c4129687e6e3f3df582` | Unmodified. SHA-1 `423b7e702a7163d1ad14ee2d8ef66de4a954a7eb` matches Commons. |
| `pro_controller_angled_cutout.png` | 4500 × 3500 RGBA, visible box (387, 332, 3955, 3215) | `20c4dae56487bffbbdb21af5d6e31754c7b524b14abc15b520a477814412a0c3` | `tools/cutout_white.py --thresh 250 --band 2`. Checked at full size on magenta: no white fringe. |
| `pro_controller_rear_cutout.png` | 4500 × 3500 RGBA, visible box (526, 338, 4096, 3090) | `e5bd7a087991a621b5962670cb6034cf222d269e401395979162c785147b6688` | Same settings |
| `preview_texture_scale.png`, `_2x.png` | 784 × 256 | — | The angled cutout fitted into Street12-NX's 512×256 diagram box (406×220) and its 112×82 icon box, on a dark UI colour |

### PC-side evaluation of the angled candidate

* **Accuracy:** genuine product, correct colours and labels. The face lettering is legible at the 512×256 diagram size.
* **Fit to existing diagrams: weaker than the Street12-NX photo.**
  * Its visible aspect is 1.24:1. Street12-NX's angled photo is 1.79:1. In the 406×220 box, the controller fills only 272×220, so the face buttons come out smaller than in the current texture.
  * The camera looks down from the front. **ZL and ZR are not visible**, and L and R are only slivers. Callouts to the triggers would need the rear photo as an inset, or leader lines to the controller's top edge.
  * Every callout must be re-fitted with `tools/diagram_fit.py`. The anchors differ from the current photo.
* **Contrast:** the dark grey controller is low-contrast on dark UI. It may need a subtle rim light or outline, done in the texture and not as a stretch.
* **Not checked:** hardware display at 720p handheld and 1080p docked ([hardware item 24](../../references/hardware-validation-items.md)).

### Rights assessment (not legal advice)

* `{{PD-self}}` covers the **photographer's copyright** only. Commons' template also grants anyone the right to use the work for any purpose, where public-domain dedication is not legally possible.
* It does **not** license Nintendo's **trademarks**: the Nintendo Switch logo and wordmark printed on the controller face. Nor does it license any **design rights** in the controller's shape. Showing the real controller to identify its buttons is a common, descriptive use, but whether it is permitted depends on the jurisdiction and the context. The maintainer should decide, if needed with advice.
* If a public release must avoid the logo, it can be retouched out of the faceplate. That departs from the authentic appearance, so it needs the maintainer's approval.
* Credit, even though public domain requires none: "Photo: Evan-Amos, Wikimedia Commons, public domain".

### How to obtain an authentic front view (recommended next step)

None of the open sources provides one. In order of preference:

1. **Photograph a genuine Pro Controller yourself** and dedicate the photo to CC0. The project then owns the copyright outright. Specification:
   * a standard (non-edition) controller, cleaned, with sticks centred;
   * camera **straight overhead**, sensor parallel to the faceplate;
   * a long lens (≥ 85 mm full-frame equivalent, from ≥ 1.5 m) to minimise perspective;
   * diffuse light from two sides, white seamless background, so `cutout_white.py` can separate it;
   * ≥ 4000 px wide, RAW plus JPEG;
   * one more shot of the top edge, for the shoulder buttons.

   Record the date, camera and licence in this file.
2. **Ask the photographer of the angled photo** (Evan-Amos) whether a straight-on photo from the same session exists or can be made under the same terms.
3. **Render from a 3D model**, but only one whose authorship and licence are verifiable. None of the models found qualifies today.

---

## Generated Street12-NX screen views (candidates, 2026-12-14)

**Status: candidates only.** Nothing has replaced a Street12-NX image, and nothing is published yet. The files are in
`candidates/generated/`, which ships in the Public Candidate package, except `compare_street12_vs_candidate_PRIVATE.png`.

### What "generated" means here

* Every pixel comes from Evan-Amos's public-domain photographs. Nothing is painted, traced or synthesised, so the controller's shape, colours, button lettering, Home ring, Nintendo Switch logo and wordmark are the real controller's.
* The views are made by geometric transforms of those photos:
  * **angled views:** rotation and uniform scale only, with no distortion;
  * **front view:** one perspective re-projection of the faceplate, a homography fitted on eight faceplate controls.
* `tools/cutout_white.py` makes the cutout and `tools/photo_fit.py` the fit.
* `examples/controller-diagram/make_street12_candidate_views.py` rebuilds everything from `commons-evan-amos/pro_controller_br_cutout.png`.

The source is `File:Nintendo-Switch-Pro-Controller-BR.jpg` (Evan-Amos, `{{PD-self}}`, 4500 × 3500, SHA-256
`277e03ff77a176258d33bef5bafccbded4c25985b82d598b9b58e24aa3f1283e`; SHA-1 `16c8bdce47065105539ca021a36f7ac14441a732`
matches Commons), rotated 180°. Seen that way, the camera sits on the shoulder-button side, above the faceplate. That is
the same family of view as Street12-NX's loading-screen photo: the USB-C edge and the L/R buttons face the camera, and
the logo reads upright.

### Which Street12-NX screen each view is for

| Candidate file | Street12-NX screen | Replaces (private reference) | Size | Visible box | View | Placement |
|---|---|---|---|---|---|---|
| `pro_controller_angled_top_edge_master.png` | Master for the loading screens and Customise Controls | `street12/pro_controller_approved.jpg` (angled) | 3526 × 2246 | (40, 38, 3487, 2206) | Angled, top edge toward camera, levelled (−8.1°) | Full resolution, transparent |
| `pro_controller_front_rectified_master.png` | Master for Select Sides | `street12/pro_controller_front_approved.jpg` (front) | 3151 × 2189 | (40, 39, 3112, 2150) | Front, re-projected | Full resolution, transparent |
| `loading_screen_c5c5aa5b2918104c.png` | **Controller instructional loading screens** ("CONTROLS – BASIC OFFENCE / DEFENCE"), and the base for the `.manual` (In-Game Manual) and `.advanced` (Advanced cards) variants | `c5c5aa5b2918104c.dds` | 512 × 256 | (1, 3, 399, 254) | Angled | Undistorted, at the largest size inside Street12-NX's region (1, 4)–(408, 254) |
| `controller_settings_91c12ac7ab9c27f8.png` | **Customise Controls**, and the pause menu's Controls page | `91c12ac7ab9c27f8.dds` | 512 × 256 | (1, 3, 399, 254) | Angled | Same rule, fitted to the Customise Controls positions |
| `select_sides_icon_475c92245ee8ea73.png` | **Select Sides**, each player's controller icon (also the pairing-trigger marker texture) | `475c92245ee8ea73.dds` | 256 × 128 | (12, 14, 117, 86) | Front | Street12-NX v1.0.0's rule: uniform fit to (5, 14, 124, 96), zoom 0.88, top-aligned. Street12-NX's icon box is (12, 14, 116, 86). |
| `select_sides_strip_49d1a59ed6fe3db0.png` | **Select Sides**, the player's colour strip under each icon | `49d1a59ed6fe3db0.dds` | 128 × 32 | (4, 8, 81, 19) | Front outline | `tools/highlight_strip.py` cut from the icon above at Street12-NX v1.0.0's strip placement; largest gap 0 texels. Thinner than Street12-NX's strip (rows 0–19) because this view's belly sits lower. |
| `select_sides_empty_9d297de2f1e68c6e.png` | **Select Sides**, empty player places (silhouette + light bar) | `9d297de2f1e68c6e.dds` | 128 × 64 | (6, 7, 128, 63) | Front outline | The front view's outline in (0, 7, 92, 71) (Street12-NX v1.0.0) at zoom 0.88, in the game's measured style (grey ≈ 176, alpha ≈ 130, edge to 170, grain), plus the light bar (x 92–128, rows 38–57) |

Supporting files:

| File | Purpose |
|---|---|
| `anchors.json` | Control centres (A, B, X, Y, D-pad, −, +, Home, sticks, L, R) in each file's own pixels, for drawing arrows, callouts and labels |
| `fit_report.md` | Per control: Street12-NX's position, the candidate's position, and the error |
| `fit_loading_screen_….png`, `fit_controller_settings_….png` | 3× previews. Yellow crosses mark Street12-NX's control positions; green circles mark where the candidate puts each control. |
| `preview_candidates_public_safe.png` | All candidates on a dark UI colour. It contains no Street12-NX or game art. |
| `preview_select_sides_strip.png` | 3× preview: the Select Sides icon over its strip in four player tints, on a plain grey. No game art. |
| `preview_masters.png` | Both masters side by side |
| `compare_street12_vs_candidate_PRIVATE.png` | Street12-NX's decoded textures beside the candidates. **It contains the restricted photos, so it must never be published.** |

SHA-256:

| File | SHA-256 |
|---|---|
| `pro_controller_angled_top_edge_master.png` | `ab61baee9b905ee9babdb1982d7d154f5cfb2b4df51e6248010660f07627aef0` |
| `pro_controller_front_rectified_master.png` | `203180a6966a512512bd4c2ea85828deaea190f6f9ee3b4ce3e1c9ef874ee887` |
| `loading_screen_c5c5aa5b2918104c.png` | `de6f0b069f4aa285287d53847085234d7747e3dbc42afffb8de254c89bc5d7af` |
| `controller_settings_91c12ac7ab9c27f8.png` | `99a9cad3dc4b6cae1bbf959a3da99cad310d21ad2f01507f75bcbf6b90df7f44` |
| `select_sides_icon_475c92245ee8ea73.png` | `7c425e202307e8f14e486180970d51d36d893e282915047523fb80f6809046b5` |
| `select_sides_empty_9d297de2f1e68c6e.png` | `67b9930e25f54cdd7c008b51950e1dd57f5c3657c3f955a660d3a20bfcbad3b7` |
| `select_sides_strip_49d1a59ed6fe3db0.png` | `d16ada80ebb7c6aa12cc66972165cd00dd05e004ecc1aaf63914ace95c36bf57` |
| `commons-evan-amos/pro_controller_br_cutout.png` (input) | `1befd51e9e5aea5cbbfb397782189ded859d9ac5cf88b8fd3f8195a1ae56214f` |

The output is deterministic: rerunning the script reproduces these hashes. `photo_fit.py` with
`examples/controller-diagram/photo_views.example.json` reproduces the two 512 × 256 files byte for byte.

### How close they come to Street12-NX's layouts

| Screen | Visual match | Control positions vs Street12-NX's console-verified ones |
|---|---|---|
| Loading screens | Same region, same left-aligned composition, the full controller at about the same size | **RMS 30 px, max 45 px** (A 23, B 22, X 35, Y 33, D-pad 26, LS 39, RS 18) |
| Customise Controls | Same | **RMS 26 px, max 41 px** |
| Select Sides icon | Same box as v1.0.0's, within 1 px | Controls up to 15 px lower than on Street12-NX's icon. Nothing points at them. |
| Select Sides strip | Flush under the grips (gap 0 texels) | n/a (outline only) |
| Select Sides empty place | Same layout and style | n/a (outline only) |

**Why the angled views cannot match the callouts exactly.** Street12-NX's photo was taken from much lower, almost level
with the top edge. The faceplate is strongly foreshortened, and the grips are hidden. Evan-Amos's camera is higher, so
the vertical spacing between controls is about 30 % larger relative to the horizontal spacing, and the grips show. A 2D
transform cannot change a camera's elevation. Three fits were tried:

| Fit | Control RMS | Result |
|---|---|---|
| Undistorted, full size (chosen) | 30 px | Authentic, same visual size; callouts need re-routing |
| Undistorted, shrunk to the size with the lowest control error (88 %) | 17 px | Smaller than Street12-NX's picture, and still far outside its 4.5 px tolerance |
| Affine or homography "matched" to the controls | 6.5 px | **Rejected.** It squashes the controller vertically, so its proportions are no longer true. It still misses the tolerance, and the left grip and bottom are clipped. |

**To use these on Street12-NX's screens,** the game's fixed callouts must be re-routed to the candidate's controls. Use
`anchors.json` and the method in `docs/controller-illustrations.md` §2:

* leader lines in the callout style, inside the texture;
* context variants for the Manual and Advanced cards.

Then re-verify every callout on the console, as Street12-NX did ("0 stray leaders"). Until then, the existing
Street12-NX textures stay.

### Known limitations

* **No ZL/ZR faces and no L/R lettering** are visible from this camera. Street12-NX's photo shows the ZL/L/R/ZR labels. Trigger callouts must point to the shoulder humps, or use the rear photo `pro_controller_rear_cutout.png` as an inset.
* **The front view is a re-projection.** The faceplate, buttons, logo and wordmark are geometrically correct for a straight-on view. Parts that stand out of the faceplate are not:
  * the stick caps lean slightly downward;
  * the top edge with the USB-C port stays visible;
  * the grips look shorter than in a true front photo.

  This is invisible at icon size (256 × 128 and smaller). Do not use the front master above about 600 px wide where a true front photo is expected. An original front photograph (see the specification above) would remove this limitation.
* The landmarks were measured by eye on zoomed grids, to about ±15 px on the 4500 px photo (±2 px in a 512 × 256 texture).
* Low contrast on dark UI: the controller is dark grey. Check legibility at 720p handheld ([hardware item 24](../../references/hardware-validation-items.md)).

### Before any public use (maintainer decisions)

1. Approve the candidates, and choose for each screen whether to use them.
2. Decide on the Nintendo Switch logo and wordmark on the faceplate. They are trademarks, which the public-domain dedication does not cover. The options are to keep them, or to retouch them out, which departs from the authentic look.
3. Re-route the callouts and re-verify them on the console.
4. Done for the Public Candidate (2026-12-22): `.gitignore` now ignores only `candidates/gemini-*/`, `*_PRIVATE*` and the eight full-resolution files, which ship in the Photo-Masters release asset from 0.2.1-draft ([`docs/asset-distribution.md`](../../docs/asset-distribution.md)). The credit "Pro Controller photographs: Evan-Amos, Wikimedia Commons, public domain" is in CREDITS.md; add it to the port's notices too.

---

## Gemini-generated controller images, first set (superseded as preferred; restricted alternative, 2026-12-14)

**Status: superseded as the preferred set by the public-domain-reference images below. Kept as a restricted
alternative, pending a rights review.** They are private and git-ignored. Nothing in Street12-NX or any other port has
been changed. The Evan-Amos candidates above and the angled Pro Controller
(`pro-controller-angled/`) remain the alternatives.

### Provenance

| Item | What is known |
|---|---|
| Who made them | The maintainer, with Google Gemini, on 2026-12-14. Nothing in this guide was generated by AI. The guide only cleaned, measured, placed and validated the images. |
| What Gemini was given, as stated by the maintainer | "based on the Evan-Amos public-domain photographs and the original Street12-NX camera perspectives" |
| Not recorded | The exact prompts, reference images, model version and date and time of each image. **Record these** in this file, for traceability and for the rights review below. |
| Embedded metadata | None. The PNGs carry no text chunks, EXIF or C2PA manifest. Google states that Gemini images carry an invisible SynthID watermark; it was not checked here, and cleaning does not intentionally alter it. |
| Background removal | All four arrived as RGBA with the background already removed. They carried background-removal debris; see "Cleaning". |

**What the images resemble.** Each master was compared with the photograph it appears to be based on. Both were
scaled to the same visible box, then their silhouette overlap (IoU) and greyscale correlation (NCC) were measured:

| Gemini master | Closest reference | Silhouette IoU | Greyscale NCC | Reading |
|---|---|---|---|---|
| View4 | Street12-NX's angled photo (`street12/pro_controller_approved.jpg`, Nintendo product photography) | 0.997 | 0.990 | A near-replica of the Nintendo photo |
| View3 | Street12-NX's front photo (`street12/pro_controller_front_approved.jpg`, Nintendo product photography) | 0.982 | 0.994 | A near-replica of the Nintendo photo |
| View2 | Evan-Amos `Nintendo-Switch-Pro-Controller-FL.jpg` (public domain) | 0.993 | 0.899 | A close re-rendering of the public-domain photo |
| View1 | Evan-Amos `…-BR.jpg`, rotated (public domain) | 0.813 | 0.315 | A new perspective in the same family |

The same holds at texture size. View4 in Street12-NX's 512×256 diagram has silhouette IoU 0.996 and greyscale
NCC 0.974 against the shipped Street12-NX texture.

### Copyright, trademark and redistribution (not legal advice)

AI generation does **not** settle any of these questions:

* **The Nintendo product photographs.** View3 and View4 reproduce the composition, lighting and geometry of the two Nintendo photos Street12-NX used, almost pixel for pixel. If those photos, or images derived from them, were given to Gemini, View3 and View4 may be derivative works of Nintendo's copyrighted photographs. Their redistribution would then carry the same restriction as `street12/` ("Restricted" above). Even if they were not given to Gemini, the near-identity is evidence a rights reviewer will ask about. **Until the review is done, treat View3 and View4, and every texture made from them, as restricted like the Street12-NX photos.**
* **The Evan-Amos photographs** are public domain, so a re-rendering of them (View1, View2) raises no photographer's-copyright issue from them.
* **Trademarks and design.** All four show the Nintendo Switch logo and wordmark, and the controller's industrial design. Neither the public-domain source nor AI generation licenses these.
* **The AI output itself.** In several jurisdictions, including current US Copyright Office guidance, purely AI-generated imagery may not be protected by copyright at all. So the maintainer may not be able to *license* it, for example under CC0 or CC BY, as an author would. The service's terms govern its use. Check Google's current Gemini terms and generative-AI prohibited-use policy before any public release.
* **Watermarks.** Do not remove or obscure any provenance marking that the service applies, visible or invisible.

### Roles

| Master | Role |
|---|---|
| **View4** (2720×1530) | **Primary:** instructional loading screens, Advanced cards, In-Game Manual, Customise Controls. It is Street12-NX's angled camera: top edge toward the viewer, ZL/L/ZR/R labelled. |
| **View3** (2336×1752) | **Front:** the Select Sides player icon and empty-place silhouette, and other player-selection screens |
| View1 (2336×1752) | General-purpose angled view, with the top edge and USB-C visible |
| View2 (2336×1752) | Optional view from front-left and above |

### Accuracy checks against the genuine controller

These checks compare the masters with Evan-Amos's photographs of a real Pro Controller:

* **Shoulder labels (View4):**
  * Placement is correct. ZL sits above L on the left, and ZR above R on the right, exactly as printed on the real controller (Evan-Amos `BR`, rotated).
  * The styling differs. The genuine labels are small, low-contrast grey prints. View4's are larger and bright white, as in Street12-NX's marketing photo. This helps legibility, but it is not how the real controller looks. It was left as generated, because the brief says not to redesign the images.
* **Face, logo and wordmark:**
  * X is at the top, Y left, A right and B bottom. − is left of + (View1 to View4).
  * The Home icon (house) and the Capture button (rounded square with a dot) are correct.
  * The Switch logo and the NINTENDO/SWITCH wordmark read correctly in all four images, so none is mirrored.
  * Every glyph checked at full resolution was crisp: no warped letters and no extra or missing buttons.
* **Top edge (View4):** the sync button, USB-C port and LED dot are in the real controller's order.
* **Orientation, by an automated check:** ten landmark relations (A right of Y, X above B, ZL above L, …) pass for all masters and textures. The same check flags a mirrored or upside-down copy in the unit tests.
* **Proportions:** no image was stretched, squashed or rotated. Every placement is a uniform scale plus an offset.

### Cleaning (`tools/clean_alpha.py`)

The originals in `gemini-generated/` are never written; their SHA-256 values are verified before and after each run. The cleaned
copies are in `gemini-cleaned/`.

| Master | SHA-256 of the original | Stray islands removed | Alpha-noise px snapped | Edge px recoloured | Cleaned SHA-256 |
|---|---|---|---|---|---|
| View1 | `44ec6ad04c621399c299777f678ece74d01f6728867e896f6db71d753cb2cba1` | 17 (29 px) | 11,929 | 14,845 | `6fd5c9ff9f1ca48c61a277e9fdeecc7a79f33a0a15f700284c1897ac7edb795c` |
| View2 | `8b11820d196278189a363daa720751798b824625a2dfe260ef2f23d8deb92aa1` | 7 (11 px) | 8,996 | 16,043 | `74962051a9f6236f26e315876d654c0d6a1f8f58e23589136d8099fe86948340` |
| View3 | `92636e8e1e1bc247206690835cef4bb83d54ff864681851f6094ad04fa26fd68` | 5 (8 px) | 8,434 | 20,162 | `4cbb3cc0e9f62087ac3a867fcdafc1ef5940cfe14d44922f17e48eb75f7f5e13` |
| View4 | `c5623479aac12f21a22f7f4539f06223188f6d8d9b00c56d4c2307bd05724404` | 0 | 1,956 | 16,298 | `dcaa7dce73a60be1a144b8c0e0b7ee6ef3e106a1e6198e25ac24d22f8559add5` |

**Problems found in the originals** (`tools/validate_controller_assets.py`):

* thousands of near-invisible alpha ≈ 2 specks: 530 to 7,703 separate components per image;
* enclosed alpha-254 pinholes;
* a light halo on the outermost pixel: +31, +24 and +19 luminance on View2, View1 and View3. View4 had no halo.

**What cleaning changed:**

* removed the specks;
* snapped alpha ≤ 3 to 0 and alpha ≥ 252 to 255;
* recoloured only the 1 px edge ring and the semi-transparent pixels from the controller's own interior colour;
* bled colour into the transparent area, so filtering and mipmaps pull in no fringe.

**What it did not change:** resolution and geometry. 99.6–99.7 % of opaque pixels are byte-identical to the original.

All 74 validator checks pass on the cleaned set. Before cleaning, the same checks failed 13 times.

### Street12-NX texture candidates (`gemini-textures/`)

| File | Street12-NX screen | Size | Visible box (Street12-NX's) | Max control error vs console-verified positions | Callouts |
|---|---|---|---|---|---|
| `loading_screen_c5c5aa5b2918104c.png` | Controller instructional loading screens (Basic Offence/Defence cards) | 512×256 | (1, 9, 406, 231) ((1, 10, 406, 230)) | **0.73 px** (15 controls) | ZL, ZR, L, R, Y, A and B touch their markers (each within 4.5 px) |
| `advanced_cards_c5c5aa5b2918104c.advanced.png` | Advanced Offence/Defence cards | 512×256 | same | same | Leaders recomputed: Tactics → D-pad left arm, Through Pass / Rush GK → X |
| `in_game_manual_c5c5aa5b2918104c.manual.png` | In-Game Manual controls pages 3–4 | 512×256 | same | same | Leaders recomputed: Move Player → left-stick well, Tactics → D-pad left arm, Through Pass / Rush GK → X |
| `customise_controls_91c12ac7ab9c27f8.png` | Customise Controls and the pause Controls page | 512×256 | (2, 5, 413, 230) ((2, 6, 413, 229)) | **0.50 px** | A, B, X and Y markers each within 4.5 px (Street12-NX's criterion) |
| `select_sides_icon_475c92245ee8ea73.png` | Select Sides player icon (also the pairing-trigger marker texture) | 256×128 | (12, 5, 116, 77) (identical) | **0.16 px** (10 controls) | none |
| `select_sides_empty_9d297de2f1e68c6e.png` | Select Sides empty player place | 128×64 | (6, 0, 128, 57) (identical) | — | none |

Each texture also comes as `.dds`: uncompressed A8R8G8B8, from `tools/nxci_dds.py`. Street12-NX's loader matches the
original texture's format, which is DXT5, so encode with the port's DXT5 encoder before use.

**How the placement was done:**

1. **View4 into the 512×256 diagrams.**
   * Start with one uniform scale and offset fitted to Street12-NX's control positions (`tools/diagram_fit.py` `fit_uniform`), kept inside Street12-NX's region (`constrain_inside`). No rotation, no distortion.
   * Then cross-correlate each control's patch against the console-verified texture (`tools/photo_fit.py` `match_offsets`), and refit the scale and offset to those displacements.
   * RMS displacement: 2.63 px after the landmark fit, 0.32 px after refinement (loading); 2.72 → 0.28 px (Customise Controls). Scale 0.189416 and 0.192228.
2. **Leaders.** Each leader runs from the game's fixed marker to its control, recomputed one by one. The new endpoint is Street12-NX's endpoint moved by that control's measured displacement in the candidate (≤ 0.7 px). The lines use the callouts' own style: colour (226, 178, 15), 2 px dashes, 4 on and 2 off, stopping at the control's rim. No leader passes over another control.

   | Callout | Marker | New endpoint | Leader length |
   |---|---|---|---|
   | Move Player (Manual) | (25.5, 170.0) | (85.34, 146.48) | 22.9 px |
   | Tactics (Manual, Advanced) | (93.5, 205.0) | (121.18, 181.21) | 21.1 px |
   | Through Pass / Rush GK (Manual, Advanced) | (353.5, 124.0) | (319.76, 131.12) | 13.1 px |
3. **View3 for Select Sides.** It uses Street12-NX's own rule: uniform fit into (5, 5, 124, 87), zoom 0.88, top-aligned. The empty place is View3's outline in the game's measured style.

**Supporting files:**

* `anchors.json`: control positions for every texture and master;
* `alignment_report.json`: per control, target, drawn position, error and correlation; plus the leader plans;
* `before_after_street12_vs_gemini_PRIVATE.png`: for each screen, Street12-NX's texture | the candidate | the candidate with Street12-NX's positions (yellow) and the candidate's (green). **It contains Street12-NX's restricted photos, so never publish it.**
* `preview_textures_candidates_only.png`.

### Templates and examples (`gemini-templates/`)

| File | What it is |
|---|---|
| `gemini_angled_diagram_2048x1024.png` | View4 placed uniformly in a 2:1 canvas, for loading cards and controls pages in other ports |
| `gemini_front_diagram_1536x1152.png` | View3 placed uniformly in a 4:3 canvas, for player-selection screens |
| `example_loading_screen_1280x720.png` | A loading card. Its eight callouts stop at the control rims, and none crosses another control (checked). Lob Pass is routed as an elbow above the face buttons, because the A–B gap (18 px) is narrower than a button. |
| `example_controller_settings_1280x720.png` | A controls page: action rows with Kenney glyphs, numbered markers on the controller, and an A Select / B Back footer |
| `example_select_sides_1280x720.png` | Four player places: two joined (View3 icon and colour bar), two empty (silhouette) |
| `anchors.json` | Control positions in each template, and the example card's callout paths |

The examples contain no game art. They carry the masters' own rights status, so they are restricted until the review.

### Reproducing

```sh
python examples/controller-diagram/make_gemini_street12_textures.py          # clean + textures + templates
python tools/validate_controller_assets.py --landmarks examples/controller-diagram/gemini_landmarks.json \
    --masters assets/controllers/candidates/gemini-cleaned \
    --textures assets/controllers/candidates/gemini-textures \
    --anchors assets/controllers/candidates/gemini-textures/anchors.json
```

The script stops if an original's SHA-256 has changed. Its output is deterministic: a second full run reproduced
every file byte for byte. The landmarks are in `examples/controller-diagram/gemini_landmarks.json`:

* View3 and View4: ±6 px, measured on zoomed grids;
* View1 and View2: ±12 px.

For View4, the texture alignment does not depend on the landmark precision, because the cross-correlation refinement
measures the controls directly.

### Adapting to a future port

1. **Choose the master by camera.** Use View4 for a diagram seen from the top edge, View3 for a front view, and View1 or View2 for a general angled picture.
2. **Measure the old texture's control positions** in its own pixels. Use the game's real texture, or a console-verified replacement.
3. **Fit by position.** Map the Switch's X onto the original pad's top button, and so on (`docs/controller-illustrations.md` §2). Use `diagram_fit.fit_uniform` or `photo_fit.py` `similarity-inside`, never an anisotropic fit.
4. If the old texture shows a similar controller, refine with `photo_fit.match_offsets`.
5. **Check every callout.** Each one either touches its control (within the port's tolerance) or gets a leader. Recompute each leader from its marker to the new position, and check that it crosses no other control.
6. **Validate** with `tools/validate_controller_assets.py`, then on the console in both handheld and docked modes.
7. **Keep provenance.** Record the source, generation inputs, licence and rights decision for every file used.

### Requiring the maintainer's approval

1. Rights review of View3 and View4, given their near-identity with Nintendo's photographs. Record the Gemini inputs and prompts.
2. Whether to keep the bright-white shoulder labels on View4, or have them regenerated or retouched to the genuine subtle grey.
3. The trademark decision: the logo and wordmark on all four masters.
4. Which textures, if any, may go into a **private** Street12-NX test build, for console verification (hardware item 24).
5. Moving any approved file out of the git-ignored `candidates/gemini-*` folders, with credits.

---

## Gemini images from public-domain references only: PREFERRED realistic candidates (2026-12-14)

**Status: preferred realistic controller candidates. Approved by the maintainer from a visual and technical development standpoint (2026-12-14). Public redistribution approval is pending a final rights review.** The images are private and git-ignored, and nothing in any port has been changed. The alternatives are kept and documented above: the Street12-NX photos (restricted), the previous Gemini images (restricted), the Evan-Amos photos and views, and the original vector diagram.

### Provenance

| Item | Record |
|---|---|
| Maker | The maintainer, with Google Gemini, in a **new conversation**, 2026-12-14. The guide generated nothing. It cleaned, measured, placed and validated the images. |
| References supplied, as stated by the maintainer | **Only Evan-Amos's public-domain photographs.** The maintainer states that the following were **not** supplied: the Street12-NX photographs (Nintendo product photography), the previous Gemini images and this guide's transformed candidates. |
| Generation prompt | **Summary, as stated by the maintainer:** create two independently generated photorealistic images, a symmetrical shoulder-facing instructional view and a straight-on front view, preserving the genuine Nintendo Switch Pro Controller's appearance, including its logo, materials, physical controls and proportions. The prompt **explicitly prohibited** reproducing Nintendo promotional photographs and using any other commercial product photograph as a reference. **Exact prompt (supplied by the maintainer): recorded verbatim under "Generation prompt (verbatim)", directly below this table.** |
| Reference images used | **Confirmed by the maintainer:** the original Evan-Amos photographs stored in `assets/controllers/candidates/commons-evan-amos/`. The folder holds exactly three original photographs (derived cutouts and previews excluded): `Nintendo-Switch-Pro-Controller-FL.jpg` (4500×3500, 3,138,535 B, SHA-1 `f9d00faeb7ff3fb7e84951ec1cc2e184c6f39fd5`, SHA-256 `8d9ee6499fb29c8887f0b6d6796d28acbb6149ed8b9fb08791e8aea9513e9d90`), `Nintendo-Switch-Pro-Controller-BR.jpg` (4500×3500, 3,023,663 B, SHA-1 `16c8bdce47065105539ca021a36f7ac14441a732`, SHA-256 `277e03ff77a176258d33bef5bafccbded4c25985b82d598b9b58e24aa3f1283e`) and `Nintendo-Switch-Pro-Controller-BR-2.jpg` (4500×3500, 2,879,639 B, SHA-1 `423b7e702a7163d1ad14ee2d8ef66de4a954a7eb`, SHA-256 `2f7a2641577000678b45e04938b9fda0f3c714e6b89b6c4129687e6e3f3df582`). Each SHA-1 matches the file Wikimedia Commons publishes. `Nintendo-Switch-Pro-Controller-FL-2.jpg`, listed below, is not in the folder and was not a reference. |
| Model, thinking level and date | **Confirmed by the maintainer (screenshot):** model **Gemini 4 Hydrogen (Everyday help)**; thinking level **High (Extra thorough)**. Generation date: **December 14, 2026**, in a completely new Gemini conversation. |
| Embedded metadata | None: no PNG text chunks, EXIF or C2PA. Google states that Gemini images carry an invisible SynthID watermark. It was not checked, and cleaning does not intentionally alter it. |
| Originals (untouched) | `gemini-public-domain-reference/View1.png` (2336×1752, SHA-256 `80e81a5c868f321e820cba7ad6ca104d7389d955b0184f03ab5c99270bdad0f0`) and `View2.png` (2336×1752, SHA-256 `6573b3431c3dbc8333a43444255a336eaad1d7be47a7d90cd95cf568a1b158a9`) |

#### Generation prompt (verbatim)

As supplied by the maintainer, unedited. The enclosing square brackets and the `\.png` escapes are part of the text as provided.

```text
[Create two independently generated, high-resolution, photorealistic Nintendo Switch Pro Controller images for an unofficial open-source controller integration guide.

Use only the attached Evan-Amos public-domain photographs as visual references for the controller's authentic physical appearance.

Do not reproduce existing Nintendo promotional photographs or use other product photographs as references.

Image 1: Shoulder-facing instructional view

Create a symmetrical, low-angle view of the controller suitable for instructional loading screens and controller settings.

- Position the camera centrally above the shoulder-button edge, looking toward the controller's face.
- Keep the controller perfectly horizontal, with no sideways rotation or diagonal tilt.
- All four shoulder buttons (ZL, L, R and ZR) must be clearly visible and correctly labelled.
- The USB-C port must be visible between the shoulder buttons.
- Both analogue sticks, D-pad, A/B/X/Y, Plus, Minus, Home and Capture buttons must remain visible.
- The grips should appear naturally shortened by the camera perspective.
- Use realistic perspective and foreshortening rather than artificially compressing the controller.

Image 2: Straight-on front view

Create a perfectly centred, symmetrical front-facing view of the same controller.

- Camera perpendicular to the controller's face.
- No sideways rotation, diagonal tilt or unnecessary perspective distortion.
- Both grips fully visible.
- Every face button, analogue stick and directional control clearly visible.
- Suitable for player-selection screens, controller settings and small controller icons.

Strict requirements for both images

- Preserve the genuine Nintendo Switch Pro Controller's exact physical design.
- Retain the authentic Nintendo Switch logo and wordmark as they appear on the controller.
- Preserve the correct shape, proportions, translucent black shell, textured grips, materials and button positions.
- All button labels must be accurate, readable and not mirrored.
- Use original, neutral studio lighting and independently composed camera perspectives.
- Do not stylize, redesign, stretch or distort the controller.
- Fully transparent RGBA backgrounds.
- No external shadows, stray background pixels, annotations, arrows or decorative elements.
- Output two separate high-resolution PNG images, preferably 4K.
- Maintain consistent materials, lighting and visual quality across both images.

Physical accuracy is more important than artistic interpretation.

These must be newly generated views based exclusively on the supplied public-domain photographic references, not recreations of existing commercial product photographs.

Name the outputs:

- Pro_Controller_Shoulder_View\.png
- Pro_Controller_Front_View\.png]
```

**Evan-Amos reference photographs.** All are on Wikimedia Commons, author Evan-Amos, dated 2017-06-19, with
**`{{PD-self}}`** declarations. The photographer released them into the public domain; where that is not legally
possible, the declaration grants anyone the right to use them for any purpose, without conditions.

| File | URL | SHA-1 (as published by Commons) |
|---|---|---|
| `Nintendo-Switch-Pro-Controller-FL.jpg` | https://commons.wikimedia.org/wiki/File:Nintendo-Switch-Pro-Controller-FL.jpg | `f9d00faeb7ff3fb7e84951ec1cc2e184c6f39fd5` |
| `Nintendo-Switch-Pro-Controller-FL-2.jpg` | https://commons.wikimedia.org/wiki/File:Nintendo-Switch-Pro-Controller-FL-2.jpg | `8c8df8f527d737fb9fa78a0ab3b6b7cb364f1cac` |
| `Nintendo-Switch-Pro-Controller-BR.jpg` | https://commons.wikimedia.org/wiki/File:Nintendo-Switch-Pro-Controller-BR.jpg | `16c8bdce47065105539ca021a36f7ac14441a732` |
| `Nintendo-Switch-Pro-Controller-BR-2.jpg` | https://commons.wikimedia.org/wiki/File:Nintendo-Switch-Pro-Controller-BR-2.jpg | `423b7e702a7163d1ad14ee2d8ef66de4a954a7eb` |

### How this differs from the previous Gemini images

The previous View3 and View4 reproduced the Nintendo product photographs almost pixel for pixel. These images were
generated, per the maintainer, **without** the Nintendo photographs as input. The measurements below agree with that
at the level of pixel detail, with one caveat for the front view. They are evidence, **not a legal test**, and they
cannot prove what a model learned in training.

### Similarity measurements (`tools/image_similarity.py`, `examples/controller-diagram/compare_provenance.py`)

Both images are cropped to their visible box and scaled uniformly to the same width. The measures:

* **IoU**: silhouette overlap;
* **grey / edge NCC**: luminance and gradient correlation where both are opaque;
* **dHash**: Hamming distance of 64-bit difference hashes; 0 means alike at thumbnail scale, about 32 unrelated;
* **layout**: control-layout RMS after the best similarity transform, in % of the left-stick-to-A span.

| New image | Compared with | IoU | Grey NCC | Edge NCC | dHash | Layout % |
|---|---|---|---|---|---|---|
| View1 (shoulder) | Evan-Amos BR, rotated 180° | 0.821 | 0.295 | 0.024 | 26 | 2.76 |
| View1 | Evan-Amos FL | 0.613 | −0.309 | −0.007 | 21 | – |
| View1 | **Street12-NX angled photo (Nintendo)** | 0.960 | **0.022** | **0.027** | 14 | 3.06 |
| View1 | Previous Gemini View4 | 0.961 | 0.025 | 0.022 | 13 | 2.98 |
| View1 | Previous Gemini View1 | 0.703 | 0.161 | −0.003 | 19 | 2.70 |
| View2 (front) | Evan-Amos BR re-projected to front (this guide) | 0.844 | 0.354 | 0.012 | 23 | 1.32 |
| View2 | Evan-Amos FL | 0.744 | −0.326 | 0.001 | 23 | – |
| View2 | **Street12-NX front photo (Nintendo)** | 0.958 | **0.815** | **0.252** | **3** | 0.73 |
| View2 | Previous Gemini View3 | 0.967 | 0.794 | 0.234 | 4 | 3.90 |
| View2 | Previous Gemini View2 | 0.749 | −0.308 | −0.007 | 23 | 3.26 |

Calibration pairs, to read the numbers against:

| Pair | IoU | Grey NCC | Edge NCC | dHash | Layout % |
|---|---|---|---|---|---|
| Known near-replica: previous Gemini View4 vs Street12-NX angled photo | 0.991 | 0.937 | 0.749 | 1 | 1.65 |
| Known near-replica: previous Gemini View3 vs Street12-NX front photo | 0.991 | 0.984 | 0.867 | 1 | 0.91 |
| Independent photographers, same product and angle: Evan-Amos BR vs Street12-NX angled | 0.812 | −0.031 | 0.017 | 18 | 3.67 |
| Independent photographers, front: Evan-Amos re-projected front vs Street12-NX front | 0.843 | 0.319 | 0.019 | 24 | 1.72 |

**Reading:**

* **View1 (shoulder-facing)** resembles Nintendo's angled photo only in silhouette (same product, same kind of viewpoint). Its pixel detail is as unrelated as two independent photographs: edge NCC 0.027, against 0.017 for independent photographers and 0.749 for the known replica.
* **View2 (front-facing)** sits between the two calibration groups:
  * against Nintendo's front photo it scores grey NCC 0.815, edge NCC 0.252, dHash 3 and layout 0.73 %;
  * the known replica scored 0.984, 0.867, 1 and 0.91 %;
  * independent photos scored 0.319, 0.019, 24 and 1.72 %.

  A straight-on studio view of the same product naturally shares geometry and lighting. The control layout is fixed by the product, so the layout figure is expected. But the shading and thumbnail-scale similarity are higher than for independent photos. Nintendo's official front image is widely published, and a model can reproduce familiar images without being given them. **Flag View2 for the rights reviewer.** It is clearly not a near-replica at edge level (0.25 against 0.87), but it is closer to Nintendo's photo than an independent photograph would be.

### Copyright, trademark and design considerations (not legal advice)

* **No guarantee from AI generation.** Generating an image with AI does not by itself grant redistribution rights, and these measurements are not a legal test.
* **Copyright in the output.** Purely AI-generated imagery may not be protected by copyright in some jurisdictions, including under current US Copyright Office guidance, so the maker may not be able to license it. Gemini's terms of service and Google's generative-AI prohibited-use policy govern its use. Check the current versions before release.
* **References.** Using only public-domain photos removes the specific risk that came from supplying Nintendo's photographs. It does not settle what the model learned in training (see View2 above).
* **Trademarks.** The Nintendo Switch logo and the NINTENDO/SWITCH wordmark are kept as requested. They are Nintendo's trademarks. The intended use is nominative: depicting the genuine controller so players can identify its buttons, not implying affiliation or endorsement. Pair every public use with the disclaimer (see the main README).
* **Design rights.** The controller's shape is Nintendo's industrial design. Depicting the product for instructional identification is the intended purpose; the maintainer should confirm this for the target jurisdictions.
* **Watermarks.** Do not remove or obscure any provenance marking the service applies, visible or invisible.

### Image quality and physical accuracy

* **Resolution.** 2336×1752 each. They are photorealistic, with crisp lettering, and nothing was regenerated, stretched or redesigned.
* **View1 (shoulder-facing).** It matches Street12-NX's loading-screen camera: top edge toward the viewer, with the sync button, USB-C port and LED.
  * Shoulder labels: **ZL above L on the left and ZR above R on the right**, small and subtle, as on the genuine controller (checked against Evan-Amos `BR`). They are rendered dark and embossed-looking, whereas the real labels are light-grey prints. This is much closer to the genuine look than the previous View4's large white letters.
  * Face: X top, Y left, A right, B bottom. − left of +. Home is a house icon with a lit ring, as in Evan-Amos's photos. Capture is a rounded square.
  * Logo and wordmark read correctly, so the image is not mirrored.
* **View2 (front-facing).** Same checks. Face buttons, ±, Home, Capture, logo and wordmark are correct and not mirrored. The sticks and D-pad are where the genuine controller has them.
* **Automated orientation check.** Ten landmark relations pass for both masters and all textures.

### Cleaning (`tools/clean_alpha.py`; cleaned masters in `gemini-pd-cleaned/`)

| Master | Problems in the original | Removed / changed | Opaque pixels unchanged | Cleaned SHA-256 |
|---|---|---|---|---|
| View1 | 26,205 components, 45,941 px of alpha noise, edge halo +16.0 | 8 islands (13 px), 49,744 px snapped, 23,037 edge px recoloured | 99.83 % | `e429af1604b614b46652a6ecd7560de7c67bf29f355df36715caba11f9abaeab` |
| View2 | 15,050 components, 23,377 px of alpha noise, edge halo +12.2 | 6 islands (6 px), 25,209 px snapped, 19,318 edge px recoloured | 99.70 % | `e80cc79926ed98371637ff548b068e31a0bbe96c5fcf0d1aff2fe9ce5c4d3563` |

After cleaning: one component each, no alpha noise, no pinholes, halo +0.2 and +0.3.

### Landmarks

`examples/controller-diagram/gemini_pd_landmarks.json` holds the control centres in master pixels, to ±6 px:

* View1: 17 controls, including ZL/L/ZR/R and the D-pad's left arrow;
* View2: 14 controls (L and R are approximate).

They were cross-checked by correlating appearance against Street12-NX's textures. The two methods agree to within
about 1–4 px (for example A 4.45 against 4.17 px, X 6.73 against 7.33 px).

### Street12-NX texture candidates (`gemini-pd-textures/`)

**Placement.** One uniform scale and offset is fitted to Street12-NX's control positions by landmarks
(`tools/diagram_fit.py`), kept inside Street12-NX's region with a 2 px margin. The image was **not** forced onto the
Nintendo photo's geometry: no distortion, and no cross-correlation refinement against Street12-NX's textures. The
target positions are numbers only, in `examples/controller-diagram/street12_targets.json`.

**Callouts, checked one by one:**

1. **Street12-NX's three known leaders** (Move Player, Tactics, Through Pass / Rush GK) are recomputed. Each endpoint moves by its control's displacement.
2. **Every callout that touched its control on Street12-NX** must still land on that control's surface in the new image. Its end point is mapped back into the master and checked three ways: it lies on the controller, the nearest control is the intended one, and the margin to the next control is at least 1.5×. Otherwise it would get its own leader. **All of them pass, so no extra leaders were needed.** On the shoulders the label centres moved 9–16 px, but the old callout points still fall on the ZL/ZR trigger and L/R bumper surfaces (checked visually as well).

| File | Screen | Size | Visible box (Street12-NX's) | Control offsets vs Street12-NX | Callouts | DXT5 PSNR (colour / alpha) |
|---|---|---|---|---|---|---|
| `loading_screen_c5c5aa5b2918104c` | Instructional loading screens | 512×256 | (2, 26, 406, 254) ((1, 10, 406, 230)) | face 2.4–6.7 px, sticks/D-pad 5.4–8.2, shoulders 8.9–15.6 | ZL, ZR, L, R, Y, A and B land on their controls (margins 1.7–15.7×) | 39.7 / 50.9 dB |
| `advanced_cards_c5c5aa5b2918104c.advanced` | Advanced cards | 512×256 | same | same | + Tactics → (119.6, 186.1), Through Pass / Rush GK → (317.3, 125.0) | 39.6 / 50.9 |
| `in_game_manual_c5c5aa5b2918104c.manual` | In-Game Manual | 512×256 | same | same | + Move Player → (82.0, 140.4), Tactics, Through Pass / Rush GK | 39.6 / 50.9 |
| `customise_controls_91c12ac7ab9c27f8` | Customise Controls | 512×256 | (2, 23, 412, 254) ((2, 6, 413, 229)) | face 2.7–6.9 px | A, B, X and Y land on their buttons (margins 4.9–8.6×) | 39.8 / 50.7 |
| `select_sides_icon_475c92245ee8ea73` | Select Sides icon | 256×128 | (14, 5, 115, 77) ((12, 5, 116, 77)) | n/a (Street12-NX's box rule) | none | 36.7 / 52.9 |
| `select_sides_empty_9d297de2f1e68c6e` | Select Sides empty place | 128×64 | (6, 0, 128, 57) (identical) | n/a | none | 39.7 / 46.0 |

The leaders are 14.8–22.4 px long, and none crosses another control.

**Differences from Street12-NX's look:**

* The new View1 shows more of the grips, so the controller sits lower (top 26 against 10). Its shoulder labels are subtle and barely legible at 512×256, whereas Street12-NX's photo had bold labels. The game's own callout labels name the actions, so this is a legibility trade-off for authenticity. Check it on the console.
* The Select Sides icon sits 2 px narrower on the left; the rule is the same.

**Formats.** Each texture comes as:

* `.png`: the master;
* `.dds`: uncompressed A8R8G8B8;
* `.dxt5.dds`: **DXT5, the format Street12-NX's loader expects.** This is `tools/dxt5.py`: one mip level, header flags 0x81007, and exactly the same byte length as Street12-NX's own replacement files (131,200 / 32,896 / 8,320 B). Pillow decodes them identically to the guide's decoder (±1). Visible colour decodes at 36.7–39.8 dB PSNR, and the yellow leaders keep their hue.

**Previews:**

* `before_after_street12_vs_gemini_pd_PRIVATE.png`: Street12-NX's texture | candidate | candidate with Street12-NX's positions (yellow) and the candidate's (green). It contains restricted photos.
* `compare_candidates_PRIVATE.png`: Evan-Amos views, previous Gemini and new Gemini, in each screen's layout. It contains the restricted previous Gemini images.

**Other outputs:** `alignment_report.{json,md}`, `anchors.json`, `provenance_similarity.{json,md}`.

### Templates and examples (`gemini-pd-templates/`)

* `gemini_pd_angled_diagram_2048x1024.png` and `gemini_pd_front_diagram_1536x1152.png`, with anchors;
* `example_loading_screen_1280x720.png`: eight callouts, none crossing a control. Lob Pass's elbow row was found automatically for this geometry;
* `example_controller_settings_1280x720.png`;
* `example_select_sides_1280x720.png`.

### Reproducing

```sh
python examples/controller-diagram/make_gemini_pd_textures.py      # clean, textures (PNG/DDS/DXT5), templates, previews
python examples/controller-diagram/compare_provenance.py           # similarity tables
python tools/validate_controller_assets.py --landmarks examples/controller-diagram/gemini_pd_landmarks.json \
    --masters assets/controllers/candidates/gemini-pd-cleaned --textures assets/controllers/candidates/gemini-pd-textures \
    --anchors assets/controllers/candidates/gemini-pd-textures/anchors.json
```

The script refuses to run if an original's SHA-256 has changed. A second full run reproduced every output byte for
byte.

### Requiring the maintainer's approval

1. **Provenance record: complete.** The exact prompt is recorded verbatim; the model, thinking level, date and reference filenames are confirmed by the maintainer (2026-12-14).
2. **Final rights approval.** Note especially View2's intermediate similarity to Nintendo's front photo, and the trademark and design considerations.
3. **A private Street12-NX test build** with the `.dxt5.dds` candidates (hardware item 24). **On hold by the maintainer's decision (2026-12-14):** do not modify Street12-NX or prepare a test build yet. When it is approved, check the legibility of the subtle shoulder labels, and that every callout and recomputed leader lands correctly, on the console.
4. Moving approved files out of the git-ignored `candidates/gemini-pd-*` folders, with the credit lines in `CREDITS.md`.
