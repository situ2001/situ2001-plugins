# Scheduling and asynchronous pipelines

Use for event loops, emulators, workers, and render pipelines crossing queues or clocks.

## Comparable useful progress

Fix guest input, initial state, clock policy, and completion point (e.g., virtual timestamp or completed frame), recording virtual progress and host wall time separately. For yield-mechanism comparisons, hold slice policy constant and rotate variant order (e.g., A → B → B → A) when JIT/cache/drift can bias results.

| Outcome | Boundary |
| --- | --- |
| Progress cost | Wall time to fixed virtual/work completion point |
| Longest stall | Max gap between specified progress or delivery events |
| Input response | Injected input to corresponding useful state or visible result |
| Yield cost | Suspension to continuation, with count and covered interval |

Separate active execution, post-yield wait, intentional clock waits, and downstream delivery. A zero-delay timer is a scheduler request—measure actual continuation delay, and label unexplained gaps as gaps. Record slice counts (a faster wall-time slice can run more instructions in fewer slices) and align denominators to the measured interval (not boot-wide totals).

## Correlating async stages and trace coverage

Carry an explicit message sequence, frame ID, or buffer generation through stages (`input → work → queue → acquire → submit → presented`); reused buffer handles and nearest-timestamp pairing can misattribute latency across frames. Establish clock domains before subtracting cross-process/device timestamps, and track dropped/overwritten frames. High FPS can coexist with high input-to-display latency; claim only the completion boundary observed (CPU submit, device done, compositor present, or physical display).

Verify the trace's earliest/latest retained events against rolling buffer windows; keep incomplete IDs visible and exclude only unpairable intervals with reasons recorded.
