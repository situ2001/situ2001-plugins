# Browser Slice: React 19, Vite, PGlite, Drizzle, and Effect v4

Read this reference when building a browser-only prototype (local Postgres inside the tab) or a React 19 frontend.

## Mandatory Vite configuration

Vite pre-bundling breaks PGlite's WASM asset loading (`CompileError: WebAssembly.instantiate(): expected magic word 00 61 73 6d`). Always exclude `@electric-sql/pglite` from `optimizeDeps`, and set `worker.format` to `"es"` if using `PGliteWorker`:

```ts
import react from "@vitejs/plugin-react"
import { defineConfig } from "vite"

export default defineConfig({
  plugins: [react()],
  optimizeDeps: {
    exclude: ["@electric-sql/pglite"],
  },
  worker: {
    format: "es",
  },
})
```

## Browser storage choices

- **In-memory (`PGlite.create()`):** Clean database on every reload. Use when iterating rapidly on schema or seed scenarios.
- **IndexedDB (`PGlite.create("idb://proto-name")`):** Persists across reloads and runs on the main thread. Default choice for stateful browser prototypes paired with Drizzle.
- **OPFS (`opfs-ahp://...`):** Requires a Web Worker (`PGliteWorker`) and cannot run on the main thread. Note that `drizzle-orm/pglite`'s `PgliteClient` type targets `PGlite`, so stay on main-thread `PGlite` (`idb://` or memory) with Drizzle unless multi-tab OPFS is explicitly required.

## Browser-safe schema bootstrap

`drizzle-orm/pglite/migrator` reads from Node's `fs` module and fails in browsers. Bootstrap schema in browser prototypes using bundled SQL executed via `client.exec(...)` inside the `Db` layer:

- **Fastest path:** Keep an idempotent `schema.sql` aligned with `schema.ts`, import it with Vite (`import schemaSql from "./schema.sql?raw"`), and pass it to `makeDbLayer("idb://proto-name", schemaSql)`.
- **Generated migrations path:** Run `drizzle-kit generate`, import the generated `.sql` files eagerly via `import.meta.glob("./drizzle/*.sql", { query: "?raw", import: "default", eager: true })`, sort by filename, and track applied filenames in a small `_proto_migrations` table before running `client.exec(sql)`.

## React 19 + Effect v4 runtime bridge

- **Avoid StrictMode double-open/close bugs:** React 19 StrictMode mounts, cleans up, and remounts effects in development. Instantiate `ManagedRuntime.make(AppLive)` at module scope (or in a stable singleton), not inside a `useEffect` that creates and disposes the runtime on cleanup.
- **Run effects from UI actions:** Call `runtime.runPromise(effect)` inside React 19 `useTransition` or `useActionState`, and use `Effect.result` (or `Effect.match`) when surfacing tagged Effect errors directly in component state.
- **Initial reads:** Kick off initial reads with a cached promise (`use()` + `<Suspense>`) or a small loader hook backed by `runtime.runPromise(...)`.
- **Optional reactive layers (opt-in when the prototype benefits):**
  - **Effect Atoms:** `effect/reactivity` (`Atom`, `AsyncResult`) + `@effect/atom-react` for fine-grained reactive Effect state in React 19.
  - **Live SQL subscriptions:** `@electric-sql/pglite/live` + `@electric-sql/pglite-react` when live Postgres query reactivity is what you are validating.

## State visibility and Reset DB

- Render the actual persisted rows (or a compact table/state panel) alongside controls so every mutation's database effect is immediately visible.
- Provide an explicit **Reset DB** action:
  - Fast in-session reset: drop/truncate prototype tables and re-run bootstrap + seed via the `Db` service.
  - Full IndexedDB wipe: dispose `ManagedRuntime` (closing `PGlite`), call `indexedDB.deleteDatabase("/pglite/<name>")`, and reload the page.
