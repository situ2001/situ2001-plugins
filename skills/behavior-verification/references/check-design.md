# Designing a check that can be wrong

Finish with a small set of cases where each has an independent oracle and a named defect it detects.

## Causal path and seam

Trace `trigger → production entry → collaborators → observable effect`. Keep the disputed links real and place fixtures outside them, recording boundary inputs and outputs. Avoid catch-all stubs that return success regardless of input.

Pick the seam by the failure mechanism, not ease of stubbing. If routing, disabled controls, module initialization, or event registration could fail, calling the final handler skips the disputed link. A replacement child can verify parent wiring, not the child's internals.

## Oracle and assertions

Derive expected results from requirements, protocols, reported reproductions, or established behavior; classify differences as regressions only against those obligations. Assert observable consequences rather than internals:

| Contract | Useful assertion | Weak substitute |
| --- | --- | --- |
| Preserve identity through a URL | Parse destination and compare decoded parameter | String contains parameter name |
| Send correct request | Exact relevant method, identifier, mask, and count | Some request occurred |
| Display specific failure | Fallback plus meaningful error identity/message | Any error text exists |
| Perform effect once | Exact count and relevant payload | Count >= 1 |
| Latest selection wins | Resolve new response, then old; inspect final selection | Render one resolved response |
| Retry recovers | Fail, invoke retry, succeed, verify error clears | Retry button exists |
| Cleanup prevents effects | Dispose, deliver late event/response, assert no forbidden effect | Cleanup function exists |

Compare parsed JSON when key order is irrelevant and exact bytes when serialization is the contract. Use exact counts only when justified; separate development instrumentation from production guarantees. Use tolerances with explicit units and bounds for numerical contracts.

## Discriminating cases and fixtures

Start with the reported failure and one nearby valid case to rule out "always error" or "always success." Add only decision-changing boundaries:

- **Presence:** missing, zero, empty, or false when distinct.
- **Thresholds:** below, at, and above the boundary.
- **Ordering:** pending vs. resolved; stale vs. current response.
- **Lifecycle:** before mount, mounted, disposed, remounted.
- **Recovery:** failure → retry → success.

Avoid Cartesian products. Use distinctive fixture values to catch swapped fields or stale state, assert consequential request arguments, and make fixture responses distinguish valid from malformed inputs. Use contract-valid error/empty shapes, not impossible inputs. Where exact output is unavailable, use contract-derived invariants or metamorphic relations (e.g., round-trip preservation, ordering rules).

## Observation windows and delivery

Register completion signals before triggering the operation and bound waits. Advancing one scheduler turn does not prove all async work settled. Assertions of absence or exact counts require a settled observation window (or contract deadline); a final-state check alone misses intermediate or repeated side effects.

Exercise the actual delivery channel when registration, routing, propagation, or disposal is disputed. Synthetic delivery verifies consumption, not generation or platform scheduling; disclose that boundary. Scope failure capture to the expected operation, and use fresh fixtures per case so prior state cannot manufacture a pass.

## Negative controls ("test the test")

For a fix, run the identical assertion on original and fixed source: original must fail for the target defect (not a compile error). Keep characterization of old behavior separate from the regression check.

When the baseline cannot expose the risk, apply one targeted fault in a scratch copy (e.g., remove a listener, drop an identifier, skip cancellation, allow duplicate dispatch) with identical fixtures and assertions, confirm the core assertion fails for that reason, then discard the mutation. Syntax errors or invalid inputs do not establish sensitivity.

## Triage a failed run

| Observation | Next action | Evidence status |
| --- | --- | --- |
| Missing module, incompatible renderer, unsupported transform | Fix resolution/runtime without changing business expectation | Harness did not reach behavior |
| Unexpected API or fixture shape | Inspect actual call and protocol; change fixture only if contract was wrong | Unresolved until provenance is clear |
| Intended source reached, valid trigger, observable mismatch | Preserve failing case; report/fix within authorized scope | Product failure under stated assumptions |
| Timeout | Capture pending calls/listeners and last state; find missing transition | Neither pass nor automatic product failure |
| Pass plus warnings or extra side effects | Identify producer and impact before claiming pass | Selected assertion passed; rest unresolved |
| Baseline and mutant both pass | Inspect executed source, trigger, mock seam, and assertion | Sensitivity not established |
