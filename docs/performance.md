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
* **Latching (decision for 0.2: kept out of the core).** At 30 fps, a press made and released between two game reads can be missed, and so can a right-stick flick (a skill move). Street12-NX reads HID's sample ring (`hidGetNpadStates*`, up to 16 samples) and holds any press seen since the last read until the next frame. nxci's `Update()` reads only the latest state (`padUpdate`), and **does not latch**, because:
  * the ring is read per style (`hidGetNpadStatesFullKey/Handheld/JoyDual/JoyLeft/JoyRight`), with sampling-number bookkeeping per source; that is new Switch-only code that cannot be tested on the PC and has no hardware evidence yet with nxci;
  * a latched press reaches the game as `held` for one extra frame, which changes timing for games that measure hold length (charge shots, sprint taps). Whether that is right depends on the game;
  * at 60 fps a deliberate tap (typically 50 ms or longer) spans at least two frames and is not lost.

  When to add it: the game reads input at 30 fps or less **and** has timing-critical taps or flicks. Do it in your port's copy, or as an optional, default-off `ManagerConfig` flag in a later nxci version: per source, read up to 16 states, keep those whose `sampling_number` is newer than the last one seen, OR their buttons into `held` for this frame, and keep the stick sample of largest magnitude for flicks. Validate it on hardware before shipping ([hardware item 25](../references/hardware-validation-items.md)). The design is Street12-NX's (its SDK layer is BSD-3-Clause); reimplement it rather than copying GPL app code.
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
