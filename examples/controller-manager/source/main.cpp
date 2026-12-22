// SPDX-License-Identifier: BSD-3-Clause
// nxci-test: a console NRO that exercises the nxci Switch backend on hardware. It is a TEST HARNESS, not a game.
//
//   Up/Down   pick a menu row              A  activate          B  back out of "gameplay"
//   rows: [Open Controllers (explicit menu item)] [Enter pairing screen] [Enter gameplay] [Players: N] [Lock seats]
//   +  quit (any player)
//
// While "in gameplay", hold any combination of L R ZL ZR: the screen counts frames in which 3+ were held and shows
// that the applet was NOT opened (the Street12-NX regression check). Results are also logged to sdmc:/nxci-test.log.
#include <cstdio>

#include <switch.h>

#include <nxci_switch/controller_manager.h>

using namespace nxci;

static FILE* g_log = nullptr;
static void LogLine(const char* line) {
  if (g_log) {
    std::fprintf(g_log, "%s\n", line);
    std::fflush(g_log);
  }
}

static void PrintButtons(uint64_t m) {
  static const uint64_t kOrder[] = {kSwA, kSwB, kSwX, kSwY, kSwL, kSwR, kSwZL, kSwZR, kSwPlus, kSwMinus,
                                    kSwStickL, kSwStickR, kSwUp, kSwDown, kSwLeft, kSwRight};
  for (uint64_t b : kOrder)
    if (m & b) std::printf("%s ", SwitchLabel(b));
}

static const char* StyleName(uint32_t s) {
  if (s & HidNpadStyleTag_NpadHandheld) return "Handheld";
  if (s & HidNpadStyleTag_NpadFullKey) return "Pro Controller";
  if (s & HidNpadStyleTag_NpadJoyDual) return "Joy-Con pair";
  if (s & HidNpadStyleTag_NpadJoyLeft) return "Joy-Con (L) sideways";
  if (s & HidNpadStyleTag_NpadJoyRight) return "Joy-Con (R) sideways";
  return s ? "other" : "-";
}

int main(int, char**) {
  consoleInit(nullptr);
  g_log = std::fopen("sdmc:/nxci-test.log", "a");
  nx::ControllerManager mgr;
  nx::ManagerConfig cfg;
  cfg.max_players = 8;
  cfg.log = LogLine;
  if (!mgr.Init(cfg)) {
    std::printf("ControllerManager::Init failed\n");
    consoleUpdate(nullptr);
    svcSleepThread(3000000000ull);
    consoleExit(nullptr);
    return 1;
  }
  PairingTrigger trigger(PairingTriggerConfig{PairingPolicy::kWhenChanged, 60, 2});
  int row = 0, wanted_players = 2;
  bool on_pairing_screen = false, gameplay = false, locked = false;
  uint32_t shoulder3_frames = 0, applets_from_trigger = 0, applets_from_menu = 0;
  const char* last = "-";

  while (appletMainLoop()) {
    mgr.Update();
    // Menu input: any present player navigates (A confirm, B back), as Nintendo's menus do.
    uint64_t pressed = 0, held = 0;
    for (int p = 0; p < mgr.MaxPlayers(); ++p) {
      pressed |= mgr.Player(p).pressed;
      held |= mgr.Player(p).held;
    }
    if (pressed & kSwPlus) break;
    if (gameplay) {
      if (__builtin_popcountll(held & kSwShoulders) >= 3) ++shoulder3_frames;
      if (pressed & kSwB) gameplay = false;
    } else {
      if (pressed & kSwUp) row = (row + 4) % 5;
      if (pressed & kSwDown) row = (row + 1) % 5;
      if (pressed & kSwB) on_pairing_screen = false;
      if (pressed & kSwA) {
        if (row == 0) {  // explicit menu item: always allowed
          trigger.Invalidate();
          nx::PairingRequest req;
          req.humans_wanted = wanted_players;
          const nx::PairingOutcome o = mgr.ShowPairingApplet(req);
          trigger.OnAppletClosed(o.result, mgr.ConnectionSignature());
          last = o.result == PairingResult::kConfirmed ? "confirmed" : o.result == PairingResult::kCancelled ? "cancelled" : "failed";
          ++applets_from_menu;
        } else if (row == 1) {
          on_pairing_screen = true;
        } else if (row == 2) {
          gameplay = true;
          on_pairing_screen = false;
        } else if (row == 3) {
          wanted_players = wanted_players % mgr.MaxPlayers() + 1;
        } else {
          locked = !locked;
          mgr.LockPlayers(locked);
        }
      }
    }
    if (trigger.Update(on_pairing_screen, gameplay, false, mgr.ConnectionSignature(), wanted_players)) {
      nx::PairingRequest req;
      req.humans_wanted = wanted_players;
      req.explain = {"Player 1", "Player 2", "Player 3", "Player 4", "Player 5", "Player 6", "Player 7", "Player 8"};
      const nx::PairingOutcome o = mgr.ShowPairingApplet(req);
      trigger.OnAppletClosed(o.result, mgr.ConnectionSignature());
      last = o.result == PairingResult::kConfirmed ? "confirmed" : o.result == PairingResult::kCancelled ? "cancelled" : "failed";
      ++applets_from_trigger;
    }

    consoleClear();
    std::printf("nxci-test (draft)   mode: %s   signature: %016llx\n\n", ConsoleModeName(mgr.Mode()),
                (unsigned long long)mgr.ConnectionSignature());
    static const char* kRows[] = {"Open Controllers (menu item)", "Enter pairing screen", "Enter gameplay",
                                  "Players wanted", "Lock seats (match)"};
    for (int i = 0; i < 5; ++i) {
      std::printf("%s %s", i == row && !gameplay ? ">" : " ", kRows[i]);
      if (i == 3) std::printf(": %d", wanted_players);
      if (i == 4) std::printf(": %s", locked ? "on" : "off");
      std::printf("\n");
    }
    std::printf("\nstate: %s%s   last applet: %s   opened by trigger %u, by menu %u\n",
                gameplay ? "GAMEPLAY (B leaves)" : "menu", on_pairing_screen ? " / pairing screen" : "", last,
                applets_from_trigger, applets_from_menu);
    std::printf("frames with 3+ of L/R/ZL/ZR held in gameplay: %u (applet must stay closed)\n\n", shoulder3_frames);
    for (int p = 0; p < mgr.MaxPlayers(); ++p) {
      const nx::PlayerInput& in = mgr.Player(p);
      char src[16] = "-";
      if (in.source == 0) std::snprintf(src, sizeof src, "Handheld");
      else if (in.source > 0) std::snprintf(src, sizeof src, "No%d", in.source);
      std::printf("P%d %-7s %-8s %-20s L(%6d,%6d) R(%6d,%6d) ", p + 1, in.present ? "present" : "-", src,
                  StyleName(in.style), in.left.x, in.left.y, in.right.x, in.right.y);
      PrintButtons(in.held);
      std::printf("\n");
    }
    std::printf("\n+ quits. Prompts: menu A = Switch A; gameplay prompts would show the positional button.\n");
    consoleUpdate(nullptr);
  }
  mgr.Shutdown();
  if (g_log) std::fclose(g_log);
  consoleExit(nullptr);
  return 0;
}
