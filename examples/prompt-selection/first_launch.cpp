// SPDX-License-Identifier: BSD-3-Clause
// First-launch prompt-style selection, persisted, changeable later. Host-runnable with a scripted input sequence.
//
// Flow (call from the game's boot, after the controller manager is up and BEFORE the title screen):
//   1. Load settings. If prompt_style is set, apply it and skip the screen.
//   2. Otherwise show PromptChoiceScreen: both previews, D-pad/stick left-right to choose, A to confirm.
//   3. Save immediately (crash-safe), apply, continue to the title.
// Settings > "Button prompts" reuses the same screen (or a two-value option row) and saves the same key.
// The choice only selects ART (GlyphKey); BindingTables are never touched.
#include <cstdio>

#include <nxci/settings_store.h>

namespace {

// The game's hooks (stubs here).
void DrawChoiceScreen(nxci::PromptStyle focus) {
  std::printf("  [draw] %s card highlighted\n", nxci::PromptStyleName(focus));
}
void ApplyPromptStyle(nxci::PromptStyle s) { std::printf("  [apply] prompt art set: %s\n", nxci::PromptStyleName(s)); }

nxci::PromptStyle RunFirstLaunch(nxci::SettingsStore& settings, const char* path, const uint64_t* pressed_per_frame,
                                 int frames) {
  if (settings.Style() != nxci::PromptStyle::kUnset) return settings.Style();
  nxci::PromptChoiceScreen screen;  // Nintendo style pre-selected
  for (int f = 0; f < frames; ++f) {
    DrawChoiceScreen(screen.Focus());
    if (screen.Update(pressed_per_frame[f])) {
      settings.SetStyle(screen.Focus());
      if (!settings.Save(path)) std::printf("  warning: could not save %s (the choice applies for this session)\n", path);
      return screen.Focus();
    }
  }
  return nxci::PromptStyle::kNintendo;  // never reached in a real loop
}

}  // namespace

int main() {
  const char* path = "example_settings.ini";
  std::remove(path);
  nxci::SettingsStore settings;
  settings.Load(path);
  // Frames of newly pressed buttons: B (ignored), Right (focus Original), A (confirm). The A that confirms must be a
  // fresh press: pass ControllerManager's `pressed`, which the post-applet NeutralGate already filtered.
  const uint64_t script[] = {nxci::kSwB, nxci::kSwRight, 0, nxci::kSwA};
  std::printf("first launch:\n");
  ApplyPromptStyle(RunFirstLaunch(settings, path, script, 4));
  nxci::SettingsStore again;
  again.Load(path);
  std::printf("second launch (no screen):\n");
  ApplyPromptStyle(RunFirstLaunch(again, path, script, 4));
  std::remove(path);
  return 0;
}
