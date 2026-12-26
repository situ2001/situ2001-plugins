---
name: full-stack-prototype
description: Build zero-infra rapid prototypes with real Postgres persistence using TypeScript 7, Effect v4, Drizzle ORM, PGlite, and React 19. Use when validating schemas, SQL queries, transactions, domain workflows, or interactive stateful apps in standalone Node.js, browser-only local Postgres, or Node API + browser UI.
---

# Full-Stack Prototype

Build throwaway vertical slices with real Postgres persistence and zero external infrastructure using **TypeScript 7**, **Effect v4**, **Drizzle ORM**, **PGlite**, and **React 19**.

PGlite runs Postgres in single-user WASM. Use it to validate schemas, constraints, SQL queries, transactions, domain workflows, and stateful UI—not multi-connection lock contention, connection pooling, or server I/O benchmarks.

## 1. Pick the thinnest vertical slice

Build only the layers required to answer the prototype question.

| What you are validating | Slice | Default storage |
| --- | --- | --- |
| Schema, SQL, constraints, transactions, Effect workflows, CLI, or HTTP API | **Node-only** (no React/Vite UI) | In-memory (`PGlite.create()`) for repeatable runs; filesystem (`PGlite.create("./.pgdata")`) when state must survive restarts |
| Interactive UI with real local persistence or reactive queries | **Browser-only** (React 19 + Vite + in-browser PGlite, no backend server) | In-memory for clean reloads; IndexedDB (`"idb://<name>"`) for persistence across reloads |
| HTTP/RPC contracts or server-side behavior alongside UI | **Node API + Browser UI** | Node owns PGlite + Drizzle + Effect services; React 19 calls the API |

## 2. Keep the core portable

Structure the prototype into thin layers so the same schema and domain logic run unchanged in Node.js and Browser:

1. `schema.ts`: Drizzle `pgTable` definitions, constraints, indexes, and inferred types.
2. `db.ts`: PGlite initialization, idempotent DDL bootstrap, and a scoped Effect v4 `Context.Service` wrapping `drizzle({ client, schema })` via `Layer.effect` and `Effect.acquireRelease` (closing `client` on teardown).
3. `domain.ts`: Effect v4 services and functions using `Effect.gen`, tagged errors (`Schema.TaggedError` or `Data.TaggedError`), and Drizzle queries or transactions—decoupled from storage backend and UI.
4. Thin entry point: a Node script/API or a React 19 UI consuming `ManagedRuntime.make(AppLive)`.

Read [references/stack-patterns.md](references/stack-patterns.md) for verified TypeScript 7, Effect v4, and Drizzle + PGlite setup and APIs.
Read [references/browser-react.md](references/browser-react.md) when building a React 19 + Vite browser slice.

## 3. Build, verify, and keep reset trivial

- **Placement:** Put standalone prototypes in a dedicated scratch directory. Inside an existing repository, isolate the prototype in a clearly named prototype directory or throwaway branch without altering production manifests unless requested.
- **Skip production ceremony:** Omit auth, deployment configs, and abstractions that do not serve the question under test.
- **Surface persisted state:** Print key tables or query results after mutations in Node; render persisted rows and tagged errors directly in the React 19 UI.
- **Make reset one step:** Delete `./.pgdata` in Node, or provide an explicit **Reset DB** button in the browser.
- **Verify before finishing:** Run TypeScript 7 type checking (`tsc --noEmit`) and execute the actual vertical slice (run the Node script/API or build/verify the Vite app) to confirm real PGlite persistence through Drizzle and Effect v4.

## Done when

- The thinnest slice for the question is built on TypeScript 7, Effect v4, Drizzle ORM, PGlite (and React 19 when a UI is needed).
- `tsc --noEmit` passes with zero errors.
- Real persistence, domain logic, state visibility, and a clean reset path are verified end-to-end, and the prototype verdict is reported clearly.
