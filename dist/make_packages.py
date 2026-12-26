# SPDX-License-Identifier: BSD-3-Clause
"""Build the v0.6.0 packages of the NX Controller Integration Guide (packaging only; nothing is published).

  NX-Controller-Guide-v0.6.0-Private.zip           everything needed for private port integration
  NX-Controller-Guide-v0.6.0-Public-Candidate.zip  openly licensed content only, subject to release approval
  NX-Controller-Guide-v0.6.0-Photo-Masters.zip     release asset pack: the eight full-resolution public-domain
                                                         photos and masters, kept out of git (docs/asset-distribution.md)

All are deterministic: sorted entries, fixed timestamps (STAMP) and DEFLATE level 9. Each carries a generated package
note and SHA-256 manifest. The Photo-Masters pack names them PACKAGE-photo-masters.md / MANIFEST-photo-masters.sha256
and shares the top folder, so it extracts straight over the Public Candidate. SHA256SUMS-<version>.txt lists the zips.
Earlier packages in dist/ (the frozen 0.2.0-draft, 0.2.1-draft) are never touched (different names).
Run: python dist/make_packages.py [--out DIR]   (default DIR: dist/; --out builds a check copy elsewhere)
"""
import fnmatch
import hashlib
import os
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DIST = os.path.join(ROOT, 'dist')
VERSION = '0.6.0'
DATE = '2026-12-26'
TOP = f'NX-Controller-Guide-v{VERSION}'
STAMP = (2026, 12, 26, 0, 0, 0)

# Never packaged: VCS, packages, build output, caches, and workspace-only notes (local paths, third-party archive).
COMMON_EXCLUDE = ['.git/*', 'dist/*', '*/__pycache__/*', '*.pyc', 'tests/host/out/*', 'tests/host/nxci_tests*',
                  'examples/controller-manager/build/*', '*.o', '*.d', '*.elf', '*.nacp', '*.map', 'private/*']
PRIVATE_KEEP_BUILT = ['examples/controller-manager/nxci-test.nro']  # the ready-to-test hardware harness
PUBLIC_OPEN_EXTRAS = ['assets/controllers/candidates/commons-evan-amos/*', 'assets/controllers/candidates/generated/*']
PUBLIC_EXCLUDE = ['*_PRIVATE*', '*.nro']
# The release asset pack: exactly these eight files (40.9 MB). Also git-ignored; the Private package keeps them too.
PHOTO_MASTERS = [
    'assets/controllers/candidates/commons-evan-amos/Nintendo-Switch-Pro-Controller-BR-2.jpg',
    'assets/controllers/candidates/commons-evan-amos/Nintendo-Switch-Pro-Controller-BR.jpg',
    'assets/controllers/candidates/commons-evan-amos/Nintendo-Switch-Pro-Controller-FL.jpg',
    'assets/controllers/candidates/commons-evan-amos/pro_controller_angled_cutout.png',
    'assets/controllers/candidates/commons-evan-amos/pro_controller_br_cutout.png',
    'assets/controllers/candidates/commons-evan-amos/pro_controller_rear_cutout.png',
    'assets/controllers/candidates/generated/pro_controller_angled_top_edge_master.png',
    'assets/controllers/candidates/generated/pro_controller_front_rectified_master.png',
]
# Text that must never appear in a public package: generic patterns here, personal terms in an untracked local file
# (dist/forbidden-text.local.txt, one per line, '#' for comments), so the blocklist itself publishes nothing personal.
FORBIDDEN_TEXT = ['C:\\Users\\', 'C:/Users/', '/c/Users/', '@gmail.com']
LOCAL_FORBIDDEN = os.path.join(ROOT, 'dist', 'forbidden-text.local.txt')
FORBIDDEN_PATHS = ['assets/controllers/street12/', 'assets/controllers/candidates/gemini', 'private/', '_PRIVATE']

STATUS = (f'Status: **{VERSION}** ({DATE}), a pre-1.0 development release. It supersedes 0.2.1-draft (2026-12-23); '
          'the changes are in `CHANGELOG.md`. It is **not hardware-validated** with real controllers.')


def all_files():
    out = []
    for d, dirs, files in os.walk(ROOT):
        dirs[:] = [x for x in dirs if x not in ('.git', 'dist')]
        for f in files:
            out.append(os.path.relpath(os.path.join(d, f), ROOT).replace(os.sep, '/'))
    return sorted(out)


def match(path, patterns):
    return any(fnmatch.fnmatch(path, p) for p in patterns)


def git_trackable():
    r = subprocess.run(['git', 'ls-files', '--others', '--cached', '--exclude-standard'], cwd=ROOT,
                       capture_output=True, text=True, check=True)
    return {p for p in r.stdout.splitlines() if p}


def sha(path):
    return hashlib.sha256(open(path, 'rb').read()).hexdigest()


def private_files():
    return [p for p in all_files() if not match(p, COMMON_EXCLUDE) or p in PRIVATE_KEEP_BUILT]


def public_files():
    tracked = git_trackable()
    files = [p for p in all_files() if (p in tracked or match(p, PUBLIC_OPEN_EXTRAS))
             and not match(p, COMMON_EXCLUDE) and not match(p, PUBLIC_EXCLUDE) and p not in PHOTO_MASTERS]
    return files


def master_files():
    missing = [p for p in PHOTO_MASTERS if not os.path.isfile(os.path.join(ROOT, p))]
    if missing:
        sys.exit(f'photo masters missing: {missing}')
    return list(PHOTO_MASTERS)


PACKAGE_PRIVATE = """# NX Controller Integration Guide v{v}: PRIVATE package

**PRIVATE. Do not publish or redistribute.** This package contains restricted and unapproved material. Public
release of any part needs the maintainer's explicit approval.

{status}

## What it contains ({n} files)

* the complete reusable framework: `include/nxci/` (platform independent, header-only) and `switch/` (libnx backend);
* `docs/`, starting with `docs/integration-checklist.md`, then `docs/getting-started.md`; `AI-PROMPT.md` (CC0);
* `examples/` and `tools/`, including `tools/dxt5.py` (the DXT5/BC3 encoder) and the asset tools;
* `tests/`;
* `references/` (reference-port studies, implementation review, hardware validation items);
* `examples/controller-manager/nxci-test.nro`: the prebuilt hardware test harness, rebuilt for {v} (devkitA64 16.1, libnx) with the audit fixes. It has never been run on hardware; do not ship it;
* controller illustrations, with their status recorded in `assets/controllers/README.md`:
  * `assets/controllers/pro-controller-angled/`: the approved angled Pro Controller (Gemini View1, logo painted out), CC0 for the maintainer's rights;
  * `assets/kenney/`: CC0;
  * `assets/controllers/candidates/gemini-public-domain-reference/`, `gemini-pd-cleaned/`, `gemini-pd-textures/` (PNG, DDS, DXT5) and `gemini-pd-templates/`: the **preferred realistic candidates**, Gemini images generated from Evan-Amos's public-domain photographs. Approved for development; **public redistribution pending a rights review**;
  * `assets/controllers/candidates/commons-evan-amos/`, `generated/`: public-domain photographs and views, **including** the eight full-resolution files that public users get from the separate Photo-Masters pack;
  * `assets/controllers/candidates/gemini-*` (first set): **restricted** alternative;
  * `assets/controllers/street12/`: **restricted** Nintendo product photographs, for private builds only;
* provenance records: `assets/controllers/README.md` (sources, licences, the verbatim Gemini prompt, model, references, similarity measurements), `CREDITS.md` and `docs/licensing.md`.

## Deliberately excluded

* `.git/`;
* build output (`tests/host/out/`, object files) and Python caches;
* `private/` (the maintainer's workspace notes, with local paths, and a downloaded third-party source archive). Its findings are already in `references/`.

## Using it without the original workspace

1. Read `README.md`, then `docs/integration-checklist.md`.
2. Run the PC checks:
   * `tests\\host\\build_msvc.bat` (Windows, VS 2022) or `sh tests/host/build.sh` (Linux, macOS, MSYS2, WSL), or just the tests:
     `c++ -std=c++17 -Wall -Wextra -Iinclude tests/host/test_main.cpp -o nxci_tests && ./nxci_tests`;
   * `python -m unittest discover -s tests/tools` (Pillow and NumPy). The asset-validation tests run, because the private assets are included.
3. Rebuild the candidate textures: `python examples/controller-diagram/make_gemini_pd_textures.py`. The script needs `assets/controllers/street12/` only for optional cross-checks and previews.
4. `MANIFEST.sha256` lists every file. Verify a copy with `sha256sum -c MANIFEST.sha256`, run from the package root.

Nothing here assumes a particular engine, input system or texture format. Street12-NX, WOTW-NX and Barnyard-NX are
worked examples only. Read each game's real texture format before encoding replacements.
"""

PACKAGE_PUBLIC = """# NX Controller Integration Guide v{v}: PUBLIC CANDIDATE package

**Release candidate. Not yet approved for publication.** Public release needs the maintainer's final approval.

{status}

> **Disclaimer.** An independent, unofficial community project, not affiliated with, sponsored by or endorsed by
> Nintendo. Nintendo, Nintendo Switch, the Nintendo Switch logo and Pro Controller are trademarks of Nintendo.
> Controller pictures identify the genuine product's buttons for instructional purposes only.

## What it contains ({n} files)

* the reusable framework: `include/nxci/` and `switch/`. Code under BSD-3-Clause;
* `docs/` (start with `docs/integration-checklist.md`), `examples/`, `tools/` (including `tools/dxt5.py`), `tests/`, `references/`. Documentation under CC BY 4.0;
* `AI-PROMPT.md`: a copy-pasteable integration prompt for AI coding assistants, **CC0** (no attribution needed);
* openly licensed controller art:
  * `assets/controllers/pro-controller-angled/`: the approved angled Pro Controller (logo painted out), CC0 for the maintainer's rights;
  * `assets/kenney/`: Kenney Input Prompts, CC0;
  * `assets/controllers/candidates/commons-evan-amos/`: previews of Evan-Amos's public-domain photographs (Wikimedia Commons, `{{{{PD-self}}}}`);
  * `assets/controllers/candidates/generated/`: the six ready-to-use views made from those photographs by this guide's tools, with anchors and fit reports.

  The photographs show Nintendo's trademarks, which the public-domain dedication does not license; see `docs/licensing.md`.

## Not in this package: the Photo-Masters release asset

The eight full-resolution files (the three Evan-Amos originals, their three 4500×3500 cutouts and the two masters;
40.9 MB) are a separate download, `NX-Controller-Guide-v{v}-Photo-Masters.zip`. Ports normally need only the small
views above. To regenerate views (`examples/controller-diagram/make_street12_candidate_views.py`,
`photo_views.example.json`), extract the pack **in the folder that contains this package's top folder**: its entries
use the same paths, so every script and relative path works unchanged. See `docs/asset-distribution.md`.

## Deliberately excluded

* the Street12-NX product photographs and textures (`assets/controllers/street12/`): restricted, Nintendo photography;
* all Gemini-generated images and everything made from them (`assets/controllers/candidates/gemini-*`): unapproved, pending a rights review. Their provenance is still documented in `assets/controllers/README.md`;
* any file marked `_PRIVATE`: comparison sheets containing restricted images;
* private workspace notes, personal information, build output and Python caches;
* the prebuilt test NRO. Build it from source with `examples/controller-manager/build.sh`.

Some docs and example scripts refer to the excluded candidate folders. Those scripts need the private package; the
asset tests that need them are skipped automatically.

## Checks

* `MANIFEST.sha256` lists every file (`sha256sum -c MANIFEST.sha256`).
* PC tests: `tests\\host\\build_msvc.bat` (Windows) or `sh tests/host/build.sh` (POSIX), or just the tests:
  `c++ -std=c++17 -Wall -Wextra -Iinclude tests/host/test_main.cpp -o nxci_tests && ./nxci_tests`.
  Then `python -m unittest discover -s tests/tools` (Pillow and NumPy).
* Integrating with an AI assistant: paste `AI-PROMPT.md` with its placeholders filled in.
"""

PACKAGE_MASTERS = """# NX Controller Integration Guide v{v}: PHOTO-MASTERS release asset

{status}

The eight full-resolution Pro Controller files ({n_files} files, 40.9 MB) that the Public Candidate package leaves out
to stay small. Only needed to **regenerate** controller views (for example another texture size or another game);
ports normally use the ready-made views in `assets/controllers/candidates/generated/`.

> **Disclaimer.** An independent, unofficial community project, not affiliated with, sponsored by or endorsed by
> Nintendo. Nintendo, Nintendo Switch, the Nintendo Switch logo and Pro Controller are trademarks of Nintendo.
> Controller pictures identify the genuine product's buttons for instructional purposes only.

## Contents and licence

* `assets/controllers/candidates/commons-evan-amos/Nintendo-Switch-Pro-Controller-{{FL,BR,BR-2}}.jpg`: unmodified photographs by **Evan-Amos**, Wikimedia Commons, 2017, public domain (`{{{{PD-self}}}}`);
* `…/commons-evan-amos/pro_controller_{{angled,br,rear}}_cutout.png`: lossless transparent cutouts of those photographs (`tools/cutout_white.py --thresh 250 --band 2`);
* `…/generated/pro_controller_{{angled_top_edge,front_rectified}}_master.png`: masters made by `examples/controller-diagram/make_street12_candidate_views.py`.

The public-domain dedication covers the photographer's copyright only. It does not license Nintendo's trademarks
(the logo and wordmark on the controller) or design rights; see `docs/licensing.md` in the main package. Credit
(courtesy): "Pro Controller photographs: Evan-Amos, Wikimedia Commons, public domain".

## Installing

Extract this zip in the same place as `NX-Controller-Guide-v{v}-Public-Candidate.zip`. Both use the top folder
`NX-Controller-Guide-v{v}/` and repository paths, so the files land where the scripts expect them. This pack's own
note and manifest are `PACKAGE-photo-masters.md` and `MANIFEST-photo-masters.sha256`, so nothing is overwritten.
For a git checkout, extract it anywhere and copy its `assets/` folder over the checkout's `assets/`; `.gitignore`
keeps the eight files out of git.

Verify with `sha256sum -c MANIFEST-photo-masters.sha256`, run from the package root. The same SHA-256 values are
recorded in `assets/controllers/README.md`.
"""


def build(name, files, readme, note='PACKAGE.md', manifest_name='MANIFEST.sha256'):
    os.makedirs(DIST, exist_ok=True)
    path = os.path.join(DIST, name)
    manifest = ''.join(f'{sha(os.path.join(ROOT, p))}  {p}\n' for p in files)
    with zipfile.ZipFile(path, 'w', zipfile.ZIP_DEFLATED, compresslevel=9) as z:
        def add(arc, data):
            zi = zipfile.ZipInfo(f'{TOP}/{arc}', STAMP)
            zi.compress_type = zipfile.ZIP_DEFLATED
            zi.external_attr = (0o755 if arc.endswith('.sh') else 0o644) << 16
            z.writestr(zi, data, compresslevel=9)
        add(note, readme.format(v=VERSION, n=len(files) + 2, n_files=len(files), status=STATUS).encode('utf-8'))
        add(manifest_name, manifest.encode('utf-8'))
        for p in files:
            add(p, open(os.path.join(ROOT, p), 'rb').read())
    return path


def load_local_forbidden():
    if not os.path.isfile(LOCAL_FORBIDDEN):
        sys.exit(f'refusing to build: {os.path.relpath(LOCAL_FORBIDDEN, ROOT)} is missing (the untracked list of personal '
                 'terms the public packages are checked against; one per line)')
    with open(LOCAL_FORBIDDEN, encoding='utf-8') as f:
        terms = [t.strip() for t in f if t.strip() and not t.lstrip().startswith('#')]
    if not terms:
        sys.exit(f'refusing to build: {os.path.relpath(LOCAL_FORBIDDEN, ROOT)} lists no terms')
    FORBIDDEN_TEXT.extend(terms)


def audit_public(files):
    bad = [p for p in files if any(f in p for f in FORBIDDEN_PATHS)]
    hits = []
    for p in files:
        if p.endswith(('.md', '.txt', '.json', '.py', '.h', '.cpp', '.bat', '.sh', '.svg', 'Makefile', '.gitignore')):
            t = open(os.path.join(ROOT, p), encoding='utf-8', errors='replace').read()
            hits += [(p, f) for f in FORBIDDEN_TEXT if f in t]
    return bad, hits


def main():
    global DIST
    if len(sys.argv) == 3 and sys.argv[1] == '--out':  # build elsewhere, e.g. to check without replacing dist/
        DIST = os.path.abspath(sys.argv[2])
    elif len(sys.argv) != 1:  # anything else (--help, a typo) must not rebuild dist/
        sys.exit('usage: python dist/make_packages.py [--out DIR]  (no arguments: rebuild the zips in dist/)')
    load_local_forbidden()
    priv, pub, masters = private_files(), public_files(), master_files()
    for label, files in (('public', pub), ('photo-masters', masters)):
        bad, hits = audit_public(files)
        if bad or hits:
            sys.exit(f'{label} audit failed: paths {bad[:5]} text {hits[:5]}')
    sums = []
    for name, files, readme, extra in (
            (f'NX-Controller-Guide-v{VERSION}-Private.zip', priv, PACKAGE_PRIVATE, {}),
            (f'NX-Controller-Guide-v{VERSION}-Public-Candidate.zip', pub, PACKAGE_PUBLIC, {}),
            (f'NX-Controller-Guide-v{VERSION}-Photo-Masters.zip', masters, PACKAGE_MASTERS,
             {'note': 'PACKAGE-photo-masters.md', 'manifest_name': 'MANIFEST-photo-masters.sha256'})):
        p = build(name, files, readme, **extra)
        sums.append(f'{sha(p)} *{name}\n')
        print(f'{p}: {len(files) + 2} entries, {os.path.getsize(p)} bytes, sha256 {sha(p)}')
    with open(os.path.join(DIST, f'SHA256SUMS-{VERSION}.txt'), 'w', encoding='utf-8', newline='\n') as f:
        f.writelines(sums)


if __name__ == '__main__':
    main()
