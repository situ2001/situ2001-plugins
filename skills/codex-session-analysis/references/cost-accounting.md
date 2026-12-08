# Cost comparison

Fetch current official rates for the exact model IDs—prefer `developers.openai.com/api/docs/pricing`, the exact model page, and `developers.openai.com/codex/pricing` (for Codex credits). Record URL, retrieval date, tier, currency/unit, promotions, and context thresholds. Never freeze rates into this skill or substitute a similar model if a rate is unverified; note that current rates give a current-rate estimate, not necessarily the historical invoice.

For uniform rates per million tokens and zero separately billed cache writes:

```text
estimated cost = ((input - cached input) * input rate
                  + cached input * cached rate
                  + output * output rate) / 1,000,000
```

Calculate per request when context thresholds, model switches, or tier changes apply—cumulative session tokens crossing a threshold do not make individual requests long-context. Verify cache-write schema/billing rules before applying any extra write fee.

Show input, cached-input, and output contributions, mark `service_tier` as estimated when absent, and keep region uplifts, paid tools, taxes, discounts, and subscription inclusions separate (plan/rate-limit fields are not dollar charges). Compute Codex credits on their own rate card and speed multipliers—never infer a credits-to-dollar exchange rate from proportional tables.

Compute comparisons from unrounded values (`A savings vs B = 1 - cost_A / cost_B`; `B premium vs A = cost_B / cost_A - 1`), explain which token component drives the gap, and keep per-run rows visible (do not call a single run a model average).
