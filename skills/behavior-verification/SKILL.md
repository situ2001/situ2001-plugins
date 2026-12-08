---
name: behavior-verification
description: Verify a concrete behavioral uncertainty against actual source with a focused executable check, from individual functions and stateful components to service or application flows. Useful when a test harness is missing or the full app cannot run; not an automatic requirement for every edit.
---

# Behavior Verification

Turn a concrete uncertainty into an executable check whose result can contradict the implementation. Choose the smallest environment that preserves the behavior under investigation. Skip a custom harness if source reading and existing checks already settle the question.

## Establish the contract

Before writing code, record a compact contract (one sentence can suffice):

- **Source:** exact revision or working-tree/staged state and entry to execute.
- **Trigger:** initial state, input/action, and relevant completion order.
- **Oracle:** expected observable result and its independent basis (requirement, protocol, reported failure, or established behavior). Without an independent oracle, label the check as characterization; an implementation is not its own specification.
- **Boundary:** real dependencies, named substitutions, and what those substitutions cannot prove.
- **Discriminator:** the plausible defect that would make this check fail.

Keep collaborators consistent with the tested source state, disclose mixed states, and verify the executed file or deployed artifact actually contains the intended changes. Verification stays within the requested scope; finding a defect does not authorize modifying production code.

## Choose the environment and references

Inspect available scripts, dependencies, runtime versions, and repository instructions. Prefer an existing focused test; keep required type/lint checks separate and respect local limits on starting servers or host apps.

| Question | Smallest useful environment | Evidence boundary |
| --- | --- | --- |
| Transformation, validation, serialization, calculations | Actual function in its supported runtime | Outputs and effects for supplied inputs |
| State transitions, lifecycle, concurrency, retries | Actual stateful module with a compatible runner | Observed transitions and controlled completion orders |
| Framework behavior and event handling | Real framework with its supported test environment | Only the lifecycle and event semantics it implements |
| Native source in an iOS/macOS app | Focused macOS executable compiling original source where feasible | Real macOS APIs; device-only behavior remains untested |
| Layout, device behavior, platform APIs | Relevant browser, device, or host | Tested platform and configuration |
| Persistence, transactions, process or service coordination | Relevant real integration environment | Exercised systems' guarantees |
| User journey across application boundaries | Runnable application and relevant services | Integrations actually exercised |

Read [Check design](references/check-design.md) when designing cases, fixtures, assertions, observation windows, or negative controls, or triaging failures. Read only the relevant execution recipe:

- [Node / TypeScript](references/node-typescript.md): temporary transpilation or `vm` loading when direct import is impractical.
- [React behavior](references/react-behavior.md): hooks, effects, component interactions, async transitions, or native substitutes.
- [Browser flows](references/browser-flows.md): Playwright/browser setup, origin probes, request fixtures, and E2E boundaries.
- [Native source on a compatible host](references/native-host.md): local macOS compile-and-run checks for iOS/macOS source.
- [Native UI](references/native-ui.md): accessibility/window geometry, activation, focus, or background input routing.
- [Stateful generative checks](references/stateful-generative.md): generated operation sequences, replica schedules, replay, and shrinking.
- [Original binary differential checks](references/binary-differential.md): ABI recovery or emulator/HLE differential execution.
- [Data pipelines](references/data-pipelines.md): archive audits, cross-table contracts, provenance, time zones, or output removal.

For other languages, apply the same method with their native runtime and assertion tools.

## Run actual behavior

Invoke actual source through its real exported entry and call path. Prefer whole modules; rewriting the algorithm tests the rewrite. Disclose any fragment extraction, bypassed wiring, or scratch edits. Replace only named boundaries outside the disputed path and make unexpected imports or calls fail visibly.

Keep temporary harnesses in a uniquely named scratch directory or inline command, using installed tools (or a small recorded scratch dependency when permitted). Keep production source, manifests, and lockfiles unchanged solely for harness convenience. Execute saved scripts from their final location so dependency resolution matches, and state whether rerunning uses frozen snapshots or current Git state.

Await async assertions, bound waits, control completion order or timers instead of arbitrary sleeps, and propagate failures to a nonzero exit. Release owned processes, browsers, listeners, timers, and replaced globals/hooks in cleanup paths without erasing the original assertion failure. Classify failures before changing the harness, and justify any assertion change from contract or runtime evidence.

For a fix, run the same check against original and fixed source so original fails for the reported reason and fixed passes. When original source is unavailable and a false pass is plausible, challenge the assertion with a targeted scratch mutation (see [Check design](references/check-design.md)).

Stop when the question is answered. If a harness starts recreating a framework, large module graph, or production integration, move to an integration environment or report the unresolved boundary.

## Report and finish

Report concisely:

- Actual source behavior executed, decisive cases and outcomes (including negative control when used).
- Replaced dependencies or environment objects.
- Material behavior still unverified and the repeatable command/artifact.

Label evidence accurately (e.g., component callback, DOM interaction, browser integration with mocked services, or E2E through listed real systems). Conclude only when selected cases ran against the intended source, assertions support the contract, unexpected diagnostics are explained, and owned resources are cleaned up. Timeouts, skipped cases, swallowed exceptions, and import failures are unresolved evidence, not passes.
