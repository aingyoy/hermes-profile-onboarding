# Multi-agent collaboration

## Architecture
Personal profiles are peers. Shared persistent specialists are sibling profiles, created once and called by multiple authorized peers. Transient subagents are created on demand and do not require a permanent profile. A dedicated coordinator is optional; introduce one only for demonstrable workload or scheduling needs. Profile names and routes are discovered, not hard-coded.

## Routing
| Request | Preferred route |
|---|---|
| Simple, low-risk request | direct execution |
| Short independent parallel work | native transient delegation |
| Named specialist with distinct tools/skills/model | installed version's verified profile-based delegation |
| Peer discussion or shared user decision | authenticated, authorized peer messaging |
| Long work with dependencies, restart or handoff | native durable Kanban/queue if present |
| Independent review | authorized reviewer with appropriate evidence and restricted write access |

Inspect installed features and help before choosing. Advanced Delegation, profile routes, bot messaging, Kanban and dispatcher capabilities may vary by release. Do not install a plugin or assume its config syntax without approval and verification. Register descriptions of actual specialist capabilities if supported. Do not duplicate profiles under each assistant. Configure caller routes on each intended caller, and target permissions where enforced. Verify actual allowed and denied routes. No unrestricted bot-to-bot chatter.

## Policy and runtime
- Build a directed caller/target/task/data allowlist. Obtain each affected owner's consent for cross-owner sharing. Default deny new routes. Authenticate the request origin; do not trust identity claimed in free text.
- Classify payloads as public, approved shared, owner-private or secret. Pass only necessary approved data; never pass secrets or full personal context by default. Isolate workspace and results per request. A shared specialist may retain sanitized domain knowledge only under its policy.
- Every task has unique ID, parent ID, origin owner/channel, caller, target, allowed input references, workspace, expected output, acceptance criteria, deadline, budget, remaining depth and classification. Worker returns matching ID, status, output reference, evidence, blockers and cost if measured. The first assistant owns final validation and delivery.
- Set measurable limits. Proposed starting values, not Hermes defaults: max two concurrent workers per shared server until tested, max delegation depth one, one retry for confirmed transient failures, finite deadline and budget, no cycles. Tune for hardware, model and actual enforceability. If actual control is missing, use manual/supervised coordination or keep the route disabled; a prompt is not a resource lock.
- Durable tasks require atomic claim, deduplication, dependencies, cancellation, resumable status and correct delivery. Prefer native guarantees and test them. Do not automatically retry a write/send/charge whose outcome is unknown. Reconcile first.
- Avoid recursive messaging: ignore self-originated or already handled events; replies must correlate to task IDs; cap exchanges; terminal status stops auto-replies. Do not enable all bot messages indiscriminately.
- Re-evaluate caller/target capabilities after profile addition, skill update or model change. New profiles are discoverable candidates, not automatically authorized.

## Route records

Keep one caller's outbound routes in each plan. For each enabled specialist, peer or external mode, include at least one matching approved_routes entry. Record mode, caller (the plan's target_slug), target, task_scope, data_scope, owner_authorization_ref and a boolean cross_owner. For different owners require isolation_verified, approved sharing and evidence from both parties. A separate return message is correlated to the original task, never implicit permission to start a new one. For transient work or a durable queue, confirm the installed tool or dispatch policy in native_capabilities. Validate actual runtime restrictions for all modes. Check the combined graph for loops before enabling cooperating profiles.

## Always-loaded rules
Place concise routing criteria and ownership policy in a verified loaded context for each caller. Keep detailed procedure in the relevant skill. Configure actual routing, permissions, budget and execution limits using supported settings or enforced controls. An optional skill alone cannot guarantee automatic cooperation.

## Acceptance scenarios
Ask each personal assistant in natural language for the same specialist task without naming the specialist. Check both route to the same specialist role, but inputs/results stay isolated. Test permitted peer request, denied private request, simultaneous jobs, duplicate ID, cycle, timeout, cancellation, restart and correct return channel as applicable. Disable features that fail required security or delivery tests.

## Reviewer integration
Review is a specialist capability independent from execution. Discover eligible existing reviewer profiles, qualified specialists, or transient workers; future profile registration includes actual skills, authorized callers, test evidence and review perspectives. Findings are advisory except verified blocking defects in the specific action/artifact; the parent owns prioritization and continues unaffected work. Start with flat depth 1. Never hardcode legacy Kanban skills: current versions may inject KANBAN_GUIDANCE natively.
