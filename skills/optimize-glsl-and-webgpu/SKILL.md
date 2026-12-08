---
name: optimize-glsl-and-webgpu
description: Decide CPU vs. GPU/shader placement and optimize GLSL or WebGPU rendering paths with verified output and before/after measurements. Use when moving rendering logic to shaders, choosing vertex/fragment/compute stages, or evaluating WebGPU/GLSL tradeoffs.
---

# Optimize GLSL and WebGPU

Choose a rendering boundary from actual data flow, then verify output equivalence and measure the target workload. For discussion-only requests, deliver source-backed recommendations; implement and measure when requested.

## Locate cost and ownership

Trace a real frame through state updates, geometry generation, allocations, uploads, draw/dispatch, and presentation. Check the actual graphics API/shader language (GLSL vs. WebGPU/WGSL) and runtime JS bridge—a native feature may not be exposed by the bridge.

For each candidate, inspect input size and lifetime, independent work, result consumers, precision requirements, and CPU/GPU sync. Label unprofiled expectations as hypotheses.

| Work | Starting choice | Evidence that can change it |
|---|---|---|
| Static or infrequently changing geometry/text | Cache and upload when changed | Invalidation frequency, memory cost, rebuild cost |
| Many independent transforms, interpolations, particles, or color calculations consumed by drawing | GPU candidate | Upload volume, shader work, GPU headroom, measured frame cost |
| Few ordered events, lifecycle changes, or host-consumed decisions | CPU candidate | Large parallel workload with results kept on GPU |
| Precision-sensitive projection, pixel snapping, or thresholds | Preserve established numerical behavior | Validated GPU representation or authorized visual tolerance |
| Results immediately needed by CPU | Include readback and sync wait | Batch/compute savings exceeding boundary cost |

A compact event/sample expanded into many visible elements is a strong GPU candidate. Evaluate the target resource rather than maximizing shader code; reducing CPU can raise GPU or memory cost. A discussion request ends here with a concrete proposed boundary, mechanism, and unresolved measurements.

## Implement the boundary

Start with the smallest change testing the mechanism, keeping an executable baseline or oracle intact. Prefer persistent buffers and compact updates where they remove observed rebuild/upload costs; invalidate caches according to the source's mutation contract. Choose vertex, fragment, or compute from consumption, invocation count, and pass overhead—a CPU loop alone does not justify compute. Keep pause/seek/reset, clipping, blend order, and output lifetime consistent.

For shader arithmetic, geometry expansion, or WebGPU bridges, read [shader-paths.md](references/shader-paths.md).

## Establish behavior and benefit

Verify output against the real rendering backend using [behavior-verification](../behavior-verification/SKILL.md) (shader compilation alone proves neither equivalence nor presentation). Define exact pixels vs. justified visual tolerance up front, keep frozen-frame temporal stability separate from cross-renderer tolerance, and exercise boundary states (pause/seek, clipping, resize, history wrap, changing text).

Measure before/after with [benchmark-workload](../benchmark-workload/SKILL.md), including host/bridge/upload/submission work and sync. Pair offscreen throughput with normal paced window rendering when conclusions cover presented frames, holding input sequence, size, frame count, and presentation rate comparable.

Keep these rendering metrics distinct:

- Render-call elapsed time, OS process CPU, GPU execution timestamps, batch completion, and display latency.
- Upload bytes vs. upload call count (smaller bytes can still pay high bridge call overhead).
- Peak RSS and GPU allocations (may overlap on unified memory).
- Missing GPU timestamps or unavailable targets remain explicit gaps; never infer FPS, power, or latency gains from CPU savings alone.

Keep a migration only when verified behavior and measured tradeoffs meet the user's goal, or report the unresolved adoption decision.
