# Performance and reliability

Status: draft. The figures below are from source inspection and object size. No hardware profile has been made.

## Budget

| Item | nxci | Notes |
|---|---|---|
| Per-frame HID reads | 9 × `padUpdate` | Reads from HID shared memory; no IPC |
| Allocation | none after `Init` | `PadState` storage is static; all tables are `std::array` |
| Per-frame mapping | 16 AND/OR per player | `BindingTable::MapToOriginal` |
| Logging | only on state changes, and only if `cfg.log` is set | Nothing per frame |
| Applet | blocks only when the game asks, from a menu | Never during play |
| Settings I/O | only on change | Crash-safe write: tmp file, remove, rename |
| Backend object size | 4.3 KB text, 0.5 KB bss | devkitA64 16.1, `-O2` |

## Rules for frame-paced ports

* Call `Update()` **once per frame, at the frame boundary**, then serve every game read from the cached state. Polling HID inside every guest `XInputGetState` call costs more and gives different presses to different readers in one frame. Street12-NX polls per read and needed `input_switch_latch_presses` to recover the presses it lost.
* **Stick range and latching: optional, off by default** (`ManagerConfig::stick`, `include/nxci/stick.h`; maintainer decision 2026-12-25, after testing Street12-NX v1.0.0's right-stick fix on a Switch OLED). A default `ManagerConfig` behaves exactly as before: `Update()` reads only the latest state (`padUpdate`) and passes the sticks through unchanged.

  | Option (`StickOptions`) | Default | What it does |
  |---|---|---|
  | `outer_ring_pct` | `0` (off) | Scales each stick's radius so this % of full scale reads as full tilt (both sticks; the direction is kept; capped at 32767). 50–99 are used as given, 1–49 as 50, 100+ as off. Street12-NX uses 88. |
  | `latch_taps` | `false` | A button pressed **and** released between two `Update()`s is reported held for one frame, so `pressed` fires once. |
  | `latch_flicks_left`, `latch_flicks_right` | `false` | A flick out and back between two `Update()`s is reported at its peak for one frame. |
  | `flick_far_pct`, `flick_near_pct` | `55`, `30` | The peak must reach `far`, starting from a stick at most `near` at the previous frame (clamped at `Init`: far 10–100, near up to far − 5). |

  How it works. With any latch on, `Update()` also reads each connected source's HID sample ring (libnx `hidGetNpadStates*`, up to 16 of the 17 samples, newest first), with the same style choice as `padUpdate()`: Handheld for the handheld source; SystemExt, FullKey, JoyDual, JoyLeft or JoyRight for No1–No8. Each sample is turned like the live state (sideways Joy-Cons), and `InputLatch` keeps only samples whose `sampling_number` is newer than the last one seen. The first ring after a reset only notes where the ring is, so nothing stale is latched at start-up, after a reconnect, or after the controller applet (the latches restart before the post-applet `Update()`, so presses made inside the applet never arrive as taps). A flick is taken only when the stick was near neutral at the previous frame and is reported when the stick is back near neutral or well on its way back (peak ≥ 1.2× the current radius), so a held stick or a circle never latches a stale peak. No allocation; the ring buffers are on the stack (about 1.2 KB).

  When to enable:

  * `outer_ring_pct`: the original game has a large stick dead zone or a rescale after it, so full tilt on a Switch stick does not reach the game's maximum (FIFA Street: 26.5 % then quadratic). Measure the rim on hardware; start near 88.
  * `latch_taps` / `latch_flicks_*`: the game reads input at 30 fps or less **and** has quick taps or flicks (skill moves, dodge taps). At 60 fps a deliberate tap (50 ms or longer) spans two frames and needs no latch.

  Limits. A latched tap reaches the game as `held` for one frame, which can matter for games that time hold length (charge shots). A button held at the last frame, released and pressed again before this one is not recovered. Two taps of one button in consecutive frame gaps read as one press. Validate on hardware before shipping ([hardware items 25 and 28](../references/hardware-validation-items.md)).

  Evidence. On a Switch OLED, Street12-NX's right-stick skill moves failed and its logs showed 0 flicks latched in 9 minutes. There were two causes: its driver polled HID on every guest call and the non-read calls cleared the latch (nxci's once-per-frame `Update()` cannot have this bug), and the game's dead zone crushed the Switch sticks' rim. Its fix (outer ring 88 % plus a right-stick flick tracker) was then tested by the maintainer on the OLED ([Street12-NX.md](../references/Street12-NX.md#v100-2026-12-25-controller-changes)). That is H evidence for Street12-NX, not for nxci: nxci's implementation is written independently (BSD-3-Clause, no GPL code) and has PC tests only (A).
* **No texture uploads at bind time.** Upload replacement and variant textures once; switch descriptors or fetch constants per bind.
* **No locks on the render path.** Street12-NX's glyph swapper reads lock-free arrays published with release/acquire counters.
* **Keep the applet off the game thread's critical section** (see [controller-pairing.md](controller-pairing.md) §6).
* **Image repair at load time, not per frame.** Barnyard-NX inpaints each loading card once, when the card's texture library loads: 638×477 pixels, with relaxation passes over the masked runs only. Each frame it only draws the glyph overlay. Measure any such pass on hardware. It extends the loading screen, so keep it below one frame or move it to a worker thread.
* **Rumble.** HID vibration calls are IPC. Send them from a worker thread (Street12-NX's `RumbleSender`) and only when the value changes.

## Reliability

* Grace period for drop-outs, with neutral input meanwhile.
* The neutral gate after the applet.
* `applet_busy_` guards against re-entry.
* Atomic settings writes. Load falls back to `<path>.tmp` after a power cut mid-save.
* No dependence on wall-clock time for screen visits (frame counts), so HOME or applet suspension does not fake a "new visit".
