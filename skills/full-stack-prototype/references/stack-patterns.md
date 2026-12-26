# Stack Patterns: TypeScript 7, Effect v4, Drizzle ORM, and PGlite

Verified contracts and gotchas for the core stack (`typescript` 7.x, `effect` 4.x, `drizzle-orm` + `drizzle-orm/pglite`, `@electric-sql/pglite`).

## TypeScript 7 (`typescript` 7.x)

TypeScript 7 ships the native Go compiler under `tsc` (merged from `tsgo`).

- **New defaults:** `strict: true`, `module: "esnext"`, and `noUncheckedSideEffectImports: true` are enabled by default.
- **Removed options (hard errors if present):** `baseUrl`, `moduleResolution: "node"` / `"node10"`, `target: "es5"`, `downlevelIteration`, `outFile`, and AMD/UMD/SystemJS module formats.
- Use `"moduleResolution": "bundler"` (Vite or `tsx`) or `"nodenext"` (Node ESM). Define `"paths"` with relative targets (`"./src/*"`) without `"baseUrl"`.
- If setting `outDir`, also set `"rootDir": "./src"` explicitly (`rootDir` defaults to the `tsconfig.json` directory).

Minimal `tsconfig.json` (add `"jsx": "react-jsx"` and `"lib": ["ESNext", "DOM", "DOM.Iterable"]` for React 19 browser slices):

```json
{
  "compilerOptions": {
    "target": "esnext",
    "module": "esnext",
    "moduleResolution": "bundler",
    "noEmit": true,
    "skipLibCheck": true
  },
  "include": ["src"]
}
```

## Effect v4 (`effect` 4.x)

Avoid v3 and early-beta habits—use the stable v4 APIs:

- **Services:** Define services with `Context.Service<Self, Shape>()("Key")` (optionally passing `{ make }` as the second argument). Do not use v3 `Context.Tag` or beta `ServiceMap.Service`.
- **Scoped layers:** `Layer.effect(Service, effect)` executes in a layer scope and accepts `Effect.acquireRelease` directly. There is no separate `Layer.scoped`.
- **Tagged errors and results:** Use `Schema.TaggedError<Self>()("Tag", { ... })` for errors that cross serialization/API boundaries, or `Data.TaggedError("Tag")<{ ... }>` for lightweight internal errors. Yield them directly inside `Effect.gen` (`yield* new NotFound({ id })`), and use `Effect.result` (not v3 `Effect.either`) or `Effect.match` to inspect failures as values.
- **Layer memoization:** Nested `Effect.provide` calls reuse matching layers from the enclosing `MemoMap` by default. Pass `{ local: true }` only when an isolated service instance is required.
- **Lifecycle:** In one-shot Node scripts, `Effect.runPromise(program.pipe(Effect.provide(AppLive)))` runs `Layer.effect` finalizers automatically so the process exits cleanly. In long-lived hosts (HTTP servers, React), build `ManagedRuntime.make(AppLive)` and call `await runtime.dispose()` on shutdown.

## Drizzle ORM + PGlite (`drizzle-orm/pglite`)

Use stable `drizzle-orm/pglite` wrapped in a scoped Effect `Context.Service`. Reach for `drizzle-orm/effect-postgres` only when explicitly opting into Drizzle 1.0 RC.

```ts
import { PGlite } from "@electric-sql/pglite"
import { drizzle, type PgliteDatabase } from "drizzle-orm/pglite"
import { Context, Data, Effect, Layer } from "effect"
import * as schema from "./schema"

export class DbError extends Data.TaggedError("DbError")<{
  readonly cause: unknown
}> {}

export type AppDb = PgliteDatabase<typeof schema>

export class Db extends Context.Service<
  Db,
  {
    readonly client: PGlite
    readonly db: AppDb
    readonly use: <A>(fn: (db: AppDb) => Promise<A>) => Effect.Effect<A, DbError>
  }
>()("App/Db") {}

export const makeDbLayer = (dataDir?: string, bootstrapSql?: string) =>
  Layer.effect(
    Db,
    Effect.gen(function* () {
      const client = yield* Effect.acquireRelease(
        Effect.tryPromise({
          try: async () => {
            const pg = await PGlite.create(dataDir)
            if (bootstrapSql) await pg.exec(bootstrapSql)
            return pg
          },
          catch: (cause) => new DbError({ cause }),
        }),
        (pg) => Effect.promise(() => pg.close())
      )

      const db = drizzle({ client, schema })
      const use = <A>(fn: (d: AppDb) => Promise<A>) =>
        Effect.tryPromise({
          try: () => fn(db),
          catch: (cause) => new DbError({ cause }),
        })

      return { client, db, use }
    })
  )
```

### Practical Drizzle + PGlite conventions

- **Atomic mutations:** Wrap multi-step writes in `db.use((d) => d.transaction(async (tx) => { ... }))`.
- **Schema initialization in Node:** Use idempotent `CREATE TABLE IF NOT EXISTS ...` via `client.exec(sql)` for fastest iteration, or `drizzle-kit push` / `drizzle-orm/pglite/migrator` when testing real migration files.
- **Built-in Postgres extensions:** Enable bundled extensions like `vector` (`pgvector`), `pg_trgm`, `uuid-ossp`, `ltree`, `citext`, or `live` via `PGlite.create({ dataDir, extensions: { ... } })` instead of switching stacks.
- **Running TypeScript in Node:** Run scripts directly with `tsx` (or Node native type stripping when compatible with your syntax/imports) and keep `package.json` `"type": "module"`.
