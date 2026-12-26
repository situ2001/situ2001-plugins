---
name: linear-digest
description: Reconcile incremental Linear activity and conversation evidence into Issue descriptions and the Handoff when the user requests consolidation.
---

# Linear Digest

On every invocation, read and follow the shared [Linear Requirement workflow](../linear-recall/references/workflow.md).

1. Read the complete current Handoff, relevant Issue descriptions, and incremental context. Include decisions and evidence from this conversation.
2. Reconcile changes into their owning records. Preserve consequential constraints, rationale, relevant rejected alternatives, and unresolved questions with what would settle them. Ask before deciding a change in goal or scope.
3. Remove superseded details from the baseline. Leave progress logs and temporary investigations in comments. Verify linked evidence before replacing inline context with a reference.
4. Check that a fresh Recall can recover the current decisions, constraints, and open questions without replaying old discussion.

## Advancing the watermark

Review all pages for each Issue. Save changes to the owning records before or together with the watermark. Set the final line of the Issue description to `Digest watermark: <ISO timestamp>`. Use the latest fully reviewed Timeline `at` or reply `createdAt` covered by this Digest.

Skip entries already reviewed at the boundary and updates caused solely by the previous Digest. If nothing new remains, leave the watermark unchanged. Report meaningful changes, links, and remaining decisions.
