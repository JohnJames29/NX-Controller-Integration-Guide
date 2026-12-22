#!/usr/bin/env python3
# SPDX-License-Identifier: BSD-3-Clause
"""Check a port's controls manifest: every prompt, diagram callout, loading-screen line and tutorial sentence must name
the physical Switch button that actually performs the action.

  python tools/check_controls.py examples/instructional-screens/controls.example.json [--markdown report.md]

Exit status 1 when any ERROR is found (use it in CI). The manifest format is documented in docs/input-mapping.md;
ideally the port GENERATES the bindings/presets part from the same C++ tables its input code uses
(examples/input-mapping/export_manifest.cpp), and a human fills in only what each screen shows.
"""
import argparse
import json
import re
import sys

ORIG = ['FaceBottom', 'FaceRight', 'FaceLeft', 'FaceTop', 'ShoulderL', 'ShoulderR', 'TriggerL', 'TriggerR', 'Start',
        'Back', 'StickClickL', 'StickClickR', 'DpadUp', 'DpadDown', 'DpadLeft', 'DpadRight']
SWITCH = ['A', 'B', 'X', 'Y', 'L', 'R', 'ZL', 'ZR', 'PLUS', 'MINUS', 'LSTICK', 'RSTICK', 'UP', 'DOWN', 'LEFT', 'RIGHT',
          'SL', 'SR']
POSITIONAL = dict(zip(ORIG, ['B', 'A', 'Y', 'X', 'L', 'R', 'ZL', 'ZR', 'PLUS', 'MINUS', 'LSTICK', 'RSTICK', 'UP', 'DOWN',
                             'LEFT', 'RIGHT']))
# Original Xbox names accepted in a manifest: White/Black take the LB/RB roles (nxci::kXboxWhite / kXboxBlack).
ORIG_ALIASES = {'White': 'ShoulderL', 'Black': 'ShoulderR'}
# Original-platform names that must not reach a Switch player as instructions (whole words, case-sensitive where the
# word is also English: "Back", "Start" only with "button").
FOREIGN = [r'\bLB\b', r'\bRB\b', r'\bLT\b', r'\bRT\b', r'\bLS\b', r'\bRS\b', r'\bL1\b', r'\bR1\b', r'\bL2\b', r'\bR2\b',
           r'\bL3\b', r'\bR3\b', r'\bCross\b', r'\bCircle\b', r'\bSquare\b', r'\bTriangle\b', r'\bBack button\b',
           r'\bSTART button\b', r'\bStart button\b', r'\bSelect button\b', r'\bOptions button\b', r'\bXbox\b',
           r'\bPS[1-5]?\b', r'\bDualShock\b', r'\bright trigger\b', r'\bleft trigger\b', r'\bbumper\b',
           r'\b[Ww]hite button\b', r'\b[Bb]lack button\b', r'\bWHITE button\b', r'\bBLACK button\b']


def canonical(m):
    """The manifest with original-Xbox aliases (White/Black) renamed to the role names the checks use."""
    c = lambda o: ORIG_ALIASES.get(o, o)  # noqa: E731
    m = dict(m)
    m['bindings'] = {ctx: {c(o): sw for o, sw in t.items()} for ctx, t in m.get('bindings', {}).items()}
    m['presets'] = {p: {a: c(o) for a, o in v.items()} for p, v in m.get('presets', {}).items()}
    m['positional_exceptions'] = {c(o): why for o, why in m.get('positional_exceptions', {}).items()}
    for role in ('menu_confirm', 'menu_cancel'):
        if role in m:
            m[role] = c(m[role])
    m['screens'] = [dict(s, statements=[dict(st, orig=c(st['orig'])) if 'orig' in st else st
                                        for st in s.get('statements', [])]) for s in m.get('screens', [])]
    return m


class Report:
    def __init__(self):
        self.items = []

    def add(self, level, where, msg):
        self.items.append((level, where, msg))

    @property
    def errors(self):
        return [i for i in self.items if i[0] == 'ERROR']


def norm(sw):
    s = str(sw).upper().replace('+', 'PLUS').replace('-', 'MINUS')
    return {'L3': 'LSTICK', 'R3': 'RSTICK', 'LS': 'LSTICK', 'RS': 'RSTICK'}.get(s, s)


def check(m):
    r = Report()
    m = canonical(m)
    tables = m.get('bindings', {})
    for ctx, t in tables.items():
        used = {}
        for o in ORIG:
            if o not in t:
                r.add('ERROR', f'bindings.{ctx}', f'{o} is not bound (every original button needs a Switch button)')
                continue
            for sw in str(t[o]).split(','):
                sw = norm(sw.strip())
                if sw not in SWITCH:
                    r.add('ERROR', f'bindings.{ctx}.{o}', f'unknown Switch button "{sw}"')
                elif sw in used:
                    r.add('ERROR', f'bindings.{ctx}', f'Switch {sw} presses both {used[sw]} and {o}')
                else:
                    used[sw] = o
        if ctx == 'gameplay':
            for o in ORIG:
                if o in t and norm(str(t[o]).split(',')[0]) != POSITIONAL[o] and o not in m.get('positional_exceptions', {}):
                    r.add('WARN', f'bindings.gameplay.{o}',
                          f'not positional ({t[o]} instead of {POSITIONAL[o]}): document why in "positional_exceptions"')
    menu = tables.get('menu', {})
    for role, want in (('menu_confirm', 'A'), ('menu_cancel', 'B')):
        o = m.get(role)
        if o and menu and norm(str(menu.get(o, '')).split(',')[0]) != want:
            r.add('ERROR', f'bindings.menu.{o}', f'{role} must be Switch {want} in menus (Nintendo convention), is {menu.get(o)}')

    actions = m.get('actions', {})
    presets = m.get('presets', {})
    for pname, p in presets.items():
        for a, o in p.items():
            if a not in actions:
                r.add('ERROR', f'presets.{pname}', f'unknown action "{a}"')
            if o not in ORIG:
                r.add('ERROR', f'presets.{pname}.{a}', f'unknown original button "{o}"')

    described = set()
    for s in m.get('screens', []):
        sid = s.get('id', '?')
        ctx = s.get('describes', 'gameplay')
        table = tables.get(ctx)
        if table is None:
            r.add('ERROR', f'screens.{sid}', f'describes unknown context "{ctx}"')
            continue
        presets_here = [s['preset']] if s.get('preset') else (list(presets) or [None])
        for st in s.get('statements', []):
            shown = norm(st.get('shows', ''))
            for pname in presets_here:
                if 'action' in st:
                    o = presets.get(pname, {}).get(st['action'])
                    described.add(st['action'])
                    if o is None:
                        r.add('ERROR', f'screens.{sid}', f'action "{st["action"]}" not in preset "{pname}"')
                        continue
                else:
                    o = st.get('orig')
                want = norm(str(table.get(o, '?')).split(',')[0])
                what = st.get('action') or st.get('meaning') or o
                if shown != want:
                    r.add('ERROR', f'screens.{sid}',
                          f'shows {shown} for "{what}"' + (f' (preset {pname})' if pname else '') +
                          f', but the player must press {want}')
            if s.get('static_texture') and len(presets_here) > 1 and 'preset' not in s:
                r.add('WARN', f'screens.{sid}', 'a static texture cannot follow preset changes: give it "preset" '
                      'and a variant per preset, or draw the labels at runtime')
        for line in s.get('text', []):
            for pat in FOREIGN:
                if re.search(pat, line):
                    r.add('ERROR', f'screens.{sid}.text', f'original-platform name {pat.strip(chr(92) + "b")!r} in "{line}"')
    for a, d in actions.items():
        if d.get('context') == 'gameplay' and a not in described:
            r.add('INFO', 'actions', f'action "{a}" is not described on any listed screen')
    return r


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('manifest')
    ap.add_argument('--markdown')
    ap.add_argument('--generated', help='JSON printed by the port from its C++ tables (export_manifest): its bindings, '
                    'actions, presets and menu roles replace the manifest ones, so screens are checked against real input')
    a = ap.parse_args(argv)
    with open(a.manifest, encoding='utf-8') as f:
        m = json.load(f)
    if a.generated:
        with open(a.generated, encoding='utf-8') as f:
            g = json.load(f)
        for key in ('bindings', 'actions', 'presets', 'menu_confirm', 'menu_cancel'):
            if key in g:
                m[key] = g[key]
    r = check(m)
    lines = [f'{lvl:5} {where}: {msg}' for lvl, where, msg in r.items]
    print('\n'.join(lines) if lines else 'no findings')
    print(f'{len(r.errors)} error(s), {sum(1 for i in r.items if i[0] == "WARN")} warning(s)')
    if a.markdown:
        with open(a.markdown, 'w', encoding='utf-8') as f:
            f.write('| level | where | finding |\n|---|---|---|\n')
            f.writelines(f'| {l} | `{w}` | {msg} |\n' for l, w, msg in r.items)
    return 1 if r.errors else 0


if __name__ == '__main__':
    sys.exit(main())
