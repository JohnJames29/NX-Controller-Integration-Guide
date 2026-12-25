// SPDX-License-Identifier: BSD-3-Clause
// nxci Switch backend: libnx HID polling, console-mode tracking, player slots and the controller applet.
//
// Threading: call everything from ONE thread (the game's input/main thread). ShowPairingApplet() blocks until the
// system applet closes; call it between frames, never while holding a lock the render or audio threads need.
// Cost per Update(): 9 padUpdate() calls (shared-memory reads, no IPC), no allocation, no logging unless state changes.
// With a latch enabled (ManagerConfig::stick, off by default): one more shared-memory ring read per connected source.
#pragma once

#include <array>
#include <cstdint>

#include <nxci/input_map.h>
#include <nxci/joycon.h>
#include <nxci/pairing.h>
#include <nxci/player_slots.h>
#include <nxci/stick.h>

namespace nxci::nx {

struct ManagerConfig {
  int max_players = 4;                 // the game's local player limit, 1..8 (verify the game really has that many slots)
  uint32_t disconnect_grace_ms = 1000; // hide Bluetooth drop-outs shorter than this (input is NEUTRAL meanwhile)
  bool single_joycon_sideways = true;  // accept single Joy-Cons, held sideways (only if the game is playable that way)
  uint64_t sideways_sl_as = kSwZL;     // what SL / SR mean on a sideways Joy-Con (game-specific)
  uint64_t sideways_sr_as = kSwZR;
  bool use_system_applet_variant = true;  // hidLaShowControllerSupportForSystem(..., false), as WOTW-NX/Street12-NX
  // Optional, OFF by default: stick-range normalisation and tap / flick latching (nxci/stick.h, docs/performance.md).
  // Enable only for a game that needs it: a large original dead zone, or input read at 30 fps with quick taps or flicks.
  StickOptions stick{};
  void (*log)(const char* line) = nullptr;  // state changes only; null = silent
};

struct PlayerInput {
  bool present = false;      // a controller is feeding this player now
  int8_t source = kNoSource; // 0 = Handheld, 1..8 = No1..No8
  uint32_t style = 0;        // HidNpadStyleTag bits of that source
  uint64_t held = 0;         // physical Switch buttons (after sideways orientation, any latch, and the neutral gate)
  uint64_t pressed = 0;      // newly held this Update(); always 0 on the frame Events() reports kEvConnected
  Stick left, right;
};

struct PairingRequest {
  int humans_wanted = 0;                  // players the screen is setting up (0 = unknown)
  std::array<const char*, 8> explain{};   // optional per-player caption in the applet, e.g. "Home", "Away" (<= 128 B)
};

struct PairingOutcome {
  PairingResult result = PairingResult::kSkipped;
  uint32_t rc = 0;           // libnx Result
  int player_count = 0;      // HidLaControllerSupportResultInfo::player_count
  uint32_t selected_id = 0;  // HidLaControllerSupportResultInfo::selected_id (an HidNpadIdType)
};

class ControllerManager {
 public:
  bool Init(const ManagerConfig& cfg);
  void Shutdown();

  void Update();  // once per frame, before the game reads input

  const PlayerInput& Player(int p) const { return players_[p]; }
  uint8_t Events(int p) const { return events_[p]; }  // PlayerEvent bits from the last Update()
  ConsoleMode Mode() const { return mode_; }
  bool ModeChangedThisFrame() const { return mode_changed_; }
  uint64_t ConnectionSignature() const { return signature_; }
  int MaxPlayers() const { return cfg_.max_players; }

  // During a match: keep seats, never add players (see PlayerSlotTable::Lock).
  void LockPlayers(bool locked) { slots_.Lock(locked); }

  // Opens the system controller applet (blocking). Returns kSkipped if it is already open.
  PairingOutcome ShowPairingApplet(const PairingRequest& req);

  uint32_t NowMs() const;

 private:
  void Log(const char* fmt, ...) const;
  ManagerConfig cfg_{};
  bool initialized_ = false;
  bool applet_busy_ = false;
  ConsoleMode mode_ = ConsoleMode::kHandheld;
  bool mode_known_ = false, mode_changed_ = false;
  uint64_t signature_ = 0;
  PlayerSlotTable slots_;
  std::array<SourceState, kSourceCount> sources_{};
  std::array<PlayerInput, kMaxPlayers> players_{};
  std::array<uint8_t, kMaxPlayers> events_{};
  std::array<NeutralGate, kMaxPlayers> gates_{};
  std::array<SidewaysResult, kSourceCount> current_{};  // each source this frame, oriented (and latched if enabled)
  std::array<InputLatch, kSourceCount> latches_{};
  struct PadStorage;          // holds libnx PadState (kept out of this header)
  PadStorage* pads_ = nullptr;
};

}  // namespace nxci::nx
