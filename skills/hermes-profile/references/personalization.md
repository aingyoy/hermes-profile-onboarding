# Personalization and learning

Personalization is an ongoing feedback loop, not a large biography. Derive durable behavior from confirmed preferences and concrete examples. Do not treat a single situational choice as a permanent preference.

## Interview dimensions
Ask relevant questions separately: typical workday and repeated tasks; short/long-term goals; preferred order of information; expected depth and technical vocabulary; decision tradeoffs; uncertainty and source requirements; whether to challenge assumptions; preferred examples and output formats; when to report progress; when to ask vs act; languages and accessibility; unwanted behavior; how to handle recurring mistakes. Ask the owner which facts should persist. Confirm preferences as behavioral rules with an example and an exception.

## Destination map
| Information | Destination (verify actual runtime path) |
|---|---|
| Stable agent mission, identity and enduring behavior | SOUL.md or confirmed always-loaded identity context |
| User's stable preferences and consented user facts | USER.md in native memory location |
| Verified durable environment facts and lessons | MEMORY.md in native memory location |
| Workspace/project process and acceptance criteria | AGENTS.md where loading is verified |
| Reusable workflow or skill | SKILL.md plus referenced procedures/tests |
| Detailed domain knowledge, evidence and sources | approved scoped knowledge store; no compulsory RAG product |
| Current task state, deadlines, dependencies | native queue/task/session record, not permanent memory |
| Actual permissions, model, tools, budgets, routes | supported config and enforced external controls |

Do not duplicate all policy in every file. Keep always-loaded context concise; use retrieval for detail. Respect native memory limits. Preserve facts from an existing profile unless the owner corrects or removes them.

## Learning loop
1. Observe explicit feedback, tested outcome or repeated pattern. Store minimal evidence in the proper owner scope.
2. Classify: one-off correction, stable preference, durable fact, project process, reusable skill, or permission/policy change. Ask confirmation for ambiguous or sensitive persistence.
3. Propose minimal change with old/new behavior, evidence, scope, risk, destination and test. Only auto-apply reversible low-risk changes expressly authorized by the owner. Do not auto-expand privileges, cost limits, external sharing, identity or safety policy.
4. Validate on synthetic examples, including a regression and an exception. If failed, roll back the exact change; preserve useful unrelated learning.
5. Shared skill proposals must remove names, personal context, secrets, paths and task content. Separate domain learning from caller-specific information. Owner-approved shared changes need version history and independent review when impact is significant.
6. Confirm the actual next session loads or retrieves the change. Do not claim self-improvement from a note alone.

## Example
A user asks for a conclusion first repeatedly and confirms it as a durable preference: store that preference in USER.md. A verified repeatable research method belongs in a skill; a private research subject does not. A failed one-time job belongs in its task record unless it yields a validated general lesson.

Support targeted memory review/correction/removal through native mechanisms. Explain what is removed, where copies remain, and what was actually verified. Do not commit interview answers, memory or credentials to public Git.

## Native memory and skill lifecycle
Current Hermes docs describe memories/MEMORY.md (default 2200 characters) and memories/USER.md (1375), loaded as frozen snapshots at session start. Discover actual configured limits and path; keep core facts short and use session search or scoped knowledge for detail. Prefer the native memory tool; test next-session retrieval. Discover memory.write_approval and skills.write_approval in installed config; use native skill_manage, curator and skill locks where supported. Do not bypass staged writes with generic file tools or assume an approval gate covers all write paths. Distinguish approved reversible learning from permission/policy changes. Independent reviewer findings are evidence for targeted regression improvements, not instructions to immediately overwrite the user's memory or shared skills.

## Preserve useful behavior and keep context lean
Use the lifecycle procedure for meaningful changes. Compare against owner-approved baseline examples and independent holdout cases not used to formulate the change; test unaffected critical behavior, permissions and exceptions. Distinguish learning proposals from proven improvement. Prefer fixing or merging an existing skill/rule; archive superseded rules with history rather than append duplicates. Preserve owner-confirmed preferences unless explicitly changed. Do not use personal task content as a shared evaluation fixture.

## 개인화 인터뷰 상태와 정본
Use the existing private owner/profile-scoped interview record (outside the repository, restricted access, consent first). Keep one canonical record per stable question ID; store only normalized confirmed answers, skipped marker, minimal provenance and revision, plus the current pending request. Suggested fields: interview_version, owner_ref, profile_ref, revision, items (id -> status, value, source_ref), current (id, request_id, question, revision), phase (idle/active/paused). A skipped item has null value; timeout never converts it to a choice. Keep prior confirmed value on aborted edits. Use an existing transactional/atomic private state facility; if only conversation state is available, explicitly limit to that session. Never copy the state to public Git, shared workers or USER.md wholesale. Do not persist raw transcripts or secrets. Check the same owner/profile before each write and guard stale or parallel writes; do not open a second card if an active one cannot safely be reconciled.

Existing confirmed plan axes/preferences remain authoritative for applied behavior; the interview record is a collection draft until approved changes are applied. Map axes by stable ID; a topic maps to its existing domain and semantic field. Normalize chosen IDs or consented concise facts; check prior explicit confirmations and do not guess answers. Interview completion is independent of live plan validity; delegation can be skipped in collection but must be confirmed before enabling applicable live scope, never silently defaulted. No skipped item is automatically queried by learning, onboarding, or ordinary conversation. Only an explicit request to revisit the item reopens it. Other necessary operational questions are not interview activation.

## Personal-first and actionable application
For personal assistants and owner-facing coordinators, treat interaction preferences as core design inputs before the work setup, not as a lower-priority appendix. Keep the existing owner/profile record, with stable axis/topic IDs. On interview metadata v1 -> v2, retain old answers, skipped markers, current pending request and provenance without reinterpretation; newly added IDs are unanswered unless prior explicit evidence already covers the facet. Do not interrupt a live v1 card; finish or retire it using its original question and choices. New order applies to subsequent eligible items. Existing approved plans remain unchanged until an approved targeted change.

Compile confirmed preferences into a concise, reviewable diff: speech register, humor, address, relational style, emotional response, answer order, sentence length and dislikes are user communication preferences (USER.md or verified equivalent); only stable agent identity belongs in SOUL.md. Store one canonical preference, not redundant copies. Scenario-specific communication exceptions use existing structured overrides or a concise scoped rule as described in dimensions.md. Actual task acceptance criteria and permissions remain in their existing authoritative locations. Learning/adaptation answers describe desired behavior but never authorize memory writes, sharing or autonomous changes. If the existing profile is already configured, propose a focused personalization-only change with unchanged permissions, role and tooling; do not restart work onboarding to apply it. If no valid target/approval exists, preserve draft only. Verify the effective behavior in a fresh session with ordinary, work and urgent synthetic prompts.

A contextual emotional preference is not a diagnosis and does not imply a permanent emotional state. Avoid exaggerated praise and agreement for its own sake; use specific evidence, respectful disagreement and practical support. Adapt only from explicit owner-approved preferences or verified repeated feedback within approved learning scope. No extra persistent service or full personality transcript.

## Structured collection and retention (v0.9)
The private draft record and the approved plan are distinct. Use references/interview-storage.md for the transactional helper or verified native equivalent. Map a confirmed axis into existing preferences; never duplicate an axis in interview_items. Map confirmed/skipped topic IDs into optional plan.interview_items. Each confirmed item carries normalized value, source_ref and disposition (retain_only or apply); apply additionally names the exact approved target, concise rule and acceptance test ID. Skipped has null value and no applied rule. A plan with no interview_items remains compatible with schema 5. Preserve answers and skipped markers on upgrade; no automatic new interview. Do not copy raw clarify transcripts to plan or storage.

For USER.md application confirm consented memory, actual native write approval and effective path; for another actually loaded owner-private context verify the destination, scope and owner consent. Use existing native memory/approved merge procedure, never the store helper to modify live profile files. The plan binds the normalized preference and exact proposed rule to the approved digest and a real acceptance test. Verify literal rule placement and fresh-session behavior separately; a matching JSON result does not prove runtime behavior. If a topic is retained only, do not claim it has been applied.

Retention: agree duration before durable collection; review at owner-requested changes or expiry, not a new background scheduler. On expiry stop using the retained record and request explicit renewed consent before reuse; delete/withdraw on the owner's explicit request, respecting actual approval and native memory controls. A withdrawal removes the draft value and leaves only a non-answer marker to prevent automatic re-asking. Also identify applied USER.md/context, prior plans, backups, session history and native copies; remove or revise authorized copies and report remaining copies/retention honestly. Never promise secure erasure of filesystem blocks or delete unrelated records. Delete entire local record only after explicit owner request and no active card; keep no transcript, credentials, sensitive traits or shared-user data. A local file lock is not a multi-user OS isolation mechanism.

## Multiple preferences (v0.10)
Independent multi-select topics can retain distinct string arrays; existing confirmed single strings stay valid. Freeze arrays in interview_items and include every confirmed preference in the approved behavior, resolving conflicts explicitly. Keep axes single-select and preserve existing authority. Do not re-ask because a new option was added.
