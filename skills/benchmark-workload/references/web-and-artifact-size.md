# Web delivery and artifact size

Use for route assets, transfer/readiness comparisons, or native libraries and packages.

## Route and interaction scope

Start from emitted route entry points, count static imports once, and group dynamic imports by the interaction/lifecycle trigger (note dynamic imports on mount still fetch during initial visit; verify via real user flow).

Keep four quantities separate:
- Raw emitted bytes and included file list.
- Locally compressed bytes (compressor, level, per-file vs. archive).
- Observed network transfer (encoding, cache state, runtime/external requests).
- Page readiness or interaction latency (completion event, browser, throttling).

A JS-only inventory omits HTML, CSS, fonts, images, headers, and data requests—measure readiness directly instead of projecting from JS bytes. For framework migrations, list functional differences alongside runtime swaps before attributing loading deltas.

## Native libraries and packages

Record a variant table with platform/arch, backend/features, toolchain, optimization profile, stripping, linking, exported entry points, and artifact identity; put raw, stripped, and compressed exact byte counts in separate columns. State packaged scope (single-arch lib, universal binary, APK/app, install footprint) and distributed vs. system dependencies.

Verify retained functionality on a reachable entry point that exercises the real engine/GPU/host path so dead-code elimination does not shrink scope artificially. Load and execute the exact measured artifact on available target platforms; keep static checks separate from unavailable target runtime validation, and note semantic/perf tradeoffs of size flags (e.g., abort vs. unwind).
