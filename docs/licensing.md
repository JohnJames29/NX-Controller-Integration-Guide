# Licensing, provenance and private material

Status: 0.6.0, public pre-release. This document has **not been legally reviewed** and is not legal advice: it records
the maintainer's licensing decisions and the provenance of each part. Have a qualified person review it before relying
on it, and before 1.0.

## Licence

| Part | Licence | Reason |
|---|---|---|
| Code and tools (`include/`, `switch/`, `examples/`, `tools/`, `tests/`) | **BSD-3-Clause** | Matches the licence of the Switch layer that the main reference (Street12-NX's ReXGlue SDK layer) uses for reusable Switch code. It is compatible with GPL ports (they can include it) and with permissive ones. Nothing GPL-only was copied, so no copyleft is inherited. |
| Docs, templates, previews | **CC BY 4.0** | Reusable with attribution |
| `AI-PROMPT.md` | **CC0 1.0** | Pasted into AI assistants and adapted per port; no attribution friction |
| `assets/kenney/` | **CC0** (Kenney) | Kenney's `License.txt` is included |
| `assets/controllers/candidates/commons-evan-amos/`, `generated/` | **Public domain** (`{{PD-self}}`, Evan-Amos) | Photographer's copyright waived; the Nintendo logo and wordmark shown are not licensed. In the Public Candidate. |
| `assets/controllers/pro-controller-angled/` | **CC0 1.0** (maintainer's rights, if any) | Approved Gemini View1, from public-domain photos only; Nintendo logo and wordmark painted out, design still Nintendo's |
| `assets/controllers/candidates/gemini-*` | **None yet. Private** | Unapproved, pending a rights review; never in a public package |
| `assets/controllers/street12/` | **None. Restricted** | Nintendo product photography; see below |

### Inherited obligations checked

* **Street12-NX.** `sdk/` is BSD-3-Clause, and its Switch layer is explicitly reusable. `app/`, `tools/` and `docs/` are GPL-3.0. nxci reimplements behaviour (rules, tables, constants that are facts about the hardware) and copies no GPL code. If a port copies Street12-NX's GPL tools (e.g. `street12_make_glyphs.py`), that port must follow GPL-3.0.
* **WOTW-NX.** It has no project-wide licence (`LICENSE_STATUS.md`: "does not invent one"). Only documented behaviour was used.
* **libnx.** ISC. Its notice is required in binaries that link it; the test NRO links it.
* **Sideways Joy-Con tables.** These are facts about the hardware, identical in SDL (zlib) and both ports.

## What the public repository must not contain

* Game executables, ROMs or ISOs, game data, original textures, fonts, audio, video or screenshots of game art.
* Nintendo logos, product photographs or box art.
* Private credentials, personal paths or console identifiers. The logs from the reference ports contain local paths; quote values, not paths.

Templates and documentation describe the original screens by measurements (sizes, boxes, hashes) and by original
drawings. They never include the original art.

## Restricted reference material

`assets/controllers/street12/` (git-ignored) holds:

* the Pro Controller photographs used by Street12-NX;
* their raw source image;
* lossless cutouts;
* the compiled textures that contain them.

The rights could not be established, and the photographs show Nintendo trademarks. The full inventory, hashes and
assessment are in `assets/controllers/README.md`. Before any public release:

1. Run `git check-ignore assets/controllers/street12/pro_controller_approved.jpg`. It must print the path.
2. Search the history: `git log --all -- assets/controllers/street12` must be empty.
3. Use the angled Pro Controller (`assets/controllers/pro-controller-angled/`), an Evan-Amos view or Kenney's CC0 icon in public ports.

`assets/controllers/candidates/` holds candidate replacements. Each has its own status:

* **Evan-Amos photographs and the views made from them** (`commons-evan-amos/`, `generated/`): the photos are public domain, and these folders ship in the **Public Candidate** package. The Nintendo logo and wordmark on the controller are trademarks. Files marked `_PRIVATE` are excluded. The eight full-resolution files ship separately in the Photo-Masters release asset, under the same terms, and stay out of git ([asset-distribution.md](asset-distribution.md)).
* **The maintainer's Gemini-generated images** (`gemini-*`, git-ignored): restricted pending a rights review.
  * View3 and View4 closely reproduce Nintendo's product photographs (silhouette IoU ≥ 0.98, greyscale correlation ≥ 0.99), so they may be derivative of them.
  * Purely AI-generated imagery may not be protected by copyright, so it may not be licensable by its maker.
  * The service's terms apply.

  AI generation does not resolve copyright, trademark or design rights.

Before publishing any Gemini candidate:

1. record its provenance (source, prompts and inputs, licence);
2. get the maintainer's written approval;
3. move it out of the git-ignored `gemini-*` folders with its credit line.

Before any public release, also check that `git check-ignore assets/controllers/candidates/gemini-pd-cleaned/View1_clean.png`
prints the path, and that the Public Candidate's audit in `dist/make_packages.py` passes (it rejects `street12/`,
`candidates/gemini*`, `private/` and `_PRIVATE` paths).

## Disclaimer for ports and for this guide

Include this, or an equivalent, wherever a controller picture or the Nintendo name appears:

> This is an independent, unofficial project. It is not affiliated with, sponsored by or endorsed by Nintendo.
> Nintendo, Nintendo Switch, the Nintendo Switch logo and Pro Controller are trademarks of Nintendo. Controller
> pictures identify the genuine product's buttons for instructional purposes only.

Preferred realistic candidates (`assets/controllers/candidates/gemini-pd-*`):

* they were generated with Google Gemini from Evan-Amos's public-domain photographs only;
* they are pending the maintainer's rights approval, except View1, approved on 2026-12-25 and published as `assets/controllers/pro-controller-angled/pro_controller_angled.png` (the README's Basic Offence card);
* similarity measurements against Nintendo's photographs are recorded in `assets/controllers/README.md`. They are not a legal test, and the front view (View2) is flagged for review;
* AI generation does not by itself guarantee redistribution rights.

## Recommended credit line for ports that use nxci

> Controller integration based on the NX Controller Integration Guide (BSD-3-Clause). Button prompts by Kenney
> (CC0). Nintendo Switch is a trademark of Nintendo; this port is not affiliated with Nintendo.
