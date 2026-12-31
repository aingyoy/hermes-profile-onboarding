# Apply and change management

## Discover
Through terminal, inspect Hermes version and help for the exact installed profile/create/setup commands. Determine the effective Hermes home and target home, active workspace, native memory/skill paths, model/tool config schema, available integrations and current profiles. Use official documentation matching the release. Do not read secrets or rely on prior screenshots. Check the profile ID with the installed CLI and look for existing homes, aliases and command collisions. In Hermes 1.1.2 it starts with a lowercase letter or digit, accepts lowercase letters, digits, hyphens and underscores, and is at most 64 characters. The built-in default is an existing target only. Standalone Python checks a portable subset of reserved names. When the Hermes Python package is available the validator also calls its name check. Confirm the live name and collisions during preflight in both cases. Use the native display name for localized names. Use argument arrays or safe quoting; never interpolate arbitrary user input into shell commands.

## Plan and approval
List target, owner, before/after file paths, supported config keys, change purpose, required authorizations, cost/limits, sharing rules, tests, rollback and blockers. Record a revision and approval of that revision. A changed plan needs renewed approval for changed scope. No live mutation before approval. An audit is read-only unless the user requests and approves a repair.

## Apply checkpoints
1. Only for creation, check which machine and gateway will receive the request, especially with HERMES_TUI_GATEWAY_URL. Verify local help. For a clean setup prefer --no-credentials and --no-alias if available. Default creation can copy keys and the model, and share logins. Even --no-credentials can read default logins. --isolated-auth can copy supported logins and fall back for single-use OAuth. Neither enforces account isolation. Do not clone private memory, credentials or channels. Verify account identity and synthetic access boundaries before enabling work. Where isolation is required but missing, keep the affected route disabled.
2. Use explicit -p on profile-scoped commands, even for default. A root HERMES_HOME alone can follow the saved active profile. Verify actual target home. Preserve unrelated existing content. Back up only affected files privately with restrictive permissions, redacted inventory and restore plan. Refuse unexpected symlinks or out-of-scope paths.
3. Merge concise identity, consented user preferences and verified facts into correct native destinations. Empty memory is valid for a new profile. Check the effective project context at the actual working directory. A Hermes project file (.hermes.md or HERMES.md) can take precedence over the AGENTS chain, then CLAUDE.md and .cursorrules. In each directory of the Git chain AGENTS.override.md can replace AGENTS.md. Check root-to-leaf contributions, truncation and blocked files with a harmless observable behavior in a new session. SOUL.md is a separate identity input.
4. Merge only supported configuration fields. Set model, fallback, toolsets, backend, workspace, approval policy, and verified integration options; use native secure interactive auth, not chat or Git. Never replace config wholesale from a template. Enforce private-data isolation through actual OS/sandbox/credential controls as needed.
5. Install only approved, trusted skills; inspect dependencies and code. Record sources/versions. Distribute common skill source to intended homes and test discovery in new sessions; do not assume live sync. Keep private knowledge scoped. Do not require a particular notes app or vector DB.
6. Register role descriptions and approved collaboration routes using verified native features. For optional plugins verify source, version, permissions and necessity. Keep channels, gateways, schedules and workers off until approved and tested. Avoid duplicate gateways and uncontrolled bot loops.
7. Run acceptance tests from verify.md. Record actual results and checkpoint IDs. If interrupted, resume from recorded state; first reconcile any uncertain side effects. Never recreate an already created profile or retry an ambiguous external action.

## Rollback
Disable newly enabled automation/routes first. Restore affected files from private backups only when safe and when no later unrelated edits would be overwritten. Preserve task records and audit evidence. Revoke newly created credentials using native controls when authorized. Never automatically delete a profile or personal data. Report residual changes and blockers.

## Handover
Provide invocation, active capabilities, limits, changed files, verified results, unverified features, backups and owner-approved update process. Separate recommendations, actual configuration and actual enforcement.

## Private plan contract

Use the template's schema and catalog revision. Do not paste these plan keys into config.yaml. Run the validator from the installed skill directory with Python 3.9 or later. Keep the target machine, profile, before/after state and account scope explicit inside the approved change descriptions. Use opaque evidence references rather than storing raw account data.

For every mutation include these nonempty arrays. This fragment illustrates structure only. Replace each example with actual observations and proposed actions.

```json
{
  "proposed_changes": [{"target":"example/SOUL.md", "change":"Add the agreed research brief to the existing role section"}],
  "checkpoints": [{"check":"Target and backup destination confirmed", "status":"PASS", "evidence":"preflight-01"}],
  "rollback": ["Restore just the changed role section from the reviewed backup after checking for later edits"],
  "tests": [{"id":"discover", "check":"In a fresh session use the skill and confirm the agreed brief on a synthetic task"}],
  "native_capabilities": [{"id":"skills", "status":"enabled", "evidence":"discovery-01", "test":"discover"}]
}
```

- Preflight checkpoints record completed checks. Each must pass before mutation. For an optional blocked feature, remove its changes and dependent routes, mark it deferred, retain the reason in its domain and review the reduced scope. Keep any remaining blocking issues in blockers.
- Each enabled native capability points to a planned test ID. Define all required acceptance cases in tests, with unique IDs and no status. Reserve execution_records for the observed results described in verify.md. Keep unrelated optional observations in a separate private log.
- Every template domain needs a disposition and decision. Verified defaults need evidence. Resolve the mission, type, identity, completion, autonomy, model, workspace, tools, skills, operations, review and all domains needed by enabled features. Use confirmed delegation even for direct work. In audit mode keep proposed_changes empty and report possible fixes separately.
- Validate the proposed plan. Record its revision, digest, authorized scope, timezone-aware approval time and owner_evidence_ref under approval. Verify actual owner evidence independently. The digest freezes all fields except approval and execution_records. It detects changes and does not authenticate the owner. Stop if the target or underlying state changed. Reconcile the diff before seeking approval of a changed scope.

## Migration

For an older schema or catalog use the migration policy in templates/choice-catalog.json. Work on a new private copy and keep the old plan and evidence intact. Recheck enabled dependencies and routes, turn preflight observations into checkpoints and give acceptance tests stable IDs. Do not carry forward old approval or claim old results against a new digest. Preserve existing profiles, user edits and working integrations. Only changed behavior needs to be applied.

## Personalization-only plan items (v0.9)

Keep the 12 axes in `preferences` and the 25 topics in `interview_items`. For a confirmed axis, transfer only its status and verified choice ID (A/B/C as defined for that axis). Compare the presented label, ID and current catalog before transfer. If the mapping changed or a legacy choice lacks an ID, resolve from exact verified evidence only. Free text needs an owner-confirmed custom rule and example. Never substitute a default or interpret a typed letter as consent. Use retain_only for confirmed topic drafts unless a rule is separately approved for application. A skipped axis follows the existing deferral rules. Do not apply withdrawn values.

Use optional interview_items for topic dispositions and exact proposed rules. Existing schema-5 plans without that field stay valid and their digest is unchanged. Adding or changing the field changes the digest; use a revised copy and new approval. Do not alter an approved plan to append interview results. Example: {"topic.speech_register":{"status":"confirmed","value":"존댓말","source_ref":"private-confirmation-01","disposition":"apply","target":"memories/USER.md","rule":"Use respectful Korean honorifics unless the owner requests otherwise.","test_id":"personal-tone"}}. A retained item uses disposition retain_only and no target/rule/test; skipped is {"status":"skipped","value":null}. The target must be USER.md or an actually loaded owner-private context file, match a proposed_changes target, use the exact rule as the entire change string in its own proposed_changes entry, and bind a planned test. USER.md requires consented memory and verified native write policy. Never put personal topic answers in a shared workspace or use them to change SOUL identity implicitly. For applied items verify exact rule placement in the approved effective file and fresh-session behavior, then record the test under execution_records. Do not use the draft store as a profile writer or bypass the native approval gate.

For multi-select topics interview_items.value can also be a bounded array of distinct nonblank strings. Preserve all values in the approval digest. For explicitly requested unlimited clarify waiting, inspect the installed resolve_clarify_timeout and effective profile config; set the winning supported key to 0 in an approved minimal config change. Legacy clarify.timeout overrides agent.clarify_timeout. Verify new cards have no deadline and preserve cancellation. Do not alter other timeouts.
