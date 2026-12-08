# React hooks and component behavior

Use a mounted React runtime for state, effects, callbacks, or cleanup. Static rendering skips effects, and calling a function component directly or stubbing hooks erases the lifecycle.

## Runtime and module fidelity

- Prefer the project's existing React Testing Library, hook harness, or supported component runner. Inspect the app's actual React version (monorepo roots can lag behind app packages) and resolve component, hooks, JSX runtime, and renderer to the same React instance.
- Keep reducers, stores, hooks, and child components involved in the question real. Replacing a native `View` with an inert host tag verifies handler/state behavior, not touch delivery, scrolling, layout, or the native bridge; capturing child props checks parent wiring, not the child.

## Driving transitions

Mount with required providers, use `act` and bounded async assertions, and read committed output after each update (do not reuse stale render closures unless testing stale callbacks). For a hook without a hook runner, mount a tiny host component that calls it.

Choose sequences that match the risk:

- Mount with existing data → refresh returns zero, empty, or error → verify resulting state.
- Start request A → change selection → start B → resolve B then A → verify A cannot overwrite B.
- Start action → invoke again while pending → resolve/reject → verify call count, retry, and UI.
- Mount → subscribe → trigger event → unmount → verify cleanup and no late side effect.

Use controlled promises (deferred resolve/reject) for races and duplicate-click protection (keep the first action pending while firing the second). Advance fake clocks through the renderer's update mechanism instead of turning timers into immediate callbacks; inert `requestAnimationFrame` stubs exclude frame-driven behavior.

## Fixtures, error boundaries, and DOM harnesses

- Record consequential request arguments and call counts, return responses that distinguish valid from invalid inputs, and use reported shapes (e.g., list item missing price followed by detail response).
- Unmount, create fresh stores/fixtures, and restore timers between cases. Keep unexpected React warnings visible; exercise the app's actual Strict Mode and dev/prod mode rather than turning Strict Mode off to hide duplicate effects.
- Keep the real error boundary and subscription lifecycle; verify both normal child rendering and fallback, and invoke retry separately to prove recovery.
- **Simulated DOM `unhandledrejection`:** simulated DOMs may not fire browser `unhandledrejection` from Node promises. If needed, forward the specific rejection via a scoped Node listener onto the registered DOM target, restore the listener afterward, and label this as simulated delivery (it does not prove browser generation, timing, or cross-origin rules). Note that dev renderers can deliver the same error to both a global listener and a component boundary.

## When to move to a browser

Invoking handlers via renderer props bypasses disabled-element semantics, event propagation, focus, hit testing, and navigation. Use DOM interaction or [Browser flows](browser-flows.md) when those are disputed.
