// SPDX-License-Identifier: BSD-3-Clause
// Opening the controller applet from GAME STATE (never from a button combination). Switch-only (libnx).
//
// Three ways a port learns "the player is on the pairing screen", best first:
//   a) decompilation / source port: the screen's own enter/exit code calls NxciOnScreen().
//   b) static recompilation: hook the game's screen-transition function (WOTW-NX hooks its front-end mode transition;
//      the transition target says "Quick Game / Tournament -> player setup").
//   c) no code hook available: a texture only that screen binds (Street12-NX's Select Sides controller icon, by content
//      hash) seen this frame. Works, but an overlay that hides the screen for long enough counts as leaving it; pass
//      `suppressed` while your own overlays are open.
// The trigger itself (nxci::PairingTrigger) never fires during gameplay and never reads buttons.
#include <nxci/pairing.h>
#include <nxci_switch/controller_manager.h>

namespace game {  // ---- game-specific hooks: replace with the real state -------------------------------------------
bool on_select_side = false;    // set by (a), (b) or (c) above
bool match_live = false;        // true from kick-off to the final whistle, pause menu included
bool overlay_open = false;      // port overlays, the software keyboard, another applet
int humans_on_select_side = 0;  // players the screen is about to set up, 0 = unknown
void ReassignPlayersFromControllers() {}  // re-read nxci players into the game's player slots
}  // namespace game

namespace {
nxci::nx::ControllerManager g_controllers;
nxci::PairingTrigger g_trigger(nxci::PairingTriggerConfig{nxci::PairingPolicy::kWhenChanged, 60, 2});
}  // namespace

// Once, at boot (after appletMainLoop is usable, before the first frame).
bool NxciInit(int game_max_players) {
  nxci::nx::ManagerConfig cfg;
  cfg.max_players = game_max_players;  // verified number of independent slots the game really has
  return g_controllers.Init(cfg);
}

// Once per frame, on the thread that feeds the game's input, at the frame boundary.
void NxciFrame() {
  g_controllers.Update();
  g_controllers.LockPlayers(game::match_live);
  for (int p = 0; p < g_controllers.MaxPlayers(); ++p)
    if (g_controllers.Events(p) & (nxci::kEvConnected | nxci::kEvDisconnected | nxci::kEvSourceChanged))
      game::ReassignPlayersFromControllers();
  if (g_trigger.Update(game::on_select_side, game::match_live, game::overlay_open, g_controllers.ConnectionSignature(),
                       game::humans_on_select_side)) {
    nxci::nx::PairingRequest req;
    req.humans_wanted = game::humans_on_select_side;
    req.explain = {"Home", "Away", "Home", "Away"};  // optional captions in the applet's player boxes
    const nxci::nx::PairingOutcome out = g_controllers.ShowPairingApplet(req);
    g_trigger.OnAppletClosed(out.result, g_controllers.ConnectionSignature());
    // Confirmed or cancelled, the player stays on Select Side with the controllers that are connected NOW
    // (enable_take_over_connection keeps the ones that were). Re-read the assignment either way.
    game::ReassignPlayersFromControllers();
  }
}

// An explicit "Controllers" entry in a multiplayer or settings menu (allowed at any menu, never mid-match).
void NxciOpenControllersMenuItem(int humans) {
  if (game::match_live) return;
  g_trigger.Invalidate();
  nxci::nx::PairingRequest req;
  req.humans_wanted = humans;
  const nxci::nx::PairingOutcome out = g_controllers.ShowPairingApplet(req);
  g_trigger.OnAppletClosed(out.result, g_controllers.ConnectionSignature());
  game::ReassignPlayersFromControllers();
}

// Recompilation frameworks (Street12-NX's pattern): the app layer calls a C symbol the Switch input driver defines; on
// the PC build the weak stub keeps it linking.
extern "C" void nxci_request_pairing(int humans) { NxciOpenControllersMenuItem(humans); }
