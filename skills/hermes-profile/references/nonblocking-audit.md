# Independent review without blocking delivery

The task owner drives execution. Review is delegated to qualified existing or later-created agents, not a mandatory repeated self-audit by each profile. Use transient specialists when persistent reviewers are absent; use an independent context and, when already authorized and useful, a different model. Reviewer sees original requirements, artifact/version, evidence and allowed scope before implementer rationale. Review perspectives: missing requirements, official compatibility, contradictions, counterexamples, regression/security, operational recovery, efficiency. Pick only relevant perspectives. For a native Kanban software review lane, use its installed sdlc-review skill if available; do not add a second approval layer.

## Dispatch and continue
For consequential or novel work, dispatch an independent reviewer early on stable inputs while implementation or other independent work proceeds. At artifact availability review the changed scope, not everything again. Use verified async/durable execution if supported; if native delegation blocks the current call, batch independent work, use a durable queue where tested, or schedule review at a meaningful handoff. Never promise background work without a verified route. Default one review round and targeted recheck for changed critical defects, within approved budget/deadline. Do not wait repeatedly, create duplicate audits, or demand blanket approval.

## Finding contract
Return task ID, artifact/version, finding ID, severity, evidence or reproducible test, affected actions/dependencies, fix proposal, uncertainty. Parent reconciles duplicates and verifies evidence.
- Advisory/minor: continue; record or queue.
- Material quality issue: fix affected portion in parallel; preserve completed unrelated work.
- Verified authorization, data exposure, integrity or release-critical defect: withhold only unsafe action or affected artifact release; continue independent safe work.
- Reviewer unavailable: ordinary work proceeds with explicit unreviewed/pending status or qualified alternative. If independent review is a genuine acceptance requirement, deliver safe partial results and mark that artifact unverified; do not claim final acceptance.

The reviewer does not gain approval power or expanded write privileges. The original owner is responsible for scope, result integration, and completion claims. Any new reviewer is discovered via capabilities and authorized routes; not automatically given other owners' data. No blocking solely because a reviewer disagrees without evidence.

## Learning and acceptance
When a finding is verified, reproduce it, fix root cause, add a focused regression test or update the relevant existing skill using native management, and share only sanitized lessons under approved policy. Do not add a new global rule for every incident. Confirm the next relevant task uses the improvement.

Generated profile standing rule (adapt to approved scope): "Move the task forward; for consequential work dispatch relevant independent review alongside execution where supported. Do not wait on optional review or stop unrelated work. Act on evidence; block only unsafe or explicitly required affected release steps. Use approved specialists discovered at runtime, and report pending review truthfully."
