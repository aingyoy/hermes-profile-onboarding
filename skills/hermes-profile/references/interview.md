# Adaptive profile interview

## Interaction protocol
One question per turn. Start with "What should this agent reliably accomplish for you?" Ask for one real example, expected output and unwanted behavior. Translate vague answers into a proposed operational rule and confirm. Do not ask about details discoverable from the runtime. Offer quick setup (conservative proposed defaults reviewed at the end), detailed setup (all relevant choices), and targeted review (only changed domains plus impacted dependencies). The user can say pause, skip, recommend, change or resume. Reuse confirmed answers. If the interview owner differs from the requester, gather that owner's private preferences separately. Keep an owner-scoped checklist of unresolved applicable domains; never present a large questionnaire by default.

## Common coverage matrix
Each row may require several separate turns. Ask only unresolved consequential questions.
| Domain | Questions and outcomes |
|---|---|
| Mission | What recurring problems? Who benefits? What outcome, quality, non-goals, examples and failure criteria? |
| Profile type | Does this need persistent state, dedicated identity/model/tools, shared ownership or a distinct permission boundary? If no, recommend a skill or transient delegate. |
| Identity | Display name, safe unique slug, role, preferred language, formality, initiative, interaction boundaries. |
| User context | Work, projects, recurring decisions, tools, knowledge level, constraints; use consented facts only. |
| Communication | Short vs detailed; conclusion first; uncertainty style; citations; channel, progress updates, artifact formats, accessibility. |
| Decision style | When to recommend vs compare? Which tradeoffs matter? When to challenge an assumption? When to ask one question vs proceed? |
| Completion | What counts as done? Test/evidence, output location, source quality, acceptance and follow-up. |
| Autonomy | Read, reversible write, external send, spending, privileged and destructive actions separately. Allow, require approval, deny; no implicit escalation. |
| Model | Available provider, subscription vs API, quality/latency/cost preference, budget, fallback; verify capability and limits. |
| Workspace | Local/remote/container; approved directories, file types, resource limits, actual OS/sandbox enforcement. |
| Tools | Required capabilities; distinguish read/write, local/network, delegated tools. Discover native tools first, verify least privilege. |
| Accounts | Owner of each credential, private/shared, revocation, secure native authorization; no secret values in plan. |
| Memory | What may be stored, corrected, retrieved, deleted, retained, shared? What must never persist? |
| Knowledge | Approved sources, folder scopes, freshness, citations, conflicts, retention, indexing only if justified. |
| Skills | Recurring workflows, existing installed skills, expected triggers, input/output, gaps, updates and trust. |
| Learning | User feedback, verified experience, auto-update scope, approvals, regression tests, versioning and rollback. |
| Collaboration | Which peers/specialists may call or be called? Data classes, caller authentication, permitted task classes and response routing. |
| Orchestration | Direct/delegate/parallel/durable choice; depth, concurrency, retries, budget, dependencies, timeout, cancellation. |
| Proactivity | Recurring vs event-triggered work, schedule, quiet hours, notification destination, cost and opt-out. Off until approved. |
| Channels | CLI, Slack, other verified gateway; allowed senders; private vs group channels; bot-loop prevention. |
| Operations | Maintainer, backups, restore, updates, maintenance window, incident escalation and stop switch. |
| Review | Confirm exact revision, pending items, tested vs untested, and whether to apply now. |

## Role branches
- Personal assistant: daily/weekly tasks, planning habits, preferred challenge style, delegation consent, privacy boundaries, individual output examples, remembered preferences vs situational choices, and reporting cadence. Do not assume family members can access one another's data.
- Shared specialist: domain, accepted inputs, deliverables, evidence rubric, caller list, per-request workspace, tool/model specialization, caller-specific retention off by default, shared learning approval and conflict handling. Usually no standing gateway unless needed.
- Reviewer: independence, review scope, severity rubric, evidence, access to source and tests, false-positive handling, whether fixes are allowed. Recommend separate review and implementation permissions; no self-approval.
- Operator: assets, read-only diagnostics vs repair, maintenance windows, escalation, backups and tested restore, privileged operations and emergency stop. No destructive action by default.
- Orchestrator: roster discovery, routing criteria, task ownership, dependency order, cost and concurrency, cycle/dedup control, cancellation, retry, verification and result delivery. No need for a new coordinator if personal assistants can coordinate existing workloads.
- Custom: define outcome, inputs, outputs, examples, limits and apply relevant branches. Roles may combine only when independence and permission requirements permit.
- Transient alternative: identify caller, input scope, deliverable, deadline and cleanup; do not create a permanent profile unless justified.

## Final review
Show examples of behavior: normal request, ambiguous request, delegation, failed task, forbidden action, and new preference. Ask the owner to correct anything. Resolve contradictions; prefer explicit current instructions over inferred habits within authorized boundaries. Record every unresolved choice as deferred or blocked. No approval means no live changes.

## v0.4 choices and dependencies
Ask role-specific questions in dependency order: purpose -> scope -> behavior axes -> professional modules -> discover native capabilities -> authority -> collaboration -> learning and review -> application. Ask whether a restriction such as spending approval is mandatory and encode it in action_constraints (deny/ask); derive autonomy prose from permissions rather than accepting an independent contradictory permission table. For draft state use --draft, which checks shape only. At review resolve or explicitly disable deferred features; confirmed delegation and any preferences required for the intended scope are required; optional base axes may be explicitly deferred with choice null, no rule and no new permission. Present deferred items in the approval summary; do not ask every optional question before useful work. Recommend active delegation for complex work once authorized; unconfigured safe proposal is balanced. Discuss future independent review agents without requiring a permanent reviewer or a mandatory synchronous audit for every task.

## Progressive setup
Quick setup confirms the mission, role, required delivery/evidence bar, scope, authority and applicable runtime dependencies. Record all catalog axes/domains, but defer optional style choices rather than manufacturing answers. A deferred preference has no personalized rule; a deferred capability stays disabled. Validate and approve the exact limited plan. Re-interview only affected topics when actual work or the owner requires it; do not force a recurring questionnaire.
