# Active multi-agent orchestration

## Goal
The receiving profile acts as task owner and actively seeks useful delegation without the user needing to name workers. This is a recommended operating preference for capable personal assistants and coordinators, not an unconditional permission grant. Specialists may also delegate within their own scope. A profile is persistent; a worker is an execution instance. Do not create duplicate permanent profiles merely to run parallel jobs.

## Interview choices
Ask one question at a time, using concrete examples.
- Strategy: direct-first (delegate when distinctly needed), balanced (delegate for measurable benefit), active (automatically seek independent workstreams and specialists for substantive work). Recommend active for an assistant coordinating complex work.
- Worker modes: native transient child, shared specialist profile, durable queue, approved peer messaging, or approved external worker. Choose only verified installed modes. A shared specialist is one persistent sibling profile reusable by authorized callers. A transient child has a bounded task and no assumed long-term memory.
- Review: independent reviewer for consequential work or material uncertainty; routine self-check for simple work. A reviewer must not approve its own implementation.
- Limits: total model calls, cost (if measurable), deadline, concurrency, nesting depth, retries and cancel behavior. Distinguish actual enforced limits from guidance. Use conservative initial concurrency and adjust after measurement.
- Permissions: approve caller, task class, toolset, workspace, information scope and response destination. No worker inherits broader authority than the task owner is authorized to delegate. Never equate a child session with OS isolation.

## Auto-routing algorithm
1. Interpret the actual goal, deliverable, evidence standard, constraints and authority. Select the effective scenario and applicable professional modules.
2. For active strategy, explicitly evaluate specialist availability, independent workstreams, alternative approaches and independent review before substantive execution. For a short direct question, trivial edit or simple lookup, do it directly unless delegation is explicitly needed. Do not manufacture parallel work.
3. Discover available agents and native tools at runtime. Use native delegate_task for bounded independent work where available. Use profile-based delegation only when a verified installed facility can target the intended shared specialist and enforce its scope. Use a native durable task board/dispatcher for work requiring dependencies, persistence or restart if available and tested. Peer messaging is for approved cross-owner coordination, not a substitute for a task queue. Never fabricate tool names or configuration.
4. Create a task graph: parent goal, unique child IDs, deliverables, dependencies, authorized inputs and output locations. Assign independent tasks in parallel within verified limits; sequence dependent tasks. Avoid shared-file races (distinct workspaces, one writer per artifact, controlled merge).
5. Provide each worker the minimum necessary context, exact success criteria, allowed tools, remaining budget and deadline, forbidden actions, evidence requirements and response contract. Retain private user preferences at the parent; pass only task-relevant approved requirements.
6. Collect results, validate evidence, resolve disagreements by checking sources or a separate reviewer. A worker's claim of success is not proof. Integrate artifacts and run end-to-end checks. On partial failure, reconcile side effects, retry only safe transient failures or use an approved alternative. Do not restart successful siblings unnecessarily.
7. Deliver final results in the origin channel. Preserve durable job status where appropriate and record verified reusable lessons under the correct private or shared learning policy.

## Task contract
Parent: task_id, parent_id, originating owner/channel, target role, goal, scope, allowed tools and input refs, workspace, output contract, dependencies, deadline, remaining call/cost/depth budget, data class, acceptance tests.
Child result: task_id, status (success/partial/blocked/failed), output refs, evidence, tests, limitations, side effects, recommended next action, measured usage if available.
Do not claim completion if the final integrated result fails acceptance. Use a timeout and cancellation where the runtime supports them. Do not retry uncertain external side effects.

## Persistent behavior
Install concise routing rules into verified loaded context for every approved caller; do not rely on this profile-creation skill being loaded during daily work. For example (render using the approved plan, not verbatim if incompatible):

"Own the user's outcome. For substantive tasks, actively consider specialist delegation, independent parallel work and independent review. Choose direct handling when small or when delegation has no net benefit. Discover authorized workers and use only verified routes, tools and budgets. Define child deliverables and dependencies, prevent conflicting writes, validate all outputs, and report the integrated result. Preserve privacy and never expand authority. If a required route is unavailable, use an authorized alternative or report the blocker."

Verify the actual runtime tools, routing settings and effective context, then test an ordinary request without naming any expert. A written rule alone does not implement auto-dispatch, hard budget limits or reliable background execution. If an essential boundary cannot be enforced, do not enable that mode.

## Test examples
- Research + implementation + review: independent research and design may run together; implementation waits for decisions; independent review checks the output.
- Two authorized personal assistants request work from the same specialist: distinct task IDs and data/workspaces, no private memory leakage.
- Multi-source investigation: independent evidence gathering, then synthesis and contradiction check.
- Simple request: direct answer, no unnecessary children.
- Simulated failure: partial completion, safe retry, no duplicate side effect.
- Unapproved specialist or external tool: deny the route; no hidden privilege escalation.

## Single source of truth
The delegation preference is the source of the base strategy: A=direct_first, B=balanced, C=active. A custom choice must name one of these strategies. Scenario-specific delegation overrides derive their strategy the same way. The plan's orchestration.strategy is a checked projection of the base choice, not a second independent question. If any effective strategy is active, explicit delegation permission and verified worker modes are prerequisites. Do not silently downgrade; explain the conflict and ask the owner to choose a compatible scope or supervised mode.

## Match the plan to the installed Hermes backend

Inspect the caller's actual delegation settings and tools in the surface that will execute the work. Use the [delegation guide](https://hermesagent.com/docs/user-guide/features/delegation) and local help. Check again in a new session after changes.

| Intended behavior | Native route and evidence |
|---|---|
| Short independent tasks | With the default backend, delegate_task uses a common child configuration. Verify inheritance or the configured delegation model. Per-task model/provider arguments are not supported by this backend. |
| Different models for different tasks | Where installed, the official advanced-delegation plugin provides model_map under delegation.backend. Check the configured options and which option was actually used. A model choice alone does not create a persistent agent. |
| Named persistent specialist | The same plugin offers profile_routes. Verify the caller's delegation.backends.profile_routes.profiles allowlist, selected profile, account, persona and terminal policy. This can grant use of the target's credentials. A Kanban description alone does not establish this route. |
| Dependencies, restart or durable handoff | Verify the native Kanban dispatcher, worker description, assignment, isolated output, recovery and final delivery. Use external workers only with an approved, verified route. |

Only one delegation backend is active at a time. With the plugin's route backends, the default child model/provider pins do not determine routing. Do not install a plugin, modify account sharing or silently switch backends when a route is unavailable. Test with ordinary language and compare observed route metadata to the intended target. A missing plugin, refused task, unavailable model or fallback must be visible in the report. See verify.md for the acceptance matrix.

## Limits and asynchronous behavior
Read references/nonblocking-audit.md for reviewer routing and findings. Flat depth 1 is the starting proposal, not a reduction in active collaboration: siblings can still run concurrently. Plan limits are proposals. Verify delegation.max_concurrent_children per parent, plus any separate asynchronous limits. In 1.1.2 delegation.max_spawn_depth has a floor of one and orchestrator_enabled controls nested orchestration. To forbid all delegation, deny the relevant tool and verify refusal. A child inactivity timeout or iteration cap alone cannot enforce the whole task deadline or total model calls. Raise depth only for a real dependency and budget. Native delegate_task may wait in one-shot/cron/Kanban or inline contexts; use durable Kanban or verified async delivery if parallel execution outside a call is needed. Do not claim asynchronous operation without testing the surface. Continue unaffected tasks when an audit is pending. For future agents discover role descriptions and skills at routing time, then use existing authorized routes; register new capabilities after checks, not automatic privilege expansion.

## Evidence-based worker selection
For each task choose from currently authorized and verified routes first. Among eligible workers prefer relevant, recent, independently checked outcomes for the same task class; consider quality, availability, rework, latency, cost and resource use. Keep sparse owner-scoped evidence in existing task/review records when authorized, not a new always-running scorer. Unknown performance is not failure or proof of skill: use a bounded low-risk trial or supervised route if justified. Do not rank by unsupported precision, model brand, self-reported confidence or one success. Never expand authority or bypass required independence based on scores. Recheck evidence after model/tool/version changes; use verified alternatives and preserve completed work on failure. See lifecycle.md for outcome ownership.
