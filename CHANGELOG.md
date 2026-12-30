# Changes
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
