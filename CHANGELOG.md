# Changes

## 1.1.1
- Keep interview questions and replies in the originating Hermes session. Add an optional aggregate-only status view for verification.
- Reject inconsistent pending cards before reporting progress or committing an answer. Preserve the issued card across upgrades.

## 1.1.0
- Document how to resume a mobile interview from an archived conversation or verified same-owner records after a skill update.
- Separate mobile interaction, native Hermes delegation and explicitly requested Paseo workers. Preserve the existing interview format, catalog IDs and plan schema.

## 0.11.0
- Add a read-only Korean personalization review and a value-free status report for the core or full interview. Distinguish repository, installation, session, saved choices and applied behavior.
- Fix resume after importing a prior decision or withdrawing a paused edit. Preserve an interrupted question across a focused correction and keep previously withdrawn items withdrawn on skip.
- Ask for a concrete form of address when a category is selected. Preserve existing answers during correction and reject category labels as applied names. Keep the 37 stable IDs, nine multi-select topics and existing plan schema.
- Document checks for Paseo mobile cards without changing providers, timeouts or live profiles.
- Defer upstream annotations in the contract test so Python 3.9 can run the selected functions.
- Use open-ended native input for literal addresses. Pause ambiguous empty replies on transports that merge cancellation with Skip. Capture the plan option ID from the displayed behavior-axis card, keeping free text unmapped.

## 0.10.0
- Nine multi-select topics, full native choices, explicit skip handling, exact response echo and list preservation through storage and plan validation. Expand missing options without changing stable IDs.
- Unlimited clarify wait preferred via the installed runtime's supported config key (0); legacy precedence, approval and cancellation preserved. Actual installed UI and timeout must be tested.
- Fix undiscovered test method and add generated-card and multi-select regression fixtures.
## 0.9.1
- Require each applied interview rule to match its entire proposed change. Put each rule in a separate change entry and review affected plans again.
- Reject the reserved Korean skip label even when surrounded by whitespace.

## 0.9.0
- Address v0.7 audit against v0.8: explicit native-card-only single-select policy, trimmed question matching, reserved skip, neutral choice notice and reuse mapping.
- Add opt-in local POSIX transactional draft state helper (native verified storage preferred), CAS/revision, owner/profile binding, atomic file updates, pause/recovery, retention and withdrawal. No daemon or database; unsupported environments use session-only collection.
- Optional digest-bound interview_items in schema 5, catalog/domain/order validation and application target/test binding, preserve old approved plans without the field. Actual application still uses existing approved native paths.
- Fix v0.8 regression-test indentation and add synthetic storage/plan tests. Actual Hermes card delivery, identity isolation and effective profile behavior remain separately tested requirements. Expired pending requests retain only an opaque recovery token in reads; paused route changes cannot silently discard the pending item. Applied topic rules must match a proposed owner-private context change.

## 0.8.0
- Personal-first onboarding for owner-facing personal assistants and coordinators; preserve work-first specialist, reviewer, operator and nonpersonal coordinator routes. Explicit personalization remains independent and never starts in routine chat.
- Add 10 optional communication/relationship facets (speech register, humor, address, emotional response, answer order, sentence length, adaptation, routine/professional/urgent exceptions), plus coach through the relationship choice/Other. Preserve all prior IDs and meanings, schema 5 and catalog choice revision. Interview metadata v2 defines core/full question order; no forced re-interview or permission expansion.
- Add ordering helper and regression fixtures, targeted personalization application and real-surface acceptance criteria. Native card delivery, state persistence and actual behavior remain environment-specific; no new runtime/service.

## 0.7.0
- Explicit Korean personalization interview before role/mission setup, with native one-question clarify cards, no routine auto-interview, stable question IDs, confirmed-answer reuse, explicit skip/revisit and timeout pause.
- Translate existing 12 axes and add 15 optional domain facets; no new behavioral axes or permission grants. Interview metadata version is independent of the unchanged plan schema and catalog choice revision.
- Add pure result classification and question-selection helpers with synthetic regression tests. State persistence, actual card delivery and fresh-session triggering require real Hermes acceptance. No separate skill, service or interview engine.

## 0.6.0
- Use the canonical GitHub skill directory for both preview and install. Pin the intended profile, verify the Hub record and installed files, and update without forced replacement.
- Plan schema 5 and catalog 2026-12-31.2 distinguish preflight evidence, approved changes, acceptance checks and execution results. Migrate old plans explicitly before new changes. Existing profiles do not need to be recreated.
- Check Hermes profile names, active domains, caller-specific worker routes and approval times. Reject duplicate JSON keys. Add --verify-results for evidence completeness without live changes.
- Refresh context precedence, account inheritance, plugin-backed delegation, per-parent limits, reviewer isolation and actual route evidence. Extend offline regression coverage.

## 0.5.0
- Outcome ownership, evidence-based competence and worker selection, targeted blind-spot/root-cause learning, independent holdout regression tests, model-change resilience and context hygiene.
- Progressive setup: optional base preferences may be explicitly deferred; delegation, scenario overrides, required scope, approvals and enabled capability safeguards remain validated. No schema/catalog bump; unchanged approved plans remain valid.
- Reject unknown/duplicate verified worker modes and handle malformed delegation choices; add offline regression fixtures.
- Lifecycle rules are generated into verified loaded context, not a new mandatory audit layer or runtime service. Actual Hermes acceptance remains environment-specific.

## 0.4.0
- Native-first skill discovery and install wrapper; standard skills/ tap layout.
- Non-blocking independent review with scoped release gating, future specialist discovery and targeted regression learning.
- Approval evidence/time checks, preflight digest binding, separate execution records, blocker/mode checks, explicit action restrictions and draft-only validation.
- Flat initial worker depth, separate catalog revision and explicit migration, role and reviewer constraints.
- Runtime-aware memory, auth, context, delegation and skill lifecycle instructions.
- Regression tests expanded. Actual installed Hermes and native install not exercised by this change; do not treat static checks as runtime certification.

Native capability inventory verifies coverage for selected modes while allowing unrelated optional capabilities to remain deferred. Native review-lane skills are reused where appropriate.
