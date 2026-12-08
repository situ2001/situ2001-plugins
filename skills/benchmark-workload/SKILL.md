---
name: benchmark-workload
description: Measure the performance and CPU, GPU, memory, or network cost of a real workload, including healthy systems and before/after comparisons. Use for workload benchmarks and resource measurements; not retrospective Codex session accounting or a bug diagnosis by itself.
---

# Benchmark Workload

Measure the workload the user cares about with repeatable inputs and well-defined metrics. Support a decision without assuming a fault or changing production code as part of measurement.

## Define the measurement

Establish the operation, input, target, and question. Choose metrics that answer it (latency, throughput, interaction timing, CPU, GPU, memory, transfer bytes, energy) and define each metric's unit, scope (process, process tree, device, whole host), aggregation (peak, mean, total), and completion event (useful result, not launch/enqueue).

Record source revision/local changes, build mode, command, runtime/tool versions, hardware, execution backend, consequential settings, and input identity (dataset, weights, resolution, concurrency). Verify which artifact or service actually executes. Resolve missing requirements that would materially change the benchmark; state assumptions for the rest.

## Prepare observation

Prefer existing benchmark commands and profiling tools; add a focused temporary runner only when needed. Keep execution and measurement overhead distinguishable, keep required dependencies real, and disclose fixtures/substitutions and what they exclude.

Separate cold startup, initialization/loading, warm execution, and sustained phases; state cache and warm-up conditions explicitly. Match inputs/settings across variants and vary run order when drift matters. Choose run count, sampling interval, and duration from variability and the decision being made (state the rationale), and arrange cleanup for owned processes and monitors.

Read only the guides relevant to the workload:

- [Scheduling and asynchronous pipelines](references/scheduling-and-async.md): virtual progress, responsiveness, queues, or frame delivery.
- [Profiling](references/profiling.md): sampling, injected probes, or hotspot attribution.
- [Resource use](references/resource-use.md): process groups, CPU accounting, memory, GPU activity, or observer overhead.
- [Web delivery and artifact size](references/web-and-artifact-size.md): route assets, transfer, page readiness, or native/package size.
- [Inference](references/inference.md): stage/backend comparisons, generation, or model/cache lifecycle.

## Run and preserve results

Execute the real workload and verify it reaches the intended result—a fast failure is a failed run, not a performance result. Retain per-run measurements, status, commands, diagnostics, and relevant profiles in machine-readable form.

Record environmental/cache/load/thermal shifts that affect comparability. Keep failed or interrupted runs visible and explain exclusions from aggregates. When a metric tool is unavailable, report the gap instead of substituting a proxy. Stop once observations resolve the question; clean up owned resources while keeping raw results and repeat commands.

## Interpret and deliver

Report per-run results before aggregates, with spread when runs vary. Compute deltas from unrounded values and state the denominator. Keep cold/warm phases, distinct metric scopes, and mismatched variants separate.

Separate observed differences from causal claims: attribute a speedup to a mechanism only when profiles, traces, or a controlled comparison support it. Deliver the result, comparison conditions, repeat command, raw/trace paths, and material limits within the tested inputs and environment.
