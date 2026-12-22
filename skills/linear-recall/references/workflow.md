# Linear Requirement workflow

## Linear MCP

Use the connected Linear MCP and follow its live tool schemas and Markdown conventions.

- Introspect and search: `DescribeEntityTypes`, `SearchEntities`, `ReadSkillGuide`
- Read and activity: `RetrieveEntities`, `ListIssues`, `ListProjects`, `ListDocuments`, `QueryIssueActivity`
- Write: `CreateIssue`, `UpdateIssue`, `BulkUpdateIssue`, `PostComment`, `EditComment`, `DeleteComment`, `CreateDocument`, `UpdateDocument`

## Ownership

- **Parent Issue:** overall goal, scope, and an explicit link to the designated Handoff. Other Documents are supporting sources.
- **Handoff:** shared navigation and project-wide constraints with necessary rationale. Link code entry points, requirements, designs, conversation records, transcripts, and resources, stating what each contains and when to read it. State consequential shared constraints directly. Keep task-specific sources and specifications with their Issue; use the parent's sub-issues as the work index instead of duplicating it in the Handoff. Reference maintained repository and skill guidance, retaining project-specific exceptions.
- **Sub-issue:** an independently trackable outcome whose description holds consolidated objectives, scope, and acceptance criteria. Give a local contract one primary record and reference it from related Issues; affecting several tasks does not make it a global constraint.
- **Comments:** the Issue's update history and discussion—intake, confirmations, progress, and evidence. Append by default; edit existing comments only when requested. Use parent discussion for intake whose task ownership is unresolved.

## Ticket scope

An execution Issue is a vertical slice: one narrow, complete behavior demonstrable or verifiable independently across the layers it needs. Describe the outcome and acceptance criteria, not a layer-by-layer implementation list. Put implementation steps in the Issue's checklist. Declare a blocking edge only when another Issue must finish before this one can start.

## Reading and closure

Resolve targets from the request or conversation. For a selected sub-issue, read its Requirement parent. Search when necessary; clarify meaningful ambiguity before writing. Keep Requirements separate.

Reuse context already read in this conversation; refresh when current state matters or changes are known. For discovery, fetch summary fields first; expand descriptions, comments, dependencies, and sources only as needed.

Use the team's workflow statuses to identify closed Issues. Default discovery, progress summaries, and follow-up to open Issues. Read a closed Issue only when explicitly selected or when current open work needs its historical contract or evidence; reading it does not resume tracking.

Closure ends attention to that work. Historical TODOs, unresolved questions, or missing verification evidence in a closed Issue do not become reminders, active gaps, or replacement Issues without an explicit user request.

## Incremental context

Descriptions and Handoff are baselines. Explicit confirmations in comments apply before Digest; proposals and linked sources do not become decisions merely by being recorded. Distinguish agreed intent, observed implementation, and unresolved interpretation. Digest consolidates confirmed changes into their owning records, keeping comments as history.

For each Issue, read comments newer than its Digest watermark, or all comments when absent. Consult older comments only for historical provenance or raw evidence.

When Digest incorporates comments, add or update the `Digest watermark: <ISO timestamp> (<commentId>)` footer at the end of that Issue's description using the latest incorporated comment. Advance the watermark only through comments actually reviewed.

Keep progress history in comments, not in the Issue description. Append an update on the owning Issue when it enables a handoff, reports a new, changed, or resolved blocker, or adds evidence affecting Review or acceptance. Record what changed, link the evidence, and state the next action and owner when relevant. A commit or status change alone needs no comment.

Keep local evidence local when requested. Record a base directory for relative paths and useful provenance: source identity, speakers/timestamps, commits, and observation dates. Current source establishes current implementation; historical checks establish only what they checked.

## Authorization and Review

Choose the skill from the requested outcome even when the user does not name it. Recall is read-only. Triage leaves existing descriptions and Handoff unchanged unless edits are explicitly requested. Consolidate only when the user requests Digest or describes the consolidation they want.

Triage, Digest, Issue creation, and assignment do not authorize implementation or merge. Triage preserves status unless separately instructed. On delivery, record results, actual checks, and unfinished work in a comment and request Review. The human decides Done. Inspect the team's workflow statuses when an intended status's availability is unknown; without a Review state, request Review in a comment and retain the actual status.

## Writes

Read current targets and relevant discussion before editing. Before creating an Issue, check for matching work; reuse discovery results that already cover the scope. Update only intended fields, preserving unrelated data and human edits. Prefer incremental patches over full rewrites for local edits; reread and reconcile after conflicts or before broad rewrites.

Confirm destination records before shortening the source when moving content. Verify saved content and associations from the write response when sufficient; otherwise reread the records. Report partial completion on failure; check an uncertain create before retrying. Multi-record writes are not transactional.

## Write Clearly

Apply these principles, adapted from ASD-STE100 Simplified Technical
English, in chat replies, documentation, and code comments. Adapt them
to the language being used, including Chinese.

- Use the same term for the same concept or object throughout a text.
- Use familiar words in general prose and established technical terms
  for domain concepts.
- Prefer direct verbs. State the action instead of wrapping it in
  abstract nouns or unnecessary introductory phrases.
- Make the actor explicit when known and relevant. Prefer active voice
  when it makes responsibility clearer.
- Give each sentence one main topic. Keep necessary conditions and
  causal relationships clear, and connect related explanations.
- In procedures, put conditions readers must know before the actions
  they govern. Present sequential actions in a clear order.

Preserve meaning, necessary detail, and natural flow when simplifying
language. Preserve exact wording in quotations, code identifiers, and
required formats.
