# Native source on a compatible host

For iOS/macOS source, prefer a focused macOS compile-and-run check when the full iOS app cannot build or launch: compile the original source and keep relevant Apple frameworks real. Move to an iOS simulator or device when iOS-only APIs, UIKit/WebKit behavior, app lifecycle, or entitlements decide the outcome.

## Build and isolate

- Trace the app entry to the subsystem and state the earliest untested app or device link.
- Compile original files directly (`clang` with ARC/blocks flags and linked frameworks for Objective-C; `swiftc` for Swift) rather than requiring a full Xcode app target.
- If imports pull in unavailable UI dependencies, copy the source unchanged into a uniquely named scratch build directory, supply minimal stub headers/adapters only for unrelated UIKit/WebKit/logger collaborators, and hash-verify the copy against the selected revision. Stop and use the target platform if shims start recreating the subsystem.
- Check API availability and `#if` conditional compilation before treating macOS results as iOS-equivalent.
- Run from an owned scratch working directory so native APIs that create relative files or persist state stay isolated, and inspect generated artifacts before cleanup.

## Observe and report

Compare a baseline against a nearby variation changing one consequential input/condition, observing the host's direct result, callback, metric, or side effect. Report the source revision/hash, compiler and linked frameworks, substituted boundaries, and the earliest untested app/device link.
