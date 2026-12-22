// SPDX-License-Identifier: BSD-3-Clause
// A controller-settings screen MODEL: the rows a "Controls" page shows, derived from the shared tables, so the page,
// the HUD and the loading cards can never disagree. Rendering is the game's; this produces what to draw.
// Host-runnable: prints the page for both presets and both prompt styles.
#include <cstdio>

#include "example_game_tables.h"

namespace {

struct Row {
  const char* action;  // "Shoot"
  const char* button;  // "A"     (the physical Switch button: what the player presses)
  const char* glyph;   // "nintendo/a" or "original/a" (the art the game draws for it)
};

// Gameplay actions are described with the GAMEPLAY table even though the page itself is a menu (A confirms there):
// the page explains the match. Its footer ("A Select  B Back") is described with the MENU table.
int BuildRows(int preset, nxci::PromptStyle style, Row* out, int cap) {
  const nxci::BindingTable play = example::GameplayTable();
  int n = 0;
  for (int a = 0; a < example::kActionCount && n < cap; ++a) {
    const nxci::Prompt p = nxci::ResolvePrompt(play, example::kActions.presets[preset][a], style);
    out[n++] = {example::kActions.actions[a].label, p.label, p.glyph};
  }
  return n;
}

}  // namespace

int main() {
  const nxci::BindingTable menu = example::MenuTable();
  for (int preset = 0; preset < example::kPresetCount; ++preset)
    for (nxci::PromptStyle style : {nxci::PromptStyle::kNintendo, nxci::PromptStyle::kOriginal}) {
      Row rows[16];
      const int n = BuildRows(preset, style, rows, 16);
      std::printf("== Controls  [preset: %s]  [prompts: %s]\n", example::kActions.preset_names[preset],
                  nxci::PromptStyleName(style));
      for (int i = 0; i < n; ++i) std::printf("   %-20s %-10s (%s)\n", rows[i].action, rows[i].button, rows[i].glyph);
      const nxci::Prompt ok = nxci::ResolvePrompt(menu, example::kMenuConfirm, style);
      const nxci::Prompt back = nxci::ResolvePrompt(menu, example::kMenuCancel, style);
      std::printf("   footer: [%s] Select   [%s] Back   [L/R] Change preset\n\n", ok.label, back.label);
    }
  return 0;
}
