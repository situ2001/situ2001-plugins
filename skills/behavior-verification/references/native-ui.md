# Native UI geometry and input

Use the real target app when accessibility geometry, native windows, focus, or input routing is disputed.

## Independent geometry capture

- For placement that must avoid text, capture the target text bounds and read back the actual native popup frame after layout completes (computing an expected frame from placement inputs only tests arithmetic). Repeat paired captures if text or window state changes between reads.
- Record target build/executable, PID, window/element identity, selection/range, and capture order, plus whether the app was rebuilt or reloaded.
- Convert rectangles into one coordinate system (origin, axis direction, points vs. pixels, display frame, window-local offset) derived from the live display configuration—never copy a primary-screen height from an old run.
- For line-avoidance checks where zero-length caret bounds sit above the actual line (observed in Apple Notes), resolve the containing line via `AXLineForIndex → AXRangeForLine → AXBoundsForRange` and use caret bounds only for horizontal alignment. Missing range attributes leave the geometry claim unresolved.
- Save raw API values alongside overlap assertions, and distinguish live capture from rechecking a saved snapshot.

## Separate focus and input claims

| Claim | Useful evidence |
| --- | --- |
| App activation changed | Activation state or notifications across the operation |
| Foreground app stayed same | Frontmost app observations (plus event monitoring if transient switches matter) |
| Window stacking stayed same | Native window order before/after (plus continuous observation if needed) |
| Editor became first responder | Native responder identity or target equivalent |
| Injected text hit target editor | Distinctive marker read back from that editor, checking other candidate windows |
| Physical keyboard stayed with user's app | Separate physical typing check while the tested state is held |

Before/after snapshots miss intermediate focus switches; injected text does not prove physical keyboard routing; a missing blinking caret in a screenshot does not prove failed input.

## Isolate mechanism, then confirm in target app

For uncertain input APIs, use an owned disposable app with two distinguishable windows/editors to make wrong-window delivery observable, varying one condition at a time (e.g., cleared vs. established responder, event subtype, click/focus order). Confirm the relevant flow in the real target app before claiming compatibility, carrying forward unresolved fixture failures and respecting authorized draft/message boundaries.
