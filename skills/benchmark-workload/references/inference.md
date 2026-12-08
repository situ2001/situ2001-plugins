# Inference and generated output

Use for backend selection, model stages, startup/cache comparisons, and end-to-end generation (e.g., TTS).

## Stage boundaries and settings

- Preserve weights identity, input tensor hashes, preprocessing, precision, thread settings, and actual execution provider/device. Benchmark individual stages on identical inputs before choosing backends—an encoder's GPU win need not carry to an autoregressive loop or full pipeline.
- Define stage boundaries explicitly (decode, resampling, tokenization, reference prep, synthesis, encoding, transport, I/O) and keep stage vs. full-pipeline results separate.
- Inspect effective generation settings beyond top-level config (sampling/greedy, repetition penalty, EOS, text splitting, speed); a Top-1 setting alone does not guarantee equivalent rules.

## Lifecycle, sync, and output validity

- Separate loading/session creation, first execution, reused-session execution, and full output readiness. State which caches survive each reset (next call, reload, worker restart, process relaunch; note warm OS file caches).
- For async backends, synchronize or read back at the chosen boundary and state whether timing covers submission, device completion, or CPU-readable output.
- Verify output outside the performance timer (token count/hash, tensor values, or for audio: duration, sample rate/channels, decodable nonempty samples). Hash identity does not prove perceptual quality; state if resource sampling still includes verification.

## Varying generation lengths

Report total latency alongside generated token count or audio duration (and throughput or real-time factor `elapsed / audio duration`, naming included silence/postprocessing). Different output lengths make raw total-time ratios non-equivalent, and normalized rates do not erase quality or generation differences. Pair stage timing with end-to-end timing before claiming an app-level speedup.
