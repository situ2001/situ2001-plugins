# Original binary differential checks

Use unmodified original code as a compatibility baseline when recovering firmware/library ABI or comparing an emulator/HLE. Agreement proves parity for the supplied state and boundary substitutions, not hardware fidelity or original-product correctness.

## Evidence chain

1. Identify the caller/wrapper and selected interface number.
2. Locate the dispatch entry and actual target in the original binary.
3. Recover argument layout, signedness, return convention, and memory effects from caller/callee data flow (not stale register snapshots or symbol names alone).
4. Execute the unmodified original path with controlled inputs and record its effects.
5. Run the candidate implementation with equivalent initial state and compare observations.

Record binary hashes, extraction identity, load/relocation addresses, endianness, ISA/runtime, entry/return addresses, and initial registers, stack, mapped memory, and globals.

## Boundaries and unknown behavior

- Keep the original function and relevant callees unmodified. List intercepted helpers, MMIO accesses, or host services with their supplied values and excluded behavior (e.g., stubbing GPU helpers may verify geometry/frame selection while leaving pixel conversion unverified).
- Compare return codes, relevant memory/flags, output buffers, and consequential calls/events with reset state between runs; a matching return code can hide a wrong file offset or omitted memory write.
- Treat unimplemented instructions, device transitions, or unknown register reads as unresolved boundaries: stop and preserve the diagnostic rather than inventing success values.

## Complete replay inputs and coverage claims

Preserve capture-ordered external inputs required for exact replay (touch/key coords, virtual-clock advances, messages, resources, RNG/RTC, host completions). Do not call a syscall/allocation trace lacking touch events an exact user-journey replay.

| Evidence | Supported claim |
| --- | --- |
| Wrapper/interface inventory | Interfaces discovered in the inspected corpus |
| Dispatcher contains a branch | A routing path exists |
| App reaches startup/queue | Entry path ran under the tested environment |
| Original/candidate comparison | Parity for those inputs, states, and observed effects |
| App interaction in target runtime | Recorded flow worked through exercised integrations |
