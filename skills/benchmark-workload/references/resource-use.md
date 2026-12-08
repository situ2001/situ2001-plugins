# Resource use and observation cost

Use for process CPU, memory, GPU activity, and observer overhead.

## Process-group attribution and CPU accounting

- Establish helper process ownership at collection time via parent PIDs, launch/session ownership, start times, or an authorized shutdown—never sweep every process sharing an executable name (e.g., WebKit). State scope (main, helpers, waited children, whole host); device-wide GPU activity does not attribute work to one process.
- Retain before/after user/system CPU counters and wall interval, and state whether 100% means one logical core or the whole host.
- Collect parent and child CPU separately; on platforms where child accounting only includes reaped children, wait for children before reading ending counters. When cross-checking with an external timer, explain startup/sleep/warmup/output boundary differences rather than subtracting guesses.
- Include scan query failures and their cost; preserve unavailable counts as unavailable (never zero).

## Memory, activity windows, and observer cost

| Measurement | Interpretation |
| --- | --- |
| Sampled RSS range/peak | Resident pages at sampled instants; may share pages across processes |
| Physical footprint snapshot | Platform/tool accounting at that instant |
| Device allocations | Allocations within that API's coverage, not total host memory |
| CPU delta over interaction | Average over the interaction window, including pauses |

Sequential end-of-run snapshots are neither simultaneous peaks nor interval averages; on unified memory, overlapping categories cannot be summed and group RSS can double-count shared pages. Record foreground app, window visibility, and polling/activity gates (background idle with polling off != foreground idle with polling on).

Locate observer work (subprocesses, hashing, serialization, writes) relative to timing vs. resource windows. Benchmark observer functions over representative growing trace/dataset sizes with per-call cost and call frequency, treating them as component results until verified end-to-end.
