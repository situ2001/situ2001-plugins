# Profiling and injected probes

Use to attribute measured costs to hotspots or select an optimization target.

## Instrumentation and backend truth

- Measure uninstrumented workload timing first, then profile in separate comparable runs (profilers/debuggers perturb JIT tiers, scheduling, and timing). Collect symbols or dynamic code maps after sampling when possible.
- Verify injected probes in the actual target worker/process via a probe-owned counter or marker—script injection alone does not prove it intercepted the live path. Mark ineffective probes invalid.
- Record the active execution adapter/renderer (headless WebGL/WebGPU often falls back to software rendering; requesting GPU is weaker than observing the active adapter).

## Sample weights and hotspots

Record profile scope (process/thread/worker), interval, sample count, elapsed coverage, and percentage denominator (all samples, non-idle, or subtree):

- **Self vs. inclusive time:** inclusive categories overlap and cannot be summed.
- **Idle/blocked stacks:** show where a thread waited, not whole-process idle time or CPU consumed.
- **Worker profiles:** exclude main-thread paint, helper processes, and device work.
- **Sample weights:** estimate time in the sampled scope, not automatically OS CPU seconds.

Resolve symbols/source maps/JIT blocks against the measured artifact's exact code identity and count helper descendants once. A hotspot fraction is a candidate, not a guaranteed speedup—re-measure the normal workload after changes, and do not attribute a combined library/feature migration to a single cause without a controlled comparison.
