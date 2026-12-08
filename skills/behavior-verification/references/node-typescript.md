# Node / TypeScript checks without a project test runner

Use when a small TS/TSX module cannot be imported directly through an existing runner. For effects or component lifecycle, pair loading with [React behavior](react-behavior.md).

## Resolution and source loading

- Anchor `createRequire` at the repository/app `package.json` for packages and at `sourcePath` for relative imports. A saved script in `/tmp` resolves bare packages from `/tmp` unless anchored; record the versions actually loaded.
- Load staged or baseline source with `execFileSync('git', ['show', ':' + relativePath], { cwd: repoRoot, encoding: 'utf8' })` (or `HEAD:`). If imported modules also changed, load matching snapshots or use an isolated checkout.
- Prefer scoped loaders over process-wide `Module._load` or `require.extensions`. If global hooks are unavoidable, restore them in `finally`, scope replacements by importer and specifier, and clear module caches between variants.

## Transpilation and `vm` boundaries

Transpile with the repository's `typescript` (`ts.transpileModule` to CommonJS, preserving `fileName`) and evaluate in `vm.runInNewContext` with an explicit `require` that serves only named stubs or explicitly inspected real imports and throws on anything else.

- `transpileModule` does not type-check, resolve path aliases, bundle assets, or run framework transforms. If the disputed logic spans several nested TS imports, use the project's loader instead of growing a custom bundler.
- For TSX, match the project's JSX convention and resolve component, hooks, `react/jsx-runtime`, and renderer to the same React instance. Supply required build globals (e.g., `__DEV__`) explicitly.
- Values created inside a `vm` realm have distinct prototypes: assert primitive fields or normalize deliberately (note JSON round-trips drop `undefined`).
- The `vm` `timeout` option bounds synchronous module evaluation only, not later exported calls or promises. `vm` is not a security sandbox; run only trusted local source and keep live network/client mutations out.
- When replacing source-embedded config in a scratch copy, assert the replacement match count and resulting value before loading.

## Failure visibility and async completion

- In failure-path checks, record unexpected stub calls and fail after execution: throwing alone can be caught by production code and trigger the fallback being asserted.
- `setImmediate` or a microtask flush does not prove timers, I/O, or downstream promises finished; await the async entrypoint with a bounded case deadline.
- Set `process.exitCode = 1` on failure and let Node exit naturally after `finally` cleanup so leaked handles stay visible. Run saved scripts without relying on inherited `NODE_PATH` or undocumented preloads.
