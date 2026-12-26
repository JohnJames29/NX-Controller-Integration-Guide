# Controller illustrations

Status: draft.

## 1. What to use

| Source | Redistributable | Use for |
|---|---|---|
| `assets/controllers/pro-controller-angled/pro_controller_angled.png` (angled, shoulder-facing; Nintendo logo painted out; anchors JSON) | Yes (CC0 for the maintainer's rights) | Public ports whose original picture is tilted: loading cards, controls pages |
| `assets/kenney/nintendo-switch/*/controller_switch_pro` (CC0 silhouette) | Yes | Small icons: Select Side, player slots |

**Match the original's angle.** Pick the picture whose view matches the controller picture the original game shows:
the angled Pro Controller for a tilted, shoulder-facing original, an Evan-Amos front view for a front-facing one.
| Your own redraw in the game's art style | Yes, if it is yours | Best visual match |
| `assets/controllers/street12/` (Nintendo product photos used by Street12-NX) | **No** | Private builds only. See `assets/controllers/README.md`. |
| `assets/controllers/candidates/gemini-pd-*` (Gemini, generated from Evan-Amos's public-domain photos only; shoulder-facing View1, front View2) | View1: **approved** (2026-12-25), published logo-free as `pro-controller-angled/`. View2 and the rest: **private**, View2 flagged for similarity (README) | All six Street12-NX textures are ready as PNG, DDS and DXT5 (§1c) |
| `assets/controllers/candidates/gemini-generated/` and other first-set `gemini-*` folders | **No (restricted).** View3 and View4 closely reproduce the Nintendo photos above. | Alternative only (§1b) |
| `assets/controllers/candidates/commons-evan-amos/`, `…/generated/` (public-domain photos and views made from them) | Photo: yes (public domain), in the Public Candidate package. Logo: a trademark question | Public ports whose original picture is front-facing (MVP Baseball 2005 NX used these) (§1a) |

Never use Nintendo logos, product photography or box art in a public port without permission.

## 1b. AI-generated controller images

The maintainer generated four photorealistic Pro Controller images with Google Gemini
([../assets/controllers/README.md](../assets/controllers/README.md), "Gemini-generated controller images"). Lessons
from preparing them:

1. **Keep the generated originals untouched.** Record their SHA-256 values, and write cleaned copies elsewhere. The processing script refuses to run if an original has changed.
2. **Expect background-removal debris.** The originals carried thousands of near-invisible alpha specks, pinholes and a 1 px light halo. Clean them with `tools/clean_alpha.py`, which keeps the geometry and leaves 99.6 % or more of opaque pixels untouched. Then check with `tools/validate_controller_assets.py`.
3. **Verify every label against a genuine photo.** View4's ZL/L/ZR/R placement is correct, but the labels are larger and whiter than the real, subtle grey prints. AI images can drift in details like these, so check letters, icons and button order at full resolution.
4. **Check orientation automatically.** Landmark relations (A right of Y, X above B, ZL above L, − left of +) catch mirrored or flipped images.
5. **Measure similarity to the references.** View3 and View4 match the Nintendo product photos almost exactly (silhouette IoU ≥ 0.98, greyscale correlation ≥ 0.99). A close match makes a drop-in replacement easy: every control lands within 0.8 px of the console-verified positions. It also means the images may inherit the photos' rights. **AI generation does not clear copyright, trademark or design rights.** Record the prompts and inputs, and get a rights decision before publishing. Treat an AI render that closely resembles an official product photo as that photo: private builds only until its rights are reviewed.
6. **Place by measurement, never by distortion.** Use a uniform fit to the old texture's control positions, then a cross-correlation refinement (`photo_fit.match_offsets`). Recompute each leader line individually from the game's fixed markers.

## 1c. The preferred set: Gemini from public-domain references only

The maintainer regenerated the shoulder-facing and front views in a new Gemini conversation, supplying only Evan-Amos's
public-domain photographs ([../assets/controllers/README.md](../assets/controllers/README.md), "Gemini images from
public-domain references only"). What changed in the method:

1. **Do not refine against the old photo's geometry.** When the new image is meant to be independent of the old texture's photograph, use the landmark fit alone (`diagram_fit.fit_uniform` + `constrain_inside`). Cross-correlation against the old texture serves only as an independent check of the landmarks.
2. **Judge each callout by where it lands, not by label distance.** Map the callout's end point back into the master. It must fall on the controller, the nearest control must be the intended one, and the margin to the next control must be at least 1.5×. Big controls such as the shoulder buttons tolerate label offsets of 15 px; small ones do not. Add a leader only for a callout that fails, and recompute the known leaders to the new control positions.
3. **Measure provenance with calibration pairs.** Use `tools/image_similarity.py` (silhouette IoU, grey and edge correlation, dHash, layout RMS), and compare every figure with a known replica and with two independent photographs of the same product. Edge correlation separated them best here: 0.75–0.87 for replicas, 0.02 for independent photos.
4. **Ship the format the loader expects.** `tools/dxt5.py` writes DXT5 DDS files with the same layout as the port's own replacements (see [texture-replacement.md](texture-replacement.md)).

## 1a. Authentic photographs under an open licence

When the port must show the **genuine** controller (its exact shape, colours, labels and logo) rather than a drawing,
the only acceptable sources are photographs or models whose author licenses them for modification and
redistribution. The 2026-12-14 search ([../assets/controllers/README.md](../assets/controllers/README.md),
"Openly licensed replacement candidates") found:

* **Angled view: available.** Evan-Amos's `Nintendo-Switch-Pro-Controller-FL.jpg` on Wikimedia Commons (4500×3500, public domain by the photographer, white seamless background). A transparent cutout is prepared. It shows the face from above, so ZL and ZR are not visible; the same series' rear photo can serve as a shoulder inset.
* **Front view: not available** under any open licence at usable quality. Photograph a genuine controller and release the photo as CC0 (the README gives a shooting specification), or ask the angled photo's author.
* **3D models:** none combines accuracy with a verifiable licence. One realistic Sketchfab model is marked CC BY, but its anonymous uploader's right to license it cannot be confirmed.

Two limits apply even to a public-domain photograph:

* It frees the **photo**, not Nintendo's **trademarks** (the logo and wordmark on the faceplate) or any design rights. Record that in the port's credits, and let the maintainer decide whether to keep the logo.
* It must still be fitted to the original's callouts by the method in §2. A photo with different proportions can fill less of the box than the picture it replaces.

Make cutouts losslessly from the full-resolution original (`tools/cutout_white.py` for white backgrounds). Downscale to
the texture once, with premultiplied alpha.

### Generating per-screen views from an open photo

`tools/photo_fit.py` fits a photo into a replacement texture by its control landmarks: A, B, the sticks, and so on,
mapped onto the controls of the texture being replaced. It renders in a single premultiplied, supersampled resampling.
`examples/controller-diagram/make_street12_candidate_views.py` uses it to build candidate views for Street12-NX's
loading screens, Customise Controls and Select Sides from Evan-Amos's photos. The inventory and results are in
[../assets/controllers/README.md](../assets/controllers/README.md), "Generated Street12-NX screen views". Lessons:

1. **Pick the source photo by camera position**, not by how the file is named. Evan-Amos's "BR" photo, rotated 180°, is the same family of view as Street12-NX's loading-screen photo: top edge toward the camera, logo upright.
2. **Keep angled views undistorted** (`similarity` or `similarity-inside`). A different camera elevation changes the spacing between controls; Street12-NX's lower camera has about 30 % less vertical spacing. No 2D warp fixes that without squashing the controller. Re-route the callouts with leaders instead (§2 step 6).
3. **A homography is acceptable for small front views.** Re-projecting the faceplate onto a straight-on layout keeps the buttons, logo and lettering geometrically right. Raised parts (stick caps, the top edge, the grips) are slightly off, which is invisible at icon size.
4. **Publish the control anchors** (`anchors.json`) with each generated view, so arrows and labels can be placed without re-measuring.
5. **Report residuals against the old texture's control positions** (`fit_report.md`). That turns "matches the original layout" into a number that can be checked.

## 2. Replace without stretching

The replacement must match the original diagram in:

* displayed size and position;
* aspect ratio and visual proportions;
* **where each control sits relative to the original callouts.**

A Pro Controller and an Xbox 360 pad have different proportions. Stretching the Switch picture to the Xbox picture's
box distorts it, and it still does not put every button under its arrow.

**The method (Street12-NX's DIAGRAM_FIT, generalised in `tools/diagram_fit.py`):**

1. Dump the original diagram texture and note its canvas size. For Street12-NX this was 512×256, with the pad at (11,7)–(382,228).
2. Measure each original control's centre in texture pixels. Do this **by position**:
   * the Switch's X goes where the Xbox Y was (top);
   * A where B was (right), B where A was (bottom), Y where X was (left);
   * ZL on LT, L on LB, and so on;
   * − and + on Back and Start, at low weight, because they sit higher on the Switch.
3. List the same controls' centres in your new picture (for the angled photo, `assets/controllers/pro-controller-angled/anchors.json`).
4. Fit **one uniform scale and one offset** by weighted least squares, keeping the picture inside the canvas:
   ```sh
   python tools/diagram_fit.py spec.json --render replace/<hash>.png --report fit.md
   ```
5. Read the callout table. Each original callout (the marker the game draws, plus its reach) is either `ok` or `NEEDS LEADER or variant`.
6. For callouts out of reach, do **not** rescale the whole controller (the original brief: "Correct the Manual Lob Pass callout independently rather than resizing the entire controller"). Use one of these:
   * draw a leader line in the callout's own style into the texture (Street12-NX's `leaders()`: 2 px dashes, 4 on and 2 off, the callouts' measured colour, drawn at the texture's own size so DXT blocks keep them);
   * use a context variant of the texture when one screen needs leaders another does not (Street12-NX's `.manual.dds` and `.advanced.dds`, see [instructional-loading-screens.md](instructional-loading-screens.md)).
7. Refine per screen when one copy of the diagram is only used with one set of callouts. Street12-NX's `CUSTOMISE_FIT` puts all four face-button markers within 4.5 px of 17.5 px from their buttons; the shared fit was 8.9 px off for Through Pass.

## 3. Where diagrams appear

| Place | Typical asset | Notes |
|---|---|---|
| Controller settings | The game's own copy of the diagram | Often a separate texture from the loading-card copy (Street12-NX: `91c12ac7…` vs `c5c5aa5b…`) |
| Tutorials | Diagram plus text | Text usually lives in string tables (see [texture-replacement.md](texture-replacement.md)) |
| Loading screens | Diagram with fixed callouts | See [instructional-loading-screens.md](instructional-loading-screens.md) |
| Gameplay instructions / manual | The same texture, with more callouts | Variant textures |
| Multiplayer setup | Small icons and silhouettes | Street12-NX: the 256×128 player icon and the 128×64 empty-slot silhouette, both from the front view |

Keep different views where the original had them. A front view for icons and an angled view showing the shoulder
buttons for diagrams with trigger callouts is what Street12-NX used.

## 4. Quality rules

* Resample with premultiplied alpha (both tools do), and never upscale a bitmap beyond about 2× its native resolution. Use vector art instead.
* Scale large photos down first (for example to about 512 px on the long side, or twice the target size) before any image step written in pure Python. A standard-library PNG reader is very slow on 3,000 px photos; Pillow or the OS image APIs are fine for that one step.
* Match the original's alpha treatment: hard cut-out, soft shadow, or baked background.
* Check readability at 720p handheld. Button letters on a small diagram should still be legible. If they are not, enlarge the face buttons in the drawing (not in a stretch) or rely on the callout labels.
