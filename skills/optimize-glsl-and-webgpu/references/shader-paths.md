# Shader migration checks

Read when choosing shader stages, moving precision-sensitive geometry, or working through WebGPU/GLSL runtime bindings.

## Expansion and reuse

- Sketch old vs. proposed data flow in concrete units: source events/samples, CPU records, upload bytes/calls, shader invocations, and output consumers.
- Count invocations at the actual stage: an instanced quad with 6 vertices runs vertex math 6x; expensive fragment work scales with covered samples, overdraw, and AA. Use compute only when reuse across vertices or passes outweighs dispatch and storage costs.
- Cache static geometry before migrating logic to GPU. Account for every input that invalidates cached geometry/clipping; immutable append rings can upload deltas and advance a head pointer, whereas mutable inputs need explicit invalidation.

## Numerical and drawing contracts

- Check shader language/version, precision declarations, buffer padding/alignment, and matrix/coordinate conventions. Do not assume JS double arithmetic survives f32 upload in WGSL/GLSL.
- Inspect discontinuities: rounding, `floor`, pixel snapping, threshold branches, clip edges, and precision loss in large absolute timestamps. When f32 drifts at these boundaries, keep key projections on CPU, use validated integers, or shift to a relative origin rather than loosening visual tolerances.
- Preserve storage/uniform layout, colors, blend order, AA primitive expansion, and pause/seek/reset state updates. Check frozen frames for exact temporal stability separately from cross-renderer tolerances.

## Bridge and timing boundaries

- Inspect runtime bindings before assuming storage buffers, instancing, compute, or timestamp queries are available; extend a bridge only when the experiment requires it.
- In WebGPU, `renderer.render()` measures call elapsed time (including bridge/sync overhead), `queue.onSubmittedWorkDone()` measures batch completion, and pure GPU time requires device timestamp queries. Keep validation readback outside timed windows unless production consumes it; readback, present call, surface presentation, and physical scanout are distinct boundaries.
- Record actual paced frame rate: a 120 Hz fixed input sequence presented at 60 fps takes 2x simulated duration in wall time. Keep offscreen throughput separate from normal-window CPU and memory.

Official references for API semantics: [WebGPU programming model](https://www.w3.org/TR/webgpu/#programming-model), [WGSL floating-point accuracy](https://gpuweb.github.io/gpuweb/wgsl/#floating-point-accuracy), [Khronos OpenGL specifications](https://registry.khronos.org/OpenGL/specs/).
