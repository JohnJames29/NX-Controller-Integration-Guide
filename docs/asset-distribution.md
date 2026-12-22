# Asset distribution and repository size

Status: **decided (maintainer, 2026-12-23): option C, a separate release asset pack**, first shipped with
0.2.1-draft. Nothing was deleted. The frozen 0.2.0-draft packages are unchanged.

## The split

| Package (`dist/`) | Holds | Who needs it |
|---|---|---|
| `NX-Controller-Guide-v0.2.1-draft-Public-Candidate.zip` | Everything openly licensed **except** the eight files below, including the six ready-to-use views, anchors and reports | Every port |
| `NX-Controller-Guide-v0.2.1-draft-Photo-Masters.zip` | **Only** the eight full-resolution files below (40.9 MB), with `PACKAGE-photo-masters.md` and `MANIFEST-photo-masters.sha256` | Only to regenerate controller views |
| `NX-Controller-Guide-v0.2.1-draft-Private.zip` | Everything, the eight files included | The maintainer and private port work |

In git, `.gitignore` keeps the eight files out of history; everything else in `candidates/commons-evan-amos/` and
`candidates/generated/` may be committed.

**Installing the pack.** Both zips use the same top folder (`NX-Controller-Guide-v0.2.1-draft/`) and repository
paths. Extract the Photo-Masters zip in the same place as the Public Candidate zip and the files land where the
scripts expect them; the pack's own note and manifest have distinct names, so nothing is overwritten. In a git
checkout, copy the pack's `assets/` folder over the checkout's `assets/`. Verify with
`sha256sum -c MANIFEST-photo-masters.sha256` from the package root.

## The eight files

| File (under `assets/controllers/candidates/`) | Bytes | What it is | Regenerable from |
|---|---|---|---|
| `commons-evan-amos/Nintendo-Switch-Pro-Controller-FL.jpg` | 3,138,535 | Evan-Amos original (Commons, PD) | — (the source) |
| `commons-evan-amos/Nintendo-Switch-Pro-Controller-BR.jpg` | 3,023,663 | Evan-Amos original | — |
| `commons-evan-amos/Nintendo-Switch-Pro-Controller-BR-2.jpg` | 2,879,639 | Evan-Amos original | — |
| `commons-evan-amos/pro_controller_angled_cutout.png` | 6,882,716 | 4500×3500 cutout | FL.jpg + `tools/cutout_white.py --thresh 250 --band 2` |
| `commons-evan-amos/pro_controller_br_cutout.png` | 6,468,551 | 4500×3500 cutout | BR.jpg + `cutout_white.py` |
| `commons-evan-amos/pro_controller_rear_cutout.png` | 6,265,317 | 4500×3500 cutout | BR-2.jpg + `cutout_white.py` |
| `generated/pro_controller_angled_top_edge_master.png` | 6,359,162 | Levelled master | br_cutout + `make_street12_candidate_views.py` |
| `generated/pro_controller_front_rectified_master.png` | 5,839,734 | Re-projected master | br_cutout + `make_street12_candidate_views.py` |
| **Total** | **40,857,317** | 92.3 % of the 0.2.0-draft Public Candidate (44,251,267 bytes uncompressed) | |

The list lives in one place, `PHOTO_MASTERS` in `dist/make_packages.py`; keep it and `.gitignore` in step.

## What uses them

* `tools/*.py`: **none** (every tool takes paths as arguments). SVG templates: **none**.
* `examples/controller-diagram/make_street12_candidate_views.py` reads `pro_controller_br_cutout.png` and writes the two masters. Without the pack it stops and names the pack.
* `examples/controller-diagram/compare_provenance.py` reads the cutouts and the front master, and also private Gemini folders; without either it stops with the same pointer.
* `examples/controller-diagram/photo_views.example.json` names `pro_controller_br_cutout.png` as the photo input.
* Ports consume the small views, not the masters.

## Options that were considered

| Option | Why not chosen |
|---|---|
| A. Keep them in git | +40.9 MB in every clone, forever in history; each re-export adds more |
| B. Git LFS | Clones or archives without LFS get ~130-byte pointer files that Pillow cannot open; LFS bandwidth and storage are quota-limited on free GitHub plans; every fork inherits the dependency |
| D. Ship only the three JPEGs and regenerate the PNGs | Byte-identical regeneration of the cutouts has not been verified |
