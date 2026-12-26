# In-game controller settings

Status: draft.

## 1. Adapt the original page; do not replace it

When the original game has a Controls or Customise Controls page, keep it. Keep its layout, its presets and the
customisation it already supports. Change only what is needed:

* **The controller picture**: a Switch diagram, fitted to the page's own callouts ([controller-illustrations.md](controller-illustrations.md)).
* **The button labels**: the physical Switch button for each action, under the active preset and the **gameplay** table.
* **The action descriptions**: unchanged, unless they mention an original-platform button by name.
* **Navigation**: A confirms, B goes back (the menu table), and the footer prompts say so.
* **Preset changes**: every label, callout and description that depends on the preset updates immediately.
* **Prompt style changes**: apply at once where the game reloads its glyphs, otherwise from the next start, and say which on the row (PES18-NX).

`examples/controller-settings/controls_screen.cpp` builds the rows from the shared tables:

```text
== Controls  [preset: Classic]  [prompts: nintendo]
   Pass                 B          (nintendo/b)
   Shoot                A          (nintendo/a)
   Sprint               ZR         (nintendo/zr)
   footer: [A] Select   [B] Back   [L/R] Change preset
```

Do not add remapping to a game that never had it, unless you can justify a separate implementation. If you add one, it
must be per player and validated (`IsBijective`), and every prompt source must follow it, static textures included.

## 2. What Street12-NX did (the reference)

| Element | Original game or port | How |
|---|---|---|
| Customise Controls page, control presets (e.g. Classic, Custom A) | **Original** | Untouched; the game stores the profile's preset |
| Controller picture on Customise Controls | Port | Texture `91c12ac7ab9c27f8` replaced (512×256 DXT5) with the angled Pro Controller photo, placed by `CUSTOMISE_FIT` so the page's four face-button lines end at the right buttons |
| Pause menu → Controls page picture | Port | The same texture |
| Labels on the page's action list | Original text; **glyphs swapped by the port** | While a diagram texture is bound (`street12_glyph_markers`), the A/B/X/Y glyph textures show the **gameplay** button (each one's partner), so "Pass" reads B |
| Page footer "B Back / A Select" | Original prompts, **kept as menu letters** | The footer binds its glyphs last in the frame. The port counts binds per frame and keeps the last one in menu letters (`street12_footer_glyphs`). This fixed the console-found bug "A BACK / B SELECT on tabs whose list has no A or B". |
| Navigation on the page | Port (input layer) | The menu table is used because the live-match marker is absent: A confirms, B goes back |
| Shoulder/trigger/stick/Back glyphs (LB→L, LT→ZL, ...) | Port | 21 redrawn textures (`tools/street12_make_glyphs.py`) |
| Per-player remapping "P1–P4 Controls" in the green +/− overlay | **Port-added** (from the shared SDK) | Rows "Xbox A … Xbox D-pad Right"; each can be set to any Switch button. The overlay opens with **+ and −** together. |
| Multiplayer controller assignment | Port | The applet on entering Select Sides, with system player numbering |

**Weaknesses to avoid in new ports** (details in `references/implementation-review.md`):

* The overlay's remap rows are labelled with **Xbox names** ("Xbox A"). A Switch player cannot see an Xbox button. Label rows by **game action** or by the default Switch button.
* A remap made in the overlay changes input but **not** the game's glyphs, cards or diagrams. They keep the default positional letters, so prompts can contradict input after a remap. Either remove the remap, or make every prompt source follow the per-player table.
* The glyph swap assumes the page always describes gameplay positions. That holds for FIFA Street's controls pages, but a page that mixes menu and gameplay rows needs per-row control.

**What Barnyard-NX did** (source v0.92.0, [../references/Barnyard-NX.md](../references/Barnyard-NX.md)):

* kept the original Controls page and added no remapping;
* hid the mouse-only sensitivity slider, because it never affected the pad. Remove options that do nothing on Switch instead of leaving dead rows;
* added "Invert camera Y" text in six languages, hard-coded in C++. Put new strings in a port string table keyed by the game's language, so they can be found and translated with the rest;
* resolved every button name on the page through the live input map, so the page cannot disagree with input.

### Lessons learned

1. **Footers follow the menu table, always.** Street12-NX's console-found "A BACK / B SELECT" bug came from treating a footer glyph as a gameplay glyph.
2. **Every row needs a context.** A page that mixes menu rows and gameplay rows cannot use one global glyph swap.
3. **Remapping must reach every prompt source, or not exist.** Street12-NX's P1–P4 remap changed input but left the glyphs, cards and diagrams on the defaults.
4. **Name rows by action.** Never name them by a button the player cannot see ("Xbox A").
5. **The page's diagram is often a separate texture** from the loading-card copy (Street12-NX: `91c12ac7…` vs `c5c5aa5b…`). Fit it separately (`CUSTOMISE_FIT`) to the page's own callouts.
6. **Back is B.** Barnyard-NX's label mapping keeps the original Y = Back. Accept B in menus as well, and show it.
7. **Test the page after every preset change, in both prompt styles, in handheld.**

## 3. Keeping every screen in sync

These must agree at all times:

* gameplay input;
* the controller settings page;
* HUD prompts and tutorials;
* instructional loading screens and control diagrams;
* text instructions.

Use one source of truth: the `BindingTable` and `ActionTable` tables, exported to the manifest and checked in CI.

Where the original stores labels in **static textures**:

1. Make one variant per preset. Choose it at bind time from the game's current preset (Street12-NX's variant mechanism, keyed by a marker texture).
2. Or overdraw labels at runtime, if the engine lets you draw text on top.
3. Or, as a last resort, choose labels that are true under every preset ("Shoot", without a letter), and leave the letter to the live glyph.

List each static screen in the manifest with `"static_texture": true`. The checker warns when such a screen does not
name its preset.
