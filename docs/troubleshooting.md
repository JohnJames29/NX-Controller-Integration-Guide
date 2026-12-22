# Troubleshooting

| Symptom | Likely cause | Fix |
|---|---|---|
| The applet opens during a match | It is opened from a button shortcut, or `match_live` does not cover pause and replays | Remove shortcuts. Widen `match_live`. |
| The applet opens again and again on one screen | The visit detection flickers (marker texture not drawn every frame), or the policy is `kEveryEntry` with a short gap | Raise `reentry_gap_frames`. Use `kWhenChanged`. Pass `suppressed` while overlays are up. |
| The game starts with a button pressed after the applet | The confirm press leaked | Arm `NeutralGate` (done in `ShowPairingApplet`). Check that you read `pressed` from nxci, not raw HID. |
| The handheld player cannot be selected in the applet | Multi mode excludes the Handheld npad | Use single mode for one human (`PlanPairing` does), and keep handheld P1 outside the applet. |
| A second controller drives player 1 in handheld mode | Handheld and No1 merged in one `PadState` | One `PadState` per source |
| A player's number differs from the controller LEDs | Connection-order numbering | Use system numbering (`PlayerSlotTable`) |
| Sprint stays held after a controller drops | The last state is replayed during the grace period | Report neutral during the grace period (nxci does) |
| Menus confirm with B | The gameplay table is used in menus | `Request(Context::kMenu)` on every menu, including pause |
| A prompt shows A but B performs the action | The prompt is resolved with the wrong context table, or a static texture | `ResolvePrompt(gameplay_table, …)` for gameplay descriptions. Run `check_controls.py`. |
| The footer reads "A Back" on a controls page | The footer's glyph was swapped together with the action list | Footer rule: keep the menu letters for the footer's binds (Street12-NX) |
| A replacement prompt looks too big or blurry | The canvas was filled, or upscaled | `prompt_fit.py` with the original's box; use `Double`/`Vector` sources |
| Diagram callouts point between buttons | A stretched or unfitted picture | `diagram_fit.py`, then leaders or variants |
| A single Joy-Con stick is rotated wrongly | The hold type is not horizontal, or the rotation is applied twice | `hidSetNpadJoyHoldType(Horizontal)` before the applet; orient once (`OrientSideways`) |
| `padUpdate` aborts with 2345-0008 | HID was not initialised (custom `__appInit`) | `hidInitialize()` in `Init` (refcounted) |
| The applet fails while the keyboard is open | Only one library applet can run at a time | Close the inline software keyboard first |
