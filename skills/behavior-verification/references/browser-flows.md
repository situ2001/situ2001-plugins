# Browser checks and E2E

Use a real browser when the uncertainty depends on layout, focus, scroll, navigation, hydration, browser APIs, or a full user journey. A failed automation setup is not an application failure.

## Scope and entry

Prefer an existing focused browser test, then an already running authorized app, then a temporary entry importing the real component and CSS/providers through the project's build transforms. `page.setContent` with a recreated UI does not verify production code, and a Web browser does not replace a native/Hippy host.

Label the evidence tier accurately:

- **Browser component check:** real component in a temporary page; routing/startup may be absent.
- **Browser integration with fixtures:** real app flow with named external boundaries replaced (report as fixture-driven even if located in an `e2e` directory).
- **E2E:** user actions through the real app and stated real services in an authorized environment.

Verification alone does not authorize real payments, messages, or destructive operations.

## Probing one browser API without starting the app

For an origin-dependent browser API rule, intercept a disposable document URL under the relevant authorized origin with `page.route(..., route => route.fulfill(...))` and navigate to it (`page.setContent` on `about:blank` lacks that origin). Leave the disputed resource unmocked and assert its browser effect (e.g., canvas export after a redirected image). Run original and fixed code in fresh contexts so image caches, cookies, and service workers do not bleed across runs.

## Deterministic boundaries and assertions

- Start with a fresh browser context, explicit viewport/storage/auth state, and verified build currency (stale servers silently test old revisions).
- Install `page.route` interception before navigation/triggers, validate request URL/method/body, and fail unexpected app API calls instead of returning blanket success. Account for caches/service workers, and note that `page.route` does not intercept SSR server-side requests.
- Hold and release responses explicitly when ordering matters; trigger requests through real UI actions using accessible roles/labels.
- Wait on bounded locators, events, or responses registered before the trigger. `networkidle` is unreliable for polling apps; disable test retries while establishing a deterministic reproduction.
- Prove hydration with a real client interaction (SSR HTML alone is insufficient). Prove layout fixes with bounds/overflow assertions or a screenshot after fonts/assets settle (a screenshot alone is not an interaction check).
- Trigger the real producer for browser-generated events/errors; synthetic events test consumers only. Capture page errors and failed requests, and inspect exit status after `browser.close()` in `finally` (with shared browser connections, close only contexts created by the check).
