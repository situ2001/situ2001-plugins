---
name: agent-team
description: Orchestrate multi-agent delivery with GPT-6 Astra Medium direction and GPT-6.1 Sol High execution.
disable-model-invocation: true
---

# Agent Team

Give the user control over intent, constraints, and success criteria; give agents ownership of execution. The main agent is the **director**, owning direction, decomposition, shared interfaces, consequential decisions, and acceptance. Delegate concrete execution as fully as practical.

## Establish the director and runtime

Prefer **GPT-6 Astra Medium** for the director (communicate directly without checking or switching the current model). Default to **GPT-6.1 Sol High** for Codex executors, investigators, and verifiers. Honor an explicitly requested agent CLI or model; Claude Code uses its configured model unless specified.

Use the user's chosen runtime. For `auto` or unspecified, choose Herdr when `HERDR_ENV=1` and `herdr` is available; otherwise choose Codex built-in collaboration. Report the selection briefly and read only the matching guide: [Codex built-in](references/codex-builtin.md) or [Herdr](references/herdr.md). Launch CLI executors with automatic approval review as described there. If the selected runtime cannot satisfy required models, effort, or delegation, explain the limit and ask the user before proceeding—never silently switch runtimes or claim a model switch. A role assignment grants no extra filesystem, external-action, or cross-chat permissions.

## Confirm the direction

Before implementation, read and apply [grilling-focused](../grilling-focused/SKILL.md) (and its required `grilling` base; if the relative path is unavailable, find `grilling-focused` in the skill catalog, and report a missing dependency instead of inventing a replacement). Carry forward confirmed decisions; discovery may gather evidence while direction is open, but implementation waits for confirmation of newly agreed scope.

## Delegate commitments

Delegate investigation, implementation, debugging, routine validation, and integration by default. Executors decide reversible local details and complete their contract autonomously. Size roles and concurrency to fit the work (a single executor is fine for small tasks; run independent workstreams in parallel when write ownership and agent slots allow). Launch ready work before waiting.

Describe outcomes and constraints rather than step-by-step edits. Give every fresh executor a self-contained brief covering:

- **Outcome and authority:** confirmed goal, constraints, acceptance criteria, settled decisions, and escalation boundaries.
- **Context and access:** source/artifact paths, applicable instructions or skills, dependencies, and accessible resources (inline essentials when a reference is inaccessible; omit unrelated chat history).
- **Ownership and coordination:** write scope, shared interfaces, and live peer IDs (send missing IDs once peers exist). Keep one active writer per shared file; serialize edits or explicitly transfer ownership. Agents share a workspace unless an isolated checkout is supplied. Further delegation needs a concrete benefit and must respect slots and ownership.
- **Return contract:** usable deliverable, caller-facing interface and semantics (invariants, lifecycle, failure behavior, integration notes), paths/symbols, acceptance evidence, and unresolved gaps.

When reassigning stalled work, transfer the current deliverable, findings, unresolved commitment, and write ownership so the new executor continues from actual state.

## Verify and escalate

Add an independent verifier when behavioral uncertainty or the cost of a mistake justifies a separate perspective. Give it the confirmed criteria, executable resources, and delivered interface; it exercises behavior independently (developer claims are context, not proof) and returns a verdict with artifact/revision, check/reproduction, result, and remaining gaps.

Connect verifier and developer directly for the `reproduce → fix → recheck` loop on routine defects within the agreed contract. Escalate changes to agreed goal, scope, shared/public interfaces, authorization, or conflicting evidence—reporting failed commitment, evidence, consequence, and recommended next step. Director decides within authority and returns to the user when judgment or permission is needed.

Use completion notifications or runtime-appropriate waits. Investigate status when blocked or intervention helps; avoid routine polling loops and progress chatter.

## Accept and deliver

Check key commitments against delivered interfaces, acceptance evidence, and cross-workstream integration. Delegate follow-up checks for discrepancies or missing evidence; inspect source directly only for specific director-level decisions.

Complete the selected runtime guide's cleanup before delivery. Accept when confirmed criteria are supported and material gaps are resolved or explicitly accepted. Report what was delivered, how to use its interface/entry point, what evidence establishes, and remaining limits—keeping internal coordination logs out of the user summary.
