# Stateful generative checks and failure reduction

Use generated operation sequences when the risk depends on history, replicas, undo/redo, reopening, or async delivery. Keep the real production executor and dependencies—generation selects histories, not a second implementation.

## Replayable failing histories

- Preserve both the seed and the resolved operation trace, along with source/WASM identity, dependency hashes, generator config, initial snapshot, and nondeterministic inputs.
- For replicated or async systems, record the causal schedule: which replica ran each op, when updates/checkpoints were captured, and which captured message was delivered to which receiver in what order. Do not regenerate messages at delivery time (that can substitute newer state); retain captured bytes or replay exact capture points.
- Represent created objects symbolically when runtime IDs change on replay, binding creation results to later references, and preserve reopening/writer identities. A trace referencing a removed object or checkpoint is invalid, not a product failure.
- Use one executor for generation, replay, and shrinking; confirm the recorded trace reproduces the earliest failure before reducing or tearing down.

## Independent properties

Separate properties that require different evidence:

- **Structural validity:** parentage, reachability, ordering, selection constraints.
- **Convergence:** replicas match after the declared delivery schedule settles.
- **Identity:** objects, characters, cursors, or containers preserve identity across edits and undo/redo.
- **Operation semantics:** output matches an independent reference model or user-action contract.

Convergence does not rule out lost edits (e.g., applying a stale full-text view can drop a remote update and still converge), and equal strings do not prove preserved character/cursor identities. Where concurrent merge intent is unspecified, assert structural invariants and convergence rather than inventing a merge policy.

## Shrink the same failure

- Group failures by mechanism using a failure signature (category, stage, decisive diagnostic) that distinguishes the product assertion/panic from setup or cleanup errors.
- Shrink commands, data, replicas, and delivery schedules only while the trace stays valid and reproduces that signature; report invalid reduced candidates separately.
- Replay minimized traces in fresh state. If a fault enters a bottom dependency, extract a focused case against that dependency while keeping the original app trace as reachability evidence.
- After a fix, rerun preserved original and minimized traces plus the saved exploration plan; treat time/step budgets as recorded experiment config, not proof that longer histories are safe.
