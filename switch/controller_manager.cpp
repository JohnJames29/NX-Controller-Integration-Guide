// SPDX-License-Identifier: BSD-3-Clause
// nxci Switch backend (libnx 4.x). API use verified against libnx 4.12.0 headers (applets/hid_la.h, runtime/pad.h,
// services/hid.h, services/applet.h) and libnx's hid_la.c (cancel -> LibnxError_LibAppletBadExit).
#include <nxci_switch/controller_manager.h>

#include <cstdarg>
#include <cstdio>

#include <switch.h>

namespace nxci::nx {

// The platform-independent layer uses HidNpadButton bit values directly.
#define NXCI_SAME(a, b) (static_cast<uint64_t>(a) == static_cast<uint64_t>(b))
static_assert(NXCI_SAME(kSwA, HidNpadButton_A) && NXCI_SAME(kSwB, HidNpadButton_B) && NXCI_SAME(kSwX, HidNpadButton_X) &&
              NXCI_SAME(kSwY, HidNpadButton_Y) && NXCI_SAME(kSwL, HidNpadButton_L) && NXCI_SAME(kSwR, HidNpadButton_R) &&
              NXCI_SAME(kSwZL, HidNpadButton_ZL) && NXCI_SAME(kSwZR, HidNpadButton_ZR) &&
              NXCI_SAME(kSwPlus, HidNpadButton_Plus) && NXCI_SAME(kSwMinus, HidNpadButton_Minus) &&
              NXCI_SAME(kSwStickL, HidNpadButton_StickL) && NXCI_SAME(kSwStickR, HidNpadButton_StickR) &&
              NXCI_SAME(kSwUp, HidNpadButton_Up) && NXCI_SAME(kSwDown, HidNpadButton_Down) &&
              NXCI_SAME(kSwLeft, HidNpadButton_Left) && NXCI_SAME(kSwRight, HidNpadButton_Right) &&
              NXCI_SAME(kSwLeftSL, HidNpadButton_LeftSL) && NXCI_SAME(kSwLeftSR, HidNpadButton_LeftSR) &&
              NXCI_SAME(kSwRightSL, HidNpadButton_RightSL) && NXCI_SAME(kSwRightSR, HidNpadButton_RightSR),
              "nxci::SwitchButton must equal HidNpadButton");
#undef NXCI_SAME

struct ControllerManager::PadStorage {
  PadState pad[kSourceCount];  // [0] Handheld, [1..8] No1..No8
};

static constexpr HidNpadIdType kIds[kSourceCount] = {
    HidNpadIdType_Handheld, HidNpadIdType_No1, HidNpadIdType_No2, HidNpadIdType_No3, HidNpadIdType_No4,
    HidNpadIdType_No5,      HidNpadIdType_No6, HidNpadIdType_No7, HidNpadIdType_No8};

// A source's buttons and sticks as the player holds them: a sideways single Joy-Con is turned (OrientSideways). Every
// consumer (per-frame input AND the post-applet NeutralGate) must use this, so they block and report the same bits.
static SidewaysResult ReadOriented(PadState& pad, int source, uint32_t style, const ManagerConfig& cfg) {
  const HidAnalogStickState l = padGetStickPos(&pad, 0), r = padGetStickPos(&pad, 1);
  return OrientSideways(source == 0 ? SingleJoyCon::kNone : ClassifySingleJoyCon(style), padGetButtons(&pad),
                        Stick{l.x, l.y}, Stick{r.x, r.y}, cfg.sideways_sl_as, cfg.sideways_sr_as);
}

// Optional latching (cfg.stick): the source's HID sample ring, read with the same style choice as libnx padUpdate()
// (Handheld for the handheld source; SystemExt, FullKey, JoyDual, JoyLeft, JoyRight for No1..No8), each sample
// turned like ReadOriented, then folded by the platform-independent InputLatch. Ring entries come newest first.
static void ObserveRing(InputLatch& latch, int source, uint32_t style, const ManagerConfig& cfg) {
  constexpr size_t kRing = 16;
  HidNpadCommonState st[kRing];
  const HidNpadIdType id = kIds[source];
  size_t n = 0;
  if (source == 0) n = hidGetNpadStatesHandheld(id, st, kRing);
  else if (style & HidNpadStyleTag_NpadSystemExt) n = hidGetNpadStatesSystemExt(id, st, kRing);
  else if (style & HidNpadStyleTag_NpadFullKey) n = hidGetNpadStatesFullKey(id, st, kRing);
  else if (style & HidNpadStyleTag_NpadJoyDual) n = hidGetNpadStatesJoyDual(id, st, kRing);
  else if (style & HidNpadStyleTag_NpadJoyLeft) n = hidGetNpadStatesJoyLeft(id, st, kRing);
  else if (style & HidNpadStyleTag_NpadJoyRight) n = hidGetNpadStatesJoyRight(id, st, kRing);
  const SingleJoyCon which = source == 0 ? SingleJoyCon::kNone : ClassifySingleJoyCon(style);
  RingSample rs[kRing];
  size_t m = 0;
  for (size_t i = 0; i < n && i < kRing; ++i) {
    if (!(st[i].attributes & HidNpadAttribute_IsConnected)) continue;
    const SidewaysResult o =
        OrientSideways(which, st[i].buttons, Stick{st[i].analog_stick_l.x, st[i].analog_stick_l.y},
                       Stick{st[i].analog_stick_r.x, st[i].analog_stick_r.y}, cfg.sideways_sl_as, cfg.sideways_sr_as);
    rs[m++] = RingSample{st[i].sampling_number, o.buttons, o.left, o.right};
  }
  latch.ObserveRing(rs, m, cfg.stick);
}

uint32_t ControllerManager::NowMs() const {
  return static_cast<uint32_t>(armTicksToNs(armGetSystemTick()) / 1000000ull);
}

void ControllerManager::Log(const char* fmt, ...) const {
  if (!cfg_.log) return;
  char line[256];
  va_list ap;
  va_start(ap, fmt);
  std::vsnprintf(line, sizeof line, fmt, ap);
  va_end(ap);
  cfg_.log(line);
}

bool ControllerManager::Init(const ManagerConfig& cfg) {
  if (initialized_) return true;
  cfg_ = cfg;
  cfg_.max_players = cfg.max_players < 1 ? 1 : cfg.max_players > kMaxPlayers ? kMaxPlayers : cfg.max_players;
  auto clamp_pct = [](int v, int lo, int hi) { return v < lo ? lo : v > hi ? hi : v; };
  cfg_.stick.flick_far_pct = clamp_pct(cfg.stick.flick_far_pct, 10, 100);
  cfg_.stick.flick_near_pct = clamp_pct(cfg.stick.flick_near_pct, 0, cfg_.stick.flick_far_pct - 5);
  for (InputLatch& l : latches_) l.Reset();
  // hid is reference counted in libnx; taking a reference protects ports whose __appInit was replaced.
  const Result rc = hidInitialize();
  if (R_FAILED(rc)) {
    Log("[nxci] hidInitialize failed: 0x%08X", rc);
    return false;
  }
  // Players No1..N plus the Handheld npad; every standard style (Pro, Joy-Con pair, single Joy-Cons, handheld).
  const uint32_t styles = cfg_.single_joycon_sideways ? HidNpadStyleSet_NpadStandard : HidNpadStyleSet_NpadFullCtrl;
  padConfigureInput(static_cast<u32>(cfg_.max_players), styles);
  // The applet reads the hold type when it opens (libnx _hidLaSetupControllerSupportArgPrivate): set it first.
  hidSetNpadJoyHoldType(cfg_.single_joycon_sideways ? HidNpadJoyHoldType_Horizontal : HidNpadJoyHoldType_Vertical);
  static PadStorage storage;  // static: no heap; one manager per process
  pads_ = &storage;
  // One PadState per source (bit position = HidNpadIdType, Handheld = bit 32): sources are never merged, so the
  // Handheld and No1 stay separate players (Street12-NX once merged them and a second pad drove player 1).
  for (int s = 0; s < kSourceCount; ++s) padInitializeWithMask(&pads_->pad[s], 1ull << kIds[s]);
  slots_.Configure(cfg_.max_players, cfg_.disconnect_grace_ms);
  initialized_ = true;
  Update();
  return true;
}

void ControllerManager::Shutdown() {
  if (!initialized_) return;
  initialized_ = false;
  pads_ = nullptr;
  hidExit();  // drops our reference only
}

void ControllerManager::Update() {
  if (!initialized_) return;
  const uint32_t now = NowMs();
  uint64_t sig = 1469598103934665603ull;  // FNV-1a over connection + style
  for (int s = 0; s < kSourceCount; ++s) {
    PadState& pad = pads_->pad[s];
    padUpdate(&pad);
    sources_[s].connected = padIsConnected(&pad);
    sources_[s].style = sources_[s].connected ? padGetStyleSet(&pad) : 0;
    if (s >= 1 && !cfg_.single_joycon_sideways && ClassifySingleJoyCon(sources_[s].style) != SingleJoyCon::kNone)
      sources_[s].connected = false;
    sig = (sig ^ (sources_[s].connected ? sources_[s].style | 0x80000000u : 0)) * 1099511628211ull;
  }
  const bool docked = appletGetOperationMode() == AppletOperationMode_Console;
  if (docked) sources_[0].connected = false;  // the rails are not readable while docked
  const bool attached = sources_[0].connected && (sources_[0].style & HidNpadStyleTag_NpadHandheld);
  const ConsoleMode mode = DetectConsoleMode(docked, attached);
  mode_changed_ = mode_known_ && mode != mode_;
  if (!mode_known_ || mode_changed_) Log("[nxci] console mode: %s", ConsoleModeName(mode));
  mode_ = mode;
  mode_known_ = true;
  if (sig != signature_) Log("[nxci] controllers changed (signature %016llx)", (unsigned long long)sig);
  signature_ = sig;

  // Each source as the player holds it. With cfg_.stick (off by default): range-normalised, and taps / flicks made
  // between two Update()s recovered from the HID ring. A gone source drops its latch, so nothing stale comes back.
  const bool stick_opts = cfg_.stick.Any();
  for (int s = 0; s < kSourceCount; ++s) {
    if (!sources_[s].connected) {
      current_[s] = SidewaysResult{};
      if (stick_opts) latches_[s].Reset();
      continue;
    }
    current_[s] = ReadOriented(pads_->pad[s], s, sources_[s].style, cfg_);
    if (!stick_opts) continue;
    if (cfg_.stick.AnyLatch()) ObserveRing(latches_[s], s, sources_[s].style, cfg_);
    latches_[s].Resolve(current_[s].buttons, current_[s].left, current_[s].right, cfg_.stick);
  }

  slots_.Update(mode_, sources_, now, events_);
  for (int p = 0; p < cfg_.max_players; ++p) {
    const PlayerSlot& slot = slots_.Player(p);
    PlayerInput& in = players_[p];
    const uint64_t before = in.held;
    if (events_[p]) Log("[nxci] player %d: events %u source %d", p + 1, events_[p], slot.source);
    in.present = slot.present;
    in.source = slot.source;
    if (!slot.present) {  // absent or in grace: neutral, so nothing stays "held" while the pad is gone
      in.held = in.pressed = 0;
      in.left = in.right = Stick{};
      in.style = 0;
      continue;
    }
    in.style = sources_[slot.source].style;
    const SidewaysResult& o = current_[slot.source];
    in.held = o.buttons;
    in.left = o.left;
    in.right = o.right;
    gates_[p].Filter(in.held, in.left, in.right, now);
    // A controller that has just (re)connected reports what it holds, not presses: a button already down when it
    // arrives (a hot-plug, a wake-up press) is never a "pressed" edge. It becomes one only after a release.
    in.pressed = (events_[p] & kEvConnected) ? 0 : in.held & ~before;
  }
}

PairingOutcome ControllerManager::ShowPairingApplet(const PairingRequest& req) {
  PairingOutcome out;
  if (!initialized_ || applet_busy_) {
    Log("[nxci] controller applet: request ignored (%s)", applet_busy_ ? "already open" : "not initialised");
    return out;
  }
  applet_busy_ = true;
  Update();  // plan from the freshest state
  const std::array<uint8_t, kMaxPlayers> events_before = events_;  // keep what this Update saw (merged below)
  const PairingPlan plan = PlanPairing(mode_, cfg_.max_players, req.humans_wanted, hosversionAtLeast(8, 0, 0));
  HidLaControllerSupportArg arg;
  hidLaCreateControllerSupportArg(&arg);  // take-over, left-justify, joy-dual on; min 0 max 4
  arg.hdr.player_count_min = plan.min_players;
  arg.hdr.player_count_max = plan.max_players;
  arg.hdr.enable_take_over_connection = 1;  // controllers already connected stay connected
  arg.hdr.enable_left_justify = 1;          // players numbered without gaps
  arg.hdr.enable_permit_joy_dual = 1;       // a Joy-Con pair is one player
  arg.hdr.enable_single_mode = plan.single_mode ? 1 : 0;
  for (int i = 0; i < 8; ++i) {
    if (!req.explain[i]) continue;
    if (R_SUCCEEDED(hidLaSetExplainText(&arg, req.explain[i], static_cast<HidNpadIdType>(i))))
      arg.enable_explain_text = 1;
  }
  Log("[nxci] controller applet: open (mode=%s min=%d max=%d single=%d humans=%d)", ConsoleModeName(mode_),
      plan.min_players, plan.max_players, plan.single_mode, req.humans_wanted);
  HidLaControllerSupportResultInfo info{};
  const Result rc = cfg_.use_system_applet_variant ? hidLaShowControllerSupportForSystem(&info, &arg, false)
                                                   : hidLaShowControllerSupport(&info, &arg);
  out.rc = rc;
  out.player_count = info.player_count;
  out.selected_id = info.selected_id;
  if (R_SUCCEEDED(rc)) out.result = PairingResult::kConfirmed;
  else if (rc == MAKERESULT(Module_Libnx, LibnxError_LibAppletBadExit)) out.result = PairingResult::kCancelled;
  else out.result = PairingResult::kFailed;
  Log("[nxci] controller applet: %s rc=0x%08X players=%d selected=%u",
      out.result == PairingResult::kConfirmed ? "confirmed" : out.result == PairingResult::kCancelled ? "cancelled" : "FAILED",
      rc, info.player_count, info.selected_id);
  // Re-read every pad, then hide the press that closed the applet (and anything else still held). The latches start
  // again first: the ring holds the presses made inside the applet, and none of them may reach the game as a tap.
  for (InputLatch& l : latches_) l.Reset();
  Update();
  const uint32_t now = NowMs();
  for (int p = 0; p < cfg_.max_players; ++p) {
    events_[p] |= events_before[p];  // Events(p) right after this call covers both internal updates
    const PlayerSlot& slot = slots_.Player(p);
    // Arm with ORIENTED bits: Filter() sees oriented bits, so a sideways Joy-Con's raw "Down" (its A) must be armed as
    // A, or the press that confirmed the applet would leak through as A once the minimum time is over.
    const uint64_t held =
        slot.present ? ReadOriented(pads_->pad[slot.source], slot.source, sources_[slot.source].style, cfg_).buttons : 0;
    gates_[p].Arm(held, now);
    players_[p].held = players_[p].pressed = 0;
  }
  applet_busy_ = false;
  return out;
}

}  // namespace nxci::nx
