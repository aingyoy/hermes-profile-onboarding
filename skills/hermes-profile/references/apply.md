# Apply and change management

## Discover
Through terminal, inspect Hermes version and help for the exact installed profile/create/setup commands. Determine the effective Hermes home and target home, active workspace, native memory/skill paths, model/tool config schema, available integrations and current profiles. Use official documentation matching the release. Do not read secrets or rely on prior screenshots. Validate a proposed slug (lowercase letters/digits/hyphens) and verify no collision. Use argument arrays or safe quoting; never interpolate arbitrary user input into shell commands.

## Plan and approval
List target, owner, before/after file paths, supported config keys, change purpose, required authorizations, cost/limits, sharing rules, tests, rollback and blockers. Record a revision and approval of that revision. A changed plan needs renewed approval for changed scope. No live mutation before approval. An audit is read-only unless the user requests and approves a repair.

## Apply checkpoints
1. Create a new profile via verified native commands. Where supported, use no-credential creation (for example, confirm whether --no-credentials is offered by the installed CLI). Do not clone private memory or auth. If safe independent creation is unavailable, stop and propose isolated runtime or another verified method.
2. Verify actual target home. Preserve unrelated existing content. Back up only affected files privately with restrictive permissions, redacted inventory and restore plan. Refuse unexpected symlinks or out-of-scope paths.
3. Merge concise identity, consented user preferences and verified facts into correct native destinations. Empty memory is valid for a new profile. Confirm AGENTS.md loading location in the actual workspace; do not assume an arbitrary global file is read.
4. Merge only supported configuration fields. Set model, fallback, toolsets, backend, workspace, approval policy, and verified integration options; use native secure interactive auth, not chat or Git. Never replace config wholesale from a template. Enforce private-data isolation through actual OS/sandbox/credential controls as needed.
5. Install only approved, trusted skills; inspect dependencies and code. Record sources/versions. Distribute common skill source to intended homes and test discovery in new sessions; do not assume live sync. Keep private knowledge scoped. Do not require a particular notes app or vector DB.
6. Register role descriptions and approved collaboration routes using verified native features. For optional plugins verify source, version, permissions and necessity. Keep channels, gateways, schedules and workers off until approved and tested. Avoid duplicate gateways and uncontrolled bot loops.
7. Run acceptance tests from verify.md. Record actual results and checkpoint IDs. If interrupted, resume from recorded state; first reconcile any uncertain side effects. Never recreate an already created profile or retry an ambiguous external action.

## Rollback
Disable newly enabled automation/routes first. Restore affected files from private backups only when safe and when no later unrelated edits would be overwritten. Preserve task records and audit evidence. Revoke newly created credentials using native controls when authorized. Never automatically delete a profile or personal data. Report residual changes and blockers.

## Handover
Provide invocation, active capabilities, limits, changed files, verified results, unverified features, backups and owner-approved update process. Separate recommendations, actual configuration and actual enforcement.

## v0.4 application contract
Use the official skill discovery/installation/management path in references/native-first.md. Profile creation flags vary: --no-credentials avoids copying credentials but may still read default-agent logins; --isolated-auth copies supported logins and can fall back for single-use OAuth. Neither is an OS isolation boundary. Verify with synthetic canaries and account identity checks; use separate OS/sandbox/credential boundaries if necessary.
Project context precedence in current docs is .hermes.md, AGENTS.md, CLAUDE.md, .cursorrules; AGENTS.md may be merged in git workspaces. Check which actually loads. Put concise standing policies in verified effective identity/context; keep detailed procedures on demand.
Use draft validation only for interview state; normal validation before approval and --require-approval before mutation. Record preflight tests/checkpoints in digest-bound plan. After approval append actual execution results to execution_records or a separate private log, never rewrite frozen tests/checkpoints. Approval owner_evidence_ref points to actual owner authorization; a hash is not authentication. Read-only audit mode cannot authorize changes. For optional blocked features remove/disable their proposed changes, record deferral and validate remaining scope; do not block unrelated work.

## v0.5 lifecycle and migration
No schema or catalog revision change is needed. Existing approved v0.4 plans remain valid if unchanged; applying newly deferred preferences or changed persistent behavior requires an updated plan/revision and approval of the changed scope. Review local modifications first. For existing profiles preserve useful memory, skills and role-specific behavior; never recreate a working profile merely to upgrade the onboarding skill. Install planned lifecycle rules in verified effective context and test representative normal tasks. Optional preference deferral is not permission to defer an enabled capability's safety controls.
