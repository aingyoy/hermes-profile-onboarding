# Profile dimensions and professional modules

This is a configurable work-preference assessment inspired by multi-axis inventories, not MBTI, a validated personality test, or an assessment of the user's mental traits. No forced type, inferred identity, or population score. Answer for the desired assistant behavior, not for what type the user is. Use the user's language; the catalog provides Korean examples.

## Interview
Read templates/choice-catalog.json and ask one axis at a time after mission and role. Use A/B/C as anchors, allow custom or skip, present a realistic scenario and ask which behavior would be best. A and C are not good/bad rankings. Ask for a contrasting example when an answer is unclear. Confirm a proposed default rather than silently choosing it. Preserve explicit answers; do not infer from spouse/colleague. Separate stable preferences from task-specific choices. For each custom choice record a short operational instruction and an acceptance example; check semantics against all other choices and permissions. A custom preference cannot create a new capability.

A descriptive label is optional, e.g. "direct / evidence-first / collaborative". The actual axis values and scenario exceptions are authoritative; a label never changes rules. Do not mirror the user's personality at the expense of professional judgment. Respectful correction and truthful reporting are invariant at all levels.

## Extend without contradictions
Each axis has one recorded base disposition: a confirmed choice or an explicitly deferred optional axis. Delegation must be confirmed; all scenario overrides must be confirmed. Add a scenario override only for a named scenario and axis. A single canonical scenario is selected per task using explicit priority: high_stakes > urgent > family_shared > professional > learning > routine. Never choose a lower scenario to bypass a constraint. User can specify a different preference for a task, but cannot bypass authorization. For multi-context tasks use per-subtask scenario where needed. Override one axis only; others inherit base. No free-form overriding of permissions or mandatory quality checks. If a new axis is proposed, identify its distinct behavior, compare for overlap, define choices and exceptions, then version the catalog and migrate existing plans with explicit review. Unknown axes or options block approval. Never auto-promote an unknown option.

## Professional competency
Choose zero or more modules separately from style. For each, ask the domain, recurring use cases, input and output format, workflow, sources/tools, quality bar, evidence, unacceptable failures, limits, escalation, and a realistic test. Levels: assist = advise/draft, execute = do authorized work and verify, lead = design and own outcome within authorized scope. A level does not grant any tool or permission or prove expertise. For independent review, prohibit implementation of the same artifact under review (split roles or reassign). Use task-specific acceptance criteria even when preference favors speed. Existing skills must be discovered and verified; do not assert expertise from a persona. Custom modules need a distinct ID, a defined scope, deliverable, acceptance test and approved tools; update the catalog under review, not the live plan ad hoc.

## Rule precedence and conflicts
1. Actual OS/tool/account controls, law, safety and data owner authorization (deny is not overridden by style or role).
2. Approved explicit action permissions, resource limits, route allowlists and data boundaries.
3. Role obligations and task acceptance criteria (evidence, independent review, completion).
4. Current authorized request and approved scenario overrides.
5. Confirmed base preferences and optional defaults.

Examples: "take initiative" with send=ask means draft or propose, then ask before sending. "fast" with mandatory verification means reduce optional depth, not skip tests. "never ask" cannot override missing authority. "continuous learning" with memory off means no durable persistence. "independent reviewer + implementer" requires role separation for that artifact. "auto delegate" without route/permission means direct handling or blocked, not hidden delegation.

Run scripts/validate_plan.py against the private plan before presenting approval and again before applying. It validates the structured subset; the model must also check free text, installed runtime and actual access controls. Resolve semantic conflicts by asking one targeted question with tradeoffs, recording decision and incrementing revision. Do not silently erase preferences. Re-run impacted tests after any change. A plan digest is a change detector, not an authentication mechanism. No live profile changes are performed by the validator.

## Skip and change handling
A skipped optional axis can be recorded as {"status":"deferred","choice":null} and included in the approved plan. No custom rule, example or strategy is permitted on a deferred axis. Do not render a personalized rule for that axis; use ordinary neutral behavior within existing role obligations and permissions. Ask only when a real task makes the preference relevant; obtain consent before durable changes. Delegation and scenario overrides must be confirmed; required role tests, permissions, limits and safety boundaries are never deferred while the affected capability is enabled. For each axis keep one canonical value or explicit deferral; store exceptions separately. Delegation A/B/C maps to direct_first/balanced/active as documented in orchestration.md. A custom delegation choice must also name a canonical strategy. Do not ask the same strategy question twice. If the chosen strategy is unsupported, offer an explicit supervised alternative and revalidate; never silently rewrite it.

## Catalog and restriction migration
Plan schema and catalog revisions are independent. Follow the migration instructions in apply.md. Proposed defaults are not permissions. The canonical permissions map and action_constraints are the source of autonomy behavior. Free-text examples remain subject to semantic review; the validator does not understand arbitrary natural language.
