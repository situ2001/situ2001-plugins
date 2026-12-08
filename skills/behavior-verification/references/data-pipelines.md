# Data pipeline and generated-output checks

Pick only the sections matching the uncertainty.

## Archive change detection vs. semantic checks

- Inventory the full archive member list (path, byte length, content hash) before inspecting parsed tables, and diff against a frozen reviewed inventory to catch changes outside parsed tables. Verify the audited bytes match the reported package version.
- Keep the reviewed inventory independent of current parsing; never auto-overwrite it before comparison.
- Run semantic checks separately on decoded contents (hashes do not catch wrong field offsets, units, encodings, or missing links). Derive cross-table relations (equality, containment, uniqueness, optional lookup) from specs, original readers, or observed records before weakening mismatched assertions.

## Provenance and time-zone invariants

- Retain a minimal raw payload and source context (endpoint/member, request params, service date/zone, capture time) and trace `raw field → decoded → normalized → displayed/serialized`. Distinguish upstream absence, explicit zero, parse failure, and derived values; preserve unknowns rather than coercing to zero.
- For overnight schedules, separate service-day offsets, wall-clock values, and absolute instants according to the domain contract.
- To verify host time-zone independence, run the identical fixture, service date, source zone, and clock instant under differing host zones that straddle the suspected day/offset boundary (include DST only when relevant). Assert the contracted representation without forcing universal UTC conversion.

## Verify removal as well as creation

For generators/publishers, emit content in an owned test workspace, then revoke/unpublish/exclude it and regenerate **over the existing output directory** (a fresh empty directory hides stale incremental artifacts). Check absence across exposed surfaces (pages, assets, search/feed/sitemap, or deployed responses if in scope) while retaining a still-published item to catch over-broad cleanup. Distinguish local generation from deployment and cache invalidation.
