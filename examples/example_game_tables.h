// SPDX-License-Identifier: BSD-3-Clause
// Shared by the examples: one fictional Xbox 360 street-football game's control tables. In a real port this header is
// the ONLY place the mapping is written; input, prompts, the controls screen, loading cards and the CI manifest
// (export_manifest.cpp -> tools/check_controls.py) all read it.
#pragma once

#include <nxci/input_map.h>

namespace example {

enum Action { kPass, kShoot, kThrough, kLob, kSprint, kBallControl, kTactics, kActionCount };
enum Preset { kClassic, kAlternate, kPresetCount };

using nxci::Context;
using nxci::OrigButton;

// The original game's own preset data (read from the game: never guessed).
inline const nxci::ActionTable<kActionCount, kPresetCount> kActions = {
    {{{"pass", "Pass", Context::kGameplay},
      {"shoot", "Shoot", Context::kGameplay},
      {"through", "Through Pass", Context::kGameplay},
      {"lob", "Lob Pass", Context::kGameplay},
      {"sprint", "Sprint", Context::kGameplay},
      {"ball_control", "Street Ball Control", Context::kGameplay},
      {"tactics", "Tactics", Context::kGameplay}}},
    {"Classic", "Alternate"},
    {{{OrigButton::kFaceBottom, OrigButton::kFaceRight, OrigButton::kFaceTop, OrigButton::kFaceLeft,
       OrigButton::kTriggerR, OrigButton::kTriggerL, OrigButton::kDpadLeft},
      {OrigButton::kFaceLeft, OrigButton::kFaceTop, OrigButton::kFaceRight, OrigButton::kFaceBottom,
       OrigButton::kTriggerR, OrigButton::kTriggerL, OrigButton::kDpadLeft}}}};

// Menus: Nintendo convention. Gameplay: the original positions.
inline nxci::BindingTable MenuTable() { return nxci::BindingTable::ByXboxLetter(); }
inline nxci::BindingTable GameplayTable() { return nxci::BindingTable::Positional(); }

constexpr OrigButton kMenuConfirm = OrigButton::kFaceBottom;  // the original game's own confirm/cancel buttons
constexpr OrigButton kMenuCancel = OrigButton::kFaceRight;

}  // namespace example
