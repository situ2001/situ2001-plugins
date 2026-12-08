---
name: frontend-demo-preview
description: Add or remove temporary frontend demo modes, with local data and preview behavior centralized in a removable Demo module.
---

# Frontend Demo Preview

Use for temporary frontend previews that run without authentication, client-host APIs, or live backend data, and for removing demo code before delivery.

## Core outcome and boundaries

Render the real page and component tree behind an explicit switch (usually `?demo=1`). Centralize the switch, fixtures, and preview actions in one project-local Demo module, explicitly imported at the few integration points that need it so later removal is discoverable.

- Make every temporary behavior traceable to the Demo module; avoid unmarked edits to production defaults, ownership rules, or component behavior that survive deletion without a type error.
- Demo clicks use local behavior or clearly labeled unavailable results—never production writes.
- Preserve production request contracts and authorization; keep the module within the project's ownership boundary rather than modifying shared libraries for one page.

## Adding or changing a demo

Read [references/add-demo.md](references/add-demo.md) for initialization, import-time effects, fixtures, and preview actions. Verify the demo uses local data and safe preview actions while the page without the flag keeps normal initialization.

## Removing a demo

1. Establish the requested scope (and diff base when given). Identify the Demo module, its imports, supporting assets, and demo-only props/actions; preserve pre-existing demos outside scope.
2. Delete the scoped Demo module, then remove its imports so remaining `Demo` identifiers surface in type checking.
3. Run type check and reference search (required for JS or files outside type-check coverage) to remove complete demo branches, supporting props/actions, and unused assets. In mixed conditions, retain production terms (`Demo.enabled || isShareView` → `isShareView`). Never silence errors with `any`, ignore comments, or stubs.
4. Inspect the diff for changes type checking cannot catch (altered defaults, inline fixtures, magic query flags, skipped effects, preview DOM/styles).

Run the repository's type check/lint commands and inspect the diff in both workflows. Respect repository restrictions on starting a dev server and report runtime verification limits when unavailable.
