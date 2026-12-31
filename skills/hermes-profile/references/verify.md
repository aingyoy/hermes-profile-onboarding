# Acceptance test matrix

For each applicable test record status PASS, FAIL, NOT TESTED or N/A, installed version, timestamp, observed result and evidence reference (redacted). Static inspection is not runtime evidence. Use synthetic canaries and non-destructive actions. Obtain explicit permission for live messages, charges or changes.

| Area | Test / acceptance |
|---|---|
| Identity | native profile listing and new session identify the intended home and role; no collision |
| Authentication | harmless model request works under intended account; secrets absent from logs |
| Personalization | three representative prompts follow approved preferences and exceptions; owner corrections persist only as agreed |
| Context | actual new session loads relevant identity, memory and workspace AGENTS rules |
| Memory | synthetic fact retrieval, correction and removal verified; unauthorized profile cannot retrieve it |
| Tools | required read/write tools function; denied tool/path blocked with dummy resource |
| Isolation | unauthorized profile cannot read canary via file, shell, memory, shared specialist or result channel; actual OS/sandbox boundary checked |
| Skills | new session discovers and uses intended skill on representative task |
| Peer messaging | authorized request/reply correlates to ID and owner; forbidden route rejected |
| Automatic delegation | simple request stays direct, composite request routes without naming a worker, forbidden target is refused, original thread receives exactly one integrated answer |
| Routing evidence | correlate requested role, actual backend, selected label, provider/model, fallback, tools, task ID and returned artifact where visible. Mark unavailable fields unobserved |
| Parallel execution | use two independent synthetic jobs. Confirm overlapping start/end intervals and separate workspaces. Check a successful sibling survives one failure. Distinguish background acceptance from final delivery |
| Shared specialist | two callers use same role; workspace, inputs and results isolated |
| Queue | dependency order, duplicate claim, cancellation, restart, failure and delivery tested if enabled |
| Limits | finite depth, cycle detection, concurrency, deadline, retry and cost enforcement observed |
| Reviewer | independent review flags seeded defect; no unauthorized write or self-approval |
| Self-improvement | synthetic lesson classified, approved edit tested, private data excluded, rollback succeeds |
| Automation | approved temporary test job delivers once to correct owner; test schedule removed |
| Recovery | restore test backup in safe location; no repeated external side effect |
| Upgrade | configuration and essential behavior rechecked on changed runtime/model |

Required test failures block affected functionality; leave it disabled or supervised. NOT TESTED is not PASS. Report whether the profile is ready for its approved scope, ready with limited capabilities, or blocked. No claim of perfect personalization or guaranteed compliance.

## Recording results

After applying a change, append one entry per attempt to execution_records. Use the approved plan digest, test ID, runtime version, timezone-aware observation time, status, observed behavior and a private redacted evidence reference. Keep earlier failures when a later retry succeeds. Example shape:

```json
{"test_id":"discover","plan_digest":"<approved digest>","version":"<installed version>","time":"2026-01-02T09:00:00+09:00","status":"PASS","observed":"The selected profile opened the reference and followed the brief","evidence":"session-01"}
```

Run `python3 scripts/validate_plan.py PLAN --verify-results`. This repeats approval checks and requires the latest recorded outcome for every planned test to be PASS. Observations must match the approved digest and follow approval in time. Keep optional or N/A cases outside the required set. Do not delete failed checks or silently downgrade scope. Record incomplete scope explicitly, preserve unaffected work, and re-plan any changed scope. Inspect evidence yourself before reporting verified behavior.

## Profile review
Compare current behavior with owner-approved examples, inspect drift in configuration and skills, check stale memory and unauthorized sharing, and propose focused changes. Do not treat model-generated summaries as proof. Re-run impacted tests after any change.

## Targeted checks
Test that ordinary requests discover and use relevant native skills, not just see their names. Seed missing requirements, unsupported assumptions and a regression; reviewer receives original requirements and artifact, independently identifies issues, returns evidence; parent proceeds on unaffected task while review is pending. Verify unavailable reviewer produces explicit pending/limited status, not fabricated PASS or repeated waits. Test a newly authorized expert is discovered, denied routes remain denied, and learning goes to the proper skill or memory. Test blank approval, blockers, changed preflight evidence, action restriction conflicts, invalid mode, draft/apply distinction, and post-approval execution logging. Test the official installer and skill availability in a fresh session. No requirement for every optional skill or reviewer to be enabled before unrelated work.

## Lifecycle acceptance examples
Use small representative fixtures proportionate to the changed scope, not a mandatory audit of each daily task. Record evidence in existing native records when available and authorized.
- Minimal setup: defer optional style axes, confirm delegation and all required scope/permissions; no deferred rule is rendered and no optional capability becomes enabled. Later focused change preserves unrelated settings and invalidates prior plan approval for the revised scope.
- Outcome ownership: seed one failed worker and one successful sibling. Parent preserves successful output, reconciles uncertain side effects, tries an authorized useful alternative within limits, validates integrated result and delivers it or names exact remaining blocker.
- Growth/holdout: improvement succeeds on target case but worsens an untouched core preference or acceptance case; do not promote it. Roll back the exact change and retain unaffected learning.
- Professional performance: compare real or synthetic task outcomes against explicit rubric and independent evidence; role label and self-report alone cannot certify competence.
- Worker routing: select a qualified authorized worker for the task; reject a high-scoring unauthorized route; handle a new worker with a bounded low-risk trial only when justified.
- Model change: run scoped baseline and holdout cases on new model before relying on changed capabilities; preserve verified fallback or disable affected scope if failed.
- Context hygiene: consolidate conflicting/duplicate rules under authorized change, verify actual loaded context and keep original owner intent; no additional recurring service.
- Blind-spot review: seed a missing requirement; independent reviewer identifies it, parent continues unrelated work and updates a targeted existing test or skill only after evidence and approval as required.

## Korean explicit interview acceptance
Test using synthetic owner preferences in an authorized real card-capable surface and installed version. Observe actual tool calls and UI, not just a text imitation.
- Fresh session without completed role/mission: owner says 개인화 인터뷰 시작; first eligible question appears in Korean as exactly one native clarify question. Normal messages and quoted commands create no card.
- Confirmed prior axis/topic is not asked, even across restart; explicit skip remains unconfirmed and never auto-reopens in either onboarding or normal work. Explicit revisit opens only requested skipped item.
- Timeout/cancel/undelivered/tool error or unanswered result leaves current question intact and pauses; no new call until explicit start/continue. Verify actual card transport; native text fallback is not a card PASS.
- Custom answer maps to stable ID or stays pending until clarified. Late/duplicate/wrong owner or parallel response cannot overwrite state; an interrupted edit retains earlier confirmed answer.
- No consent/no durable storage: no persistent state or claim of cross-session resume. No profile or permissions changed by collection. Confirm real next-session trigger after authorized context configuration if skill discovery alone does not reliably trigger.
- Run offline interview_state tests; they establish result classification and selection only, not actual UI or storage enforcement. Preserve existing onboarding and plan tests.

## v0.8 personal-first acceptance
- Explicitly request a new owner-facing personal assistant or personal coordinator without completed work information. The first eligible core card concerns interpersonal style (normally tone); subsequent core cards precede work questions. Confirm that specialist/reviewer/operator setup still begins with purpose and evidence, and normal conversation never starts an interview.
- Verify the ordered helper returns all 37 stable IDs exactly once, with the core as its prefix. v1 confirmed/skipped items and paused current question survive the metadata update; new IDs do not reopen old answers.
- Ask a synthetic owner to choose friendly honorific speech, no humor, a custom address, coach relationship, empathy first, conclusion first and short sentences. Confirm the choices are independent and reflect in ordinary responses after authorized application, without changing job role, tool permissions or memory scope.
- Test the four relationship alternatives against the actual card surface. Where native skip is not separate, display three alternatives plus explicit skip and mention coach through Other; direct input must remain possible. Verify multiple dislikes through free text and absence of flattery regardless of selected preference.
- Set distinct routine, professional and urgent interaction rules. Test ordinary chat, a work request, a learning request and a synthetic urgent task. The correct scoped exception applies without removing evidence, safety, or permission requirements. Existing scenario precedence stays unchanged.
- Test approved focused update on an existing configured profile without a complete repeat interview; no duplicate rules or unintended changes to credentials, models, delegation, memory or professional competencies. Confirm no consent means draft only. Timeout during personal setup pauses, not jumps to work questions.
- Offline tests verify catalog/order/state selection only. Actual clarify UI, native transport, secure persistence and effective behavior require installed-environment acceptance.

## v0.9 audit closure tests
Run all offline tests; include test collection/compilation, explicit card policy, normalized question, wrong result shape, stable IDs, catalog domain/choice/order cross-check and topic plan digest/target/test linkage. In a local private synthetic directory test helper begin/finish, two competing responses, stale revision, duplicate response, restart/read, paused edit, simulated failed rename, expiry, withdrawal, purge and cross-owner rejection. For actual Hermes acceptance on each intended surface observe begin → native clarify card → finish, actual state file/native transaction, new session resume, non-card refusal, and one approved topic change in effective USER.md or owner-private context. Verify actual file placement, next-session behavior, native write approval, and cross-user OS isolation separately. Record NOT TESTED when unavailable. No global release of unverified persistence or profile application; unrelated verified work continues.

## Read-only review and recovery

- Ask for 개인화 설정 재검토 on an existing profile. Compare published, installed and loaded evidence. Confirm no question, new session, automatic install or write. Verify status reveals only progress, with unavailable and expired state distinguished from zero completed items.
- After timeout, import a confirmed, skipped or withdrawn answer for that question under prior consent. Verify no automatic resume and no repeated question on explicit continuation. Withdraw a paused edit and verify continuation still works.
- Correct a different item during a pause. Confirm the previous question stays paused after the correction. Test literal address entry, skip, cancellation and timeout with a previously confirmed address. Check the applied rule uses the confirmed address and never the generic menu label.

## v0.10 acceptance
Generate all 37 card specs, verify every real option is selectable, the nine independent topics use multi_select, choices_offered matches and no mixed skip is saved. Run synthetic single/multi/Other/skip/cancel/restart tests and plan digest tests. In a real card-capable Hermes session check visible Korean question, all options, Other, selected values and no deadline after approved native timeout configuration. Test explicit cancel and resume. Do not claim synthetic tests prove Paseo rendering or an installed version supports unlimited waits.
