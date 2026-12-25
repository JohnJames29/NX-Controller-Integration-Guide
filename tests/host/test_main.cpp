// SPDX-License-Identifier: BSD-3-Clause
// Host (PC) unit tests for the platform-independent nxci layer. No dependencies: g++ -std=c++17.
// These prove the LOGIC only. They are not hardware validation (see docs/validation-checklist.md).
#include <cstdio>
#include <cstring>

#include <nxci/input_map.h>
#include <nxci/joycon.h>
#include <nxci/pairing.h>
#include <nxci/player_slots.h>
#include <nxci/settings_store.h>
#include <nxci/stick.h>

using namespace nxci;

static int g_fail = 0, g_pass = 0;
#define CHECK(c)                                                         \
  do {                                                                   \
    if (c) ++g_pass;                                                     \
    else { ++g_fail; std::printf("FAIL %s:%d  %s\n", __FILE__, __LINE__, #c); } \
  } while (0)

static void TestTables() {
  const BindingTable pos = BindingTable::Positional(), menu = BindingTable::ByXboxLetter();
  CHECK(pos[OrigButton::kFaceBottom] == kSwB);  // Xbox A (bottom) -> Switch B (bottom)
  CHECK(pos[OrigButton::kFaceRight] == kSwA);
  CHECK(pos[OrigButton::kFaceLeft] == kSwY);
  CHECK(pos[OrigButton::kFaceTop] == kSwX);
  CHECK(pos[OrigButton::kShoulderL] == kSwL && pos[OrigButton::kTriggerR] == kSwZR);
  CHECK(menu[OrigButton::kFaceBottom] == kSwA && menu[OrigButton::kFaceRight] == kSwB);
  CHECK(pos.IsBijective() && menu.IsBijective());
  // PlayStation western: Cross confirm, Circle cancel -> A/B; Square/Triangle keep their places.
  const BindingTable ps = BindingTable::ConfirmCancelOnAB(OrigButton::kFaceBottom, OrigButton::kFaceRight);
  CHECK(ps[OrigButton::kFaceBottom] == kSwA && ps[OrigButton::kFaceRight] == kSwB);
  CHECK(ps[OrigButton::kFaceLeft] == kSwY && ps[OrigButton::kFaceTop] == kSwX && ps.IsBijective());
  // Japanese-region Circle confirm is already positional.
  const BindingTable jp = BindingTable::ConfirmCancelOnAB(OrigButton::kFaceRight, OrigButton::kFaceBottom);
  CHECK(std::memcmp(&jp, &pos, sizeof pos) == 0);
  // Mapping: pressing physical B in gameplay presses original FaceBottom only.
  CHECK(pos.MapToOriginal(kSwB) == Bit(OrigButton::kFaceBottom));
  CHECK(menu.MapToOriginal(kSwB) == Bit(OrigButton::kFaceRight));
  // An override binding two physical buttons keeps the prompt on the lowest bit.
  BindingTable o = pos;
  o[OrigButton::kFaceBottom] = kSwB | kSwZR;
  CHECK(o.PrimarySwitchButton(OrigButton::kFaceBottom) == kSwB);
  CHECK(!o.IsBijective());  // ZR now presses two original buttons: flagged
}

static void TestPrompts() {
  const BindingTable pos = BindingTable::Positional(), menu = BindingTable::ByXboxLetter();
  // The game asks for its "A" glyph. In menus that is physical A; in gameplay (or a gameplay diagram) physical B.
  CHECK(!std::strcmp(ResolvePrompt(menu, OrigButton::kFaceBottom, PromptStyle::kNintendo).label, "A"));
  Prompt g = ResolvePrompt(pos, OrigButton::kFaceBottom, PromptStyle::kNintendo);
  CHECK(g.physical == kSwB && !std::strcmp(g.label, "B") && !std::strcmp(g.glyph, "nintendo/b"));
  CHECK(!std::strcmp(ResolvePrompt(pos, OrigButton::kFaceBottom, PromptStyle::kOriginal).glyph, "original/b"));
  CHECK(!std::strcmp(ResolvePrompt(pos, OrigButton::kTriggerL, PromptStyle::kUnset).glyph, "nintendo/zl"));
  // Style never changes the physical button.
  for (int b = 0; b < kOrigButtonCount; ++b)
    CHECK(ResolvePrompt(pos, OrigButton(b), PromptStyle::kNintendo).physical ==
          ResolvePrompt(pos, OrigButton(b), PromptStyle::kOriginal).physical);
  // Every prompt names exactly the button that performs it: physical -> original round trip.
  for (const BindingTable* t : {&pos, &menu})
    for (int b = 0; b < kOrigButtonCount; ++b)
      CHECK(t->MapToOriginal(ResolvePrompt(*t, OrigButton(b), PromptStyle::kNintendo).physical) == Bit(OrigButton(b)));
}

static void TestContextMapper() {
  ContextMapper<2> m;
  m.Request(Context::kMenu);
  CHECK(m.Map(0, kSwA) == Bit(OrigButton::kFaceBottom));  // menu: A confirms
  m.Request(Context::kGameplay);
  // A is still held: its meaning must not change under the thumb.
  CHECK(m.Map(0, kSwA) == Bit(OrigButton::kFaceBottom));
  CHECK(m.Applied(0) == Context::kMenu);
  CHECK(m.Map(0, kSwZR) == Bit(OrigButton::kTriggerR));  // shoulders do not block the switch
  CHECK(m.Applied(0) == Context::kGameplay);
  CHECK(m.Map(0, kSwA) == Bit(OrigButton::kFaceRight));
  CHECK(m.Map(1, 0) == 0 && m.Applied(1) == Context::kGameplay);  // per player
}

static void TestConsoleMode() {
  CHECK(DetectConsoleMode(true, true) == ConsoleMode::kDocked);
  CHECK(DetectConsoleMode(false, true) == ConsoleMode::kHandheld);
  CHECK(DetectConsoleMode(false, false) == ConsoleMode::kTabletop);
  PairingPlan p = PlanPairing(ConsoleMode::kHandheld, 4, 1, true);
  CHECK(p.min_players == 1 && p.max_players == 1 && p.single_mode);
  p = PlanPairing(ConsoleMode::kHandheld, 4, 0, true);
  CHECK(p.single_mode);
  p = PlanPairing(ConsoleMode::kHandheld, 4, 3, true);
  CHECK(p.min_players == 0 && p.max_players == 3 && !p.single_mode);
  p = PlanPairing(ConsoleMode::kDocked, 8, 2, true);
  CHECK(p.min_players == 1 && p.max_players == 8);
  p = PlanPairing(ConsoleMode::kDocked, 8, 2, false);  // pre-8.0.0 system: the applet takes 4
  CHECK(p.max_players == 4);
  p = PlanPairing(ConsoleMode::kTabletop, 2, 2, true);
  CHECK(p.max_players == 2);
  p = PlanPairing(ConsoleMode::kHandheld, 1, 2, true);  // 1-player game: never asks for zero wireless
  CHECK(p.max_players == 1);
}

static void TestPairingTrigger() {
  PairingTrigger t(PairingTriggerConfig{PairingPolicy::kEveryEntry, 10, 2});
  // Gameplay never fires, whatever the screen flag says, and no button combination can reach it.
  for (int i = 0; i < 100; ++i) CHECK(!t.Update(true, true, false, 1, 2));
  // Menu, first visit: fires once after settling.
  CHECK(!t.Update(true, false, false, 1, 2));
  CHECK(t.Update(true, false, false, 1, 2));
  t.OnAppletClosed(PairingResult::kCancelled, 1);
  // Cancelled and still on the screen: does not loop.
  for (int i = 0; i < 300; ++i) CHECK(!t.Update(true, false, false, 1, 2));
  // A short flicker (overlay, fade) is not a new visit.
  for (int i = 0; i < 5; ++i) CHECK(!t.Update(false, false, false, 1, 2));
  for (int i = 0; i < 5; ++i) CHECK(!t.Update(true, false, false, 1, 2));
  // Leaving for longer than the gap and coming back is a new visit.
  for (int i = 0; i < 10; ++i) t.Update(false, false, false, 1, 2);
  CHECK(!t.Update(true, false, false, 1, 2));
  CHECK(t.Update(true, false, false, 1, 2));
  // Suppressed (a settings overlay) holds it off without spending the visit.
  PairingTrigger s(PairingTriggerConfig{PairingPolicy::kEveryEntry, 10, 1});
  CHECK(!s.Update(true, false, true, 1, 2));
  CHECK(s.Update(true, false, false, 1, 2));

  // kWhenChanged: no re-ask while nothing changed; asks again when a controller appears or the player count changes.
  PairingTrigger w(PairingTriggerConfig{PairingPolicy::kWhenChanged, 3, 1});
  CHECK(w.Update(true, false, false, 0xAA, 2));
  w.OnAppletClosed(PairingResult::kConfirmed, 0xBB);
  auto revisit = [&](uint64_t sig, int humans) {
    for (int i = 0; i < 3; ++i) w.Update(false, false, false, sig, humans);
    return w.Update(true, false, false, sig, humans);
  };
  CHECK(!revisit(0xBB, 2));
  CHECK(revisit(0xCC, 2));  // controller set changed
  w.OnAppletClosed(PairingResult::kConfirmed, 0xCC);
  CHECK(revisit(0xCC, 4));  // more players wanted
  w.OnAppletClosed(PairingResult::kConfirmed, 0xCC);
  CHECK(!revisit(0xCC, 4));
  w.Invalidate();
  CHECK(revisit(0xCC, 4));  // explicit "Controllers" menu item

  PairingTrigger once(PairingTriggerConfig{PairingPolicy::kOncePerSession, 2, 1});
  CHECK(once.Update(true, false, false, 1, 2));
  for (int i = 0; i < 2; ++i) once.Update(false, false, false, 1, 2);
  CHECK(!once.Update(true, false, false, 9, 4));
}

// The reported Street12-NX bug: three or four of L, R, ZL, ZR opened the applet. In nxci nothing reads buttons to open
// it; this exhausts every shoulder/trigger combination, in menus and in gameplay, through the full input path.
static void TestShoulderCombosNeverPair() {
  PairingTrigger t(PairingTriggerConfig{PairingPolicy::kEveryEntry, 2, 1});
  ContextMapper<1> m;
  const uint64_t sh[4] = {kSwL, kSwR, kSwZL, kSwZR};
  for (int ctx = 0; ctx < 2; ++ctx) {
    m.Request(ctx ? Context::kGameplay : Context::kMenu);
    for (int combo = 1; combo < 16; ++combo) {
      uint64_t held = 0;
      for (int i = 0; i < 4; ++i)
        if (combo & (1 << i)) held |= sh[i];
      for (int f = 0; f < 30; ++f) {
        const OrigMask o = m.Map(0, held);
        CHECK(!t.Update(false, ctx == 1, false, 1, 1));  // not on the pairing screen: never
        // the game still receives every shoulder/trigger (none is swallowed by a shortcut)
        CHECK(((o & Bit(OrigButton::kShoulderL)) != 0) == ((held & kSwL) != 0));
        CHECK(((o & Bit(OrigButton::kTriggerR)) != 0) == ((held & kSwZR) != 0));
      }
    }
  }
}

static void TestSlots() {
  PlayerSlotTable t;
  t.Configure(4, 1000);
  std::array<SourceState, kSourceCount> s{};
  std::array<uint8_t, kMaxPlayers> ev{};
  // Docked: No1..No4 -> P1..P4; Handheld ignored even if reported.
  s[0].connected = true;
  s[1].connected = s[3].connected = true;
  t.Update(ConsoleMode::kDocked, s, 0, ev);
  CHECK(t.Player(0).source == 1 && t.Player(0).present && (ev[0] & kEvConnected));
  CHECK(!t.Player(1).present && t.Player(1).source == kNoSource);  // No2 absent: P2 empty, P3 keeps its LED number
  CHECK(t.Player(2).source == 3);
  // Handheld: Handheld -> P1, No1 -> P2 (independent: never merged into P1).
  PlayerSlotTable h;
  h.Configure(4, 1000);
  s = {};
  s[0].connected = true;
  s[1].connected = true;
  h.Update(ConsoleMode::kHandheld, s, 0, ev);
  CHECK(h.Player(0).source == 0 && h.Player(1).source == 1);
  // No duplicates anywhere.
  for (int a = 0; a < 4; ++a)
    for (int b = a + 1; b < 4; ++b)
      CHECK(h.Player(a).source == kNoSource || h.Player(a).source != h.Player(b).source);
  // Grace: a 500 ms drop-out is invisible; 1000 ms is a disconnect.
  s[1].connected = false;
  h.Update(ConsoleMode::kHandheld, s, 100, ev);
  CHECK(!h.Player(1).present && h.Player(1).reserved && ev[1] == 0);
  s[1].connected = true;
  h.Update(ConsoleMode::kHandheld, s, 600, ev);
  CHECK(h.Player(1).present && ev[1] == 0);
  s[1].connected = false;
  h.Update(ConsoleMode::kHandheld, s, 700, ev);
  h.Update(ConsoleMode::kHandheld, s, 1700, ev);
  CHECK(!h.Player(1).reserved && (ev[1] & kEvDisconnected));
  // Docking mid-session: P1 moves from Handheld to No1 (source change, no disconnect blip).
  PlayerSlotTable d;
  d.Configure(4, 1000);
  s = {};
  s[0].connected = true;
  d.Update(ConsoleMode::kHandheld, s, 0, ev);
  s[0].connected = false;
  s[1].connected = true;
  d.Update(ConsoleMode::kDocked, s, 16, ev);
  CHECK(d.Player(0).source == 1 && (ev[0] & kEvSourceChanged) && !(ev[0] & kEvDisconnected));
  // Lock: no new players mid-match; a lost seat is kept and reported once; its return is a reconnect.
  PlayerSlotTable l;
  l.Configure(4, 500);
  s = {};
  s[1].connected = true;
  l.Update(ConsoleMode::kDocked, s, 0, ev);
  l.Lock(true);
  s[2].connected = true;
  l.Update(ConsoleMode::kDocked, s, 10, ev);
  CHECK(!l.Player(1).present && l.Player(1).source == kNoSource);
  s[1].connected = false;
  l.Update(ConsoleMode::kDocked, s, 20, ev);
  l.Update(ConsoleMode::kDocked, s, 600, ev);
  CHECK((ev[0] & kEvDisconnected) && l.Player(0).reserved);
  l.Update(ConsoleMode::kDocked, s, 900, ev);
  CHECK(ev[0] == 0);  // reported once
  s[1].connected = true;
  l.Update(ConsoleMode::kDocked, s, 1000, ev);
  CHECK(l.Player(0).present && (ev[0] & kEvConnected));
  // Eight players.
  PlayerSlotTable e;
  e.Configure(8, 1000);
  s = {};
  for (int i = 1; i <= 8; ++i) s[i].connected = true;
  e.Update(ConsoleMode::kTabletop, s, 0, ev);
  CHECK(e.PresentCount() == 8 && e.Player(7).source == 8);
  e.Configure(2, 1000);
  CHECK(e.NaturalPlayer(ConsoleMode::kDocked, 3) == -1);  // No3 plays no part in a 2-player game
}

static void TestSideways() {
  // Left Joy-Con sideways: its Down arrow is the right face button (A), stick turned a quarter.
  SidewaysResult r = OrientSideways(ClassifySingleJoyCon(1u << 3), kSwDown | kSwLeftSL | kSwMinus, Stick{0, 32767}, {});
  CHECK(r.buttons == (kSwA | kSwZL | kSwPlus));
  CHECK(r.left.x == -32767 && r.left.y == 0);
  // Right Joy-Con: X is the right face button, its stick becomes the left stick.
  r = OrientSideways(ClassifySingleJoyCon(1u << 4), kSwX | kSwRightSR | kSwStickR, {}, Stick{32767, 0});
  CHECK(r.buttons == (kSwA | kSwZR | kSwStickL));
  CHECK(r.left.x == 0 && r.left.y == -32767 && r.right.x == 0);
  CHECK(ClassifySingleJoyCon((1u << 2) | (1u << 3)) == SingleJoyCon::kNone);  // a pair is not single
  r = OrientSideways(SingleJoyCon::kNone, kSwB, Stick{5, 6}, Stick{7, 8});
  CHECK(r.buttons == kSwB && r.left.x == 5 && r.right.y == 8);
}

static void TestNeutralGate() {
  NeutralGate g;
  g.Arm(kSwA, 1000, 120);  // A closed the applet and is still down
  uint64_t held = kSwA;
  Stick l{20000, 0}, r{};
  g.Filter(held, l, r, 1010);
  CHECK(held == 0 && l.x == 0);
  held = kSwA | kSwB;  // B pressed during the minimum time: also held back until released
  l = Stick{20000, 0};
  g.Filter(held, l, r, 1050);
  CHECK(held == 0);
  held = kSwA | kSwB | kSwX;  // after the minimum time: X is new and passes, A/B still held -> blocked
  l = Stick{20000, 0};
  g.Filter(held, l, r, 1200);
  CHECK(held == kSwX && l.x == 0);  // stick still pushed since return: blocked
  held = 0;
  l = Stick{};
  g.Filter(held, l, r, 1220);
  held = kSwA;
  l = Stick{20000, 0};
  g.Filter(held, l, r, 1230);
  CHECK(held == kSwA && l.x == 20000 && !g.Active());

  // Sideways Joy-Con: the backend arms the gate with ORIENTED bits, the same bits Filter() later sees. The left
  // Joy-Con's raw Down is its A; armed oriented, the confirming press stays hidden after the minimum time.
  const uint64_t raw = kSwDown;  // the press that confirmed the applet, still held
  const SidewaysResult o = OrientSideways(SingleJoyCon::kLeft, raw, {}, {});
  NeutralGate s;
  s.Arm(o.buttons, 0, 120);
  held = o.buttons;
  l = r = Stick{};
  s.Filter(held, l, r, 500);
  CHECK(held == 0);  // still blocked until released
  NeutralGate wrong;  // what arming with RAW bits did: the held A leaks through
  wrong.Arm(raw, 0, 120);
  held = o.buttons;
  wrong.Filter(held, l, r, 500);
  CHECK(held == kSwA);
}

static void TestOriginalXbox() {
  // White/Black are aliases of the shoulder roles: tables keep 16 entries, Xbox 360 labels are unchanged.
  CHECK(kXboxWhite == OrigButton::kShoulderL && kXboxBlack == OrigButton::kShoulderR);
  CHECK(!std::strcmp(OrigLabel(OrigPlatform::kXbox, kXboxWhite), "White"));
  CHECK(!std::strcmp(OrigLabel(OrigPlatform::kXbox, kXboxBlack), "Black"));
  CHECK(!std::strcmp(OrigLabel(OrigPlatform::kXbox360, OrigButton::kShoulderL), "LB"));
  CHECK(!std::strcmp(OrigLabel(OrigPlatform::kPlayStation, OrigButton::kShoulderR), "R1"));
  const BindingTable pos = BindingTable::Positional();
  CHECK(pos[kXboxWhite] == kSwL && pos[kXboxBlack] == kSwR && pos.IsBijective());
  CHECK(!std::strcmp(ResolvePrompt(pos, kXboxBlack, PromptStyle::kNintendo).label, "R"));
}

static void TestSettings() {
  const char* path = "nxci_test_settings.ini";
  std::remove(path);
  SettingsStore s;
  CHECK(!s.Load(path));
  CHECK(s.Style() == PromptStyle::kUnset);  // first launch
  s.SetStyle(PromptStyle::kOriginal);
  s.Set("controller_pairing_policy", "when_changed");
  CHECK(s.Save(path));
  CHECK(s.Save(path));  // replacing an existing file works
  SettingsStore r;
  CHECK(r.Load(path) && r.Style() == PromptStyle::kOriginal);
  CHECK(!std::strcmp(r.Get("controller_pairing_policy", ""), "when_changed"));
  // A power cut after the old file was removed but before the rename: only the .tmp exists, and it is used.
  std::rename(path, "nxci_test_settings.ini.tmp");
  SettingsStore t;
  CHECK(t.Load(path) && t.Style() == PromptStyle::kOriginal);
  std::remove("nxci_test_settings.ini.tmp");
  PromptChoiceScreen c;
  CHECK(!c.Update(kSwRight) && c.Focus() == PromptStyle::kOriginal);
  CHECK(!c.Update(kSwB) && c.Focus() == PromptStyle::kOriginal);  // B does nothing here
  CHECK(c.Update(kSwA));
}

static void TestActionTable() {
  // FIFA-Street-like example: the original game's presets bind actions to original buttons.
  enum { kPass, kShoot, kLob, kSprint, kN };
  ActionTable<kN, 2> t{{{{"pass", "Pass", Context::kGameplay},
                         {"shoot", "Shoot", Context::kGameplay},
                         {"lob", "Lob", Context::kGameplay},
                         {"sprint", "Sprint", Context::kGameplay}}},
                       {"Classic", "Alternate"},
                       {{{OrigButton::kFaceBottom, OrigButton::kFaceRight, OrigButton::kFaceLeft, OrigButton::kTriggerR},
                         {OrigButton::kFaceLeft, OrigButton::kFaceTop, OrigButton::kFaceBottom, OrigButton::kTriggerR}}}};
  const BindingTable play = BindingTable::Positional();
  CHECK(t.Physical(0, kPass, play) == kSwB);   // Xbox A pass -> Switch B (same bottom place)
  CHECK(t.Physical(0, kShoot, play) == kSwA);
  CHECK(t.Physical(1, kShoot, play) == kSwX);  // preset change moves the described button too
  CHECK(t.Physical(1, kSprint, play) == kSwZR);
}

// Optional stick-range normalisation and tap / flick latching (nxci/stick.h): off by default, then each feature.
static RingSample Rs(uint64_t sn, uint64_t buttons, Stick l = {}, Stick r = {}) { return RingSample{sn, buttons, l, r}; }

static void TestStickOptions() {
  const StickOptions def;
  CHECK(def.outer_ring_pct == 0 && !def.latch_taps && !def.latch_flicks_left && !def.latch_flicks_right);
  CHECK(!def.Any() && !def.AnyLatch());

  // Outer ring: off at 0 and 100; 88 % reads as full tilt; direction kept; capped; 1..49 act as 50.
  const Stick s{12000, -5000};
  CHECK(NormalizeOuterRing(s, 0).x == s.x && NormalizeOuterRing(s, 100).y == s.y);
  CHECK(NormalizeOuterRing(Stick{28835, 0}, 88).x == 32767);         // 88 % of 32767 -> full tilt
  CHECK(NormalizeOuterRing(Stick{0, -16000}, 88).y == -18182);      // 16000 / 0.88
  const Stick d = NormalizeOuterRing(Stick{10000, 10000}, 88);
  CHECK(d.x == d.y && d.x == 11364);                                // the angle is unchanged
  const Stick full = NormalizeOuterRing(Stick{23170, 23170}, 88);   // already at the rim: capped, not past it
  CHECK(StickRadius2(full) <= int64_t(32767) * 32767 + 32767 && full.x == full.y);
  CHECK(NormalizeOuterRing(Stick{}, 88).x == 0 && NormalizeOuterRing(Stick{}, 88).y == 0);
  CHECK(NormalizeOuterRing(Stick{10000, 0}, 20).x == 20000);        // 20 is taken as 50
  StickOptions ring;
  ring.outer_ring_pct = 88;
  CHECK(ring.Any() && !ring.AnyLatch());

  // Defaults: a latch that is never enabled changes nothing, whatever the ring holds.
  {
    InputLatch l;
    RingSample a[] = {Rs(1, 0)};
    l.ObserveRing(a, 1, def);
    RingSample b[] = {Rs(2, kSwA, {}, Stick{30000, 0}), Rs(3, 0)};
    l.ObserveRing(b, 2, def);
    uint64_t held = 0;
    Stick left{100, 0}, right{};
    l.Resolve(held, left, right, def);
    CHECK(held == 0 && left.x == 100 && right.x == 0);
  }

  StickOptions taps;
  taps.latch_taps = true;
  {
    InputLatch l;
    uint64_t held = 0;
    Stick a{}, b{};
    RingSample first[] = {Rs(10, kSwA), Rs(11, 0)};  // the first ring only primes: no stale tap at start-up
    l.ObserveRing(first, 2, taps);
    CHECK(l.Primed());
    l.Resolve(held, a, b, taps);
    CHECK(held == 0);
    RingSample ring[] = {Rs(14, 0), Rs(13, kSwA | kSwZR), Rs(12, 0)};  // newest first, as libnx returns them
    l.ObserveRing(ring, 3, taps);
    held = 0;
    l.Resolve(held, a, b, taps);
    CHECK(held == (kSwA | kSwZR));                   // the tap made between two frames is seen for one frame
    l.ObserveRing(ring, 3, taps);                    // the same samples again: already seen, not a second tap
    held = 0;
    l.Resolve(held, a, b, taps);
    CHECK(held == 0);
    // A button held at the last frame and released since is a release, not a tap.
    RingSample hold[] = {Rs(15, kSwB)};
    l.ObserveRing(hold, 1, taps);
    held = kSwB;
    l.Resolve(held, a, b, taps);
    RingSample release[] = {Rs(16, kSwB), Rs(17, 0)};
    l.ObserveRing(release, 2, taps);
    held = 0;
    l.Resolve(held, a, b, taps);
    CHECK(held == 0);
    // Reset (the applet closed, the source went away): the ring is primed again before anything is latched.
    l.Reset();
    RingSample after[] = {Rs(20, kSwA), Rs(21, 0)};
    l.ObserveRing(after, 2, taps);
    held = 0;
    l.Resolve(held, a, b, taps);
    CHECK(held == 0 && l.Primed());
  }

  StickOptions flick;
  flick.latch_flicks_right = true;
  {
    InputLatch l;
    uint64_t held = 0;
    Stick left{}, right{};
    RingSample p[] = {Rs(1, 0)};
    l.ObserveRing(p, 1, flick);
    l.Resolve(held, left, right, flick);
    // Out and back between two frames: the game sees the peak once, then neutral.
    RingSample f[] = {Rs(2, 0, Stick{25000, 0}, Stick{-26000, 3000}), Rs(3, 0, {}, Stick{-12000, 1000}), Rs(4, 0)};
    l.ObserveRing(f, 3, flick);
    left = right = Stick{};
    l.Resolve(held, left, right, flick);
    CHECK(right.x == -26000 && right.y == 3000);
    CHECK(left.x == 0);                              // the left stick's flick is not latched (only the right is on)
    left = right = Stick{};
    l.Resolve(held, left, right, flick);
    CHECK(right.x == 0 && right.y == 0);
    // Too small for a flick (below 55 %).
    RingSample small[] = {Rs(5, 0, {}, Stick{15000, 0}), Rs(6, 0)};
    l.ObserveRing(small, 2, flick);
    right = Stick{};
    l.Resolve(held, left, right, flick);
    CHECK(right.x == 0);
    // Mid-return: peak 30000 against 20000 now (1.5x) is a flick; against 28000 (1.07x) it is just the stick moving.
    RingSample mid[] = {Rs(7, 0, {}, Stick{0, 30000}), Rs(8, 0, {}, Stick{0, 20000})};
    l.ObserveRing(mid, 2, flick);
    right = Stick{0, 20000};
    l.Resolve(held, left, right, flick);
    CHECK(right.y == 30000);
  }
  {
    InputLatch l;
    uint64_t held = 0;
    Stick left{}, right{};
    RingSample p[] = {Rs(1, 0)};
    l.ObserveRing(p, 1, flick);
    l.Resolve(held, left, right, flick);
    RingSample still[] = {Rs(2, 0, {}, Stick{30000, 0}), Rs(3, 0, {}, Stick{28000, 0})};
    l.ObserveRing(still, 2, flick);
    right = Stick{28000, 0};
    l.Resolve(held, left, right, flick);
    CHECK(right.x == 28000);                         // still pushed: the current position, not the peak
    // Held at the last frame: a peak and a return before this frame is not taken (no stale peak while holding).
    RingSample back[] = {Rs(4, 0, {}, Stick{32000, 0}), Rs(5, 0)};
    l.ObserveRing(back, 2, flick);
    right = Stick{};
    l.Resolve(held, left, right, flick);
    CHECK(right.x == 0);
  }
  {
    // With the outer ring on, the flick's peak is normalised like the stick itself.
    StickOptions both = flick;
    both.outer_ring_pct = 88;
    InputLatch l;
    uint64_t held = 0;
    Stick left{}, right{};
    RingSample p[] = {Rs(1, 0)};
    l.ObserveRing(p, 1, both);
    l.Resolve(held, left, right, both);
    RingSample f[] = {Rs(2, 0, {}, Stick{22000, 0}), Rs(3, 0)};
    l.ObserveRing(f, 2, both);
    right = Stick{};
    l.Resolve(held, left, right, both);
    CHECK(right.x == 25000);                         // 22000 / 0.88
    right = Stick{8800, 0};
    l.Resolve(held, left, right, both);
    CHECK(right.x == 10000);
  }
}

int main() {
  TestTables();
  TestPrompts();
  TestContextMapper();
  TestConsoleMode();
  TestPairingTrigger();
  TestShoulderCombosNeverPair();
  TestSlots();
  TestSideways();
  TestNeutralGate();
  TestOriginalXbox();
  TestSettings();
  TestActionTable();
  TestStickOptions();
  std::printf("nxci host tests: %d passed, %d failed\n", g_pass, g_fail);
  return g_fail ? 1 : 0;
}
