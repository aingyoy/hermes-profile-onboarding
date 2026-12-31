"""Validate the structured profile plan. Read-only; no Hermes changes."""
import argparse
import hashlib
import json
import re
from datetime import datetime, timezone
from pathlib import Path

TEMPLATES = Path(__file__).resolve().parents[1] / "templates"
CATALOG = TEMPLATES / "choice-catalog.json"
TEMPLATE = json.loads((TEMPLATES / "profile-plan.json").read_text(encoding="utf-8"))
DOMAINS = {d["id"] for d in TEMPLATE["domains"]}


def nonblank(value):
    return isinstance(value, str) and bool(value.strip())


def timestamp(value):
    if nonblank(value):
        try:
            when = datetime.fromisoformat(value[:-1] + "+00:00" if value.endswith("Z") else value)
            if when.tzinfo is not None and when <= datetime.now(timezone.utc):
                return when
        except (ValueError, TypeError, OverflowError):
            pass
    return None


def unique_object(pairs):
    obj = {}
    for key, value in pairs:
        if key in obj:
            raise ValueError("duplicate JSON key: " + key)
        obj[key] = value
    return obj


def invalid_number(_):
    raise ValueError("non-finite JSON number")



def digest(plan):
    data = {k: v for k, v in plan.items() if k not in ("approval", "execution_records")}
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                     allow_nan=False, separators=(",", ":")).encode()).hexdigest()

def check_changes(plan, need):
    """Freeze checks before approval. Observations belong to the separate result log."""
    if plan.get("mode") == "audit":
        need(plan.get("proposed_changes") == [], "audit is read-only, use a separate repair plan")
        return set()
    for key, fields in (("proposed_changes", ("target", "change")),
                        ("checkpoints", ("check", "evidence")),
                        ("tests", ("id", "check"))):
        rows = plan.get(key)
        need(isinstance(rows, list) and bool(rows), key + ": nonempty list required")
        for row in rows if isinstance(rows, list) else []:
            if not isinstance(row, dict):
                need(False, key + ": expected an object per entry")
                continue
            for field in fields:
                need(nonblank(row.get(field)), key + ": missing " + field)
            if key == "checkpoints":
                need(row.get("status") == "PASS", "unresolved preflight checkpoint")
            if key == "tests":
                need("status" not in row, "put preflight results in checkpoints and later observations in execution_records")
    rollback = plan.get("rollback")
    need(isinstance(rollback, list) and bool(rollback) and all(map(nonblank, rollback)),
         "rollback requires concrete recovery instructions")
    tests = plan.get("tests")
    ids = [t["id"] for t in tests if isinstance(t, dict) and nonblank(t.get("id"))] if isinstance(tests, list) else []
    need(len(ids) == len(set(ids)), "duplicate acceptance test id")
    return set(ids)


def check_results(plan, ids, approved_at, need):
    """Check recorded evidence only, without contacting agents or certifying their claims."""
    latest = {}
    records = plan.get("execution_records")
    expected = digest(plan)
    for record in records if isinstance(records, list) else []:
        if not isinstance(record, dict) or not nonblank(record.get("test_id")) or record["test_id"] not in ids:
            need(False, "unknown or missing execution test_id")
            continue
        key = record["test_id"]
        need(record.get("plan_digest") == expected, key + ": stale execution result")
        for field in ("observed", "evidence", "version"):
            need(nonblank(record.get(field)), key + ": missing " + field)
        status = record.get("status")
        need(status in ("PASS", "FAIL", "NOT TESTED", "N/A"), key + ": invalid status")
        when = timestamp(record.get("time"))
        previous = latest.get(key)
        need(when is not None and approved_at is not None and when >= approved_at
             and (not previous or previous[0] is None or when >= previous[0]), key + ": invalid or out-of-order result time")
        latest[key] = (when, status)
    for key in sorted(ids):
        need(latest.get(key, (None, None))[1] == "PASS", key + ": missing passing result")



def valid_interview_value(value, multi_select):
    if nonblank(value):
        return value.strip() != "건너뛰기" and len(value.strip()) <= 1000
    if not multi_select or not isinstance(value, list) or not 1 <= len(value) <= 16:
        return False
    if not all(nonblank(x) and x.strip() != "건너뛰기" for x in value):
        return False
    clean = [x.strip() for x in value]
    return len(set(clean)) == len(clean) and sum(map(len, clean)) <= 1000


def check_interview_catalog(catalog, need):
    spec = catalog.get("korean_interview")
    if not isinstance(spec, dict):
        need(False, "missing Korean interview metadata")
        return {}
    axes = catalog.get("axes", [])
    topics = spec.get("topics")
    if not isinstance(topics, list):
        need(False, "interview topics must be a list")
        return {}
    axis_ids = [a.get("id") for a in axes if isinstance(a, dict)]
    by_id = {}
    for row in topics:
        if not isinstance(row, dict) or not nonblank(row.get("id")):
            need(False, "invalid interview topic")
            continue
        key = row["id"]
        need(key.startswith("topic.") and key not in by_id and key not in axis_ids, "duplicate or invalid topic ID: " + key)
        by_id[key] = row
        need(row.get("domain") in DOMAINS and row.get("optional") is True, "invalid topic domain/disposition: " + key)
        need(nonblank(row.get("question_ko")) and nonblank(row.get("label")), "missing topic text: " + key)
        choices = row.get("choices_ko")
        need(isinstance(choices, list) and 2 <= len(choices) <= 4 and all(map(nonblank, choices))
             and len(set(x.strip() for x in choices)) == len(choices) and all(x.strip() != "건너뛰기" for x in choices),
             "invalid topic choices: " + key)
        need(type(row.get("multi_select")) is bool, "missing selection mode: " + key)
        if "detail_required_ko" in row:
            labels = row["detail_required_ko"]
            need(isinstance(labels, list) and bool(labels) and all(map(nonblank, labels))
                 and isinstance(choices, list) and all(map(nonblank, choices))
                 and set(labels) < set(choices) and row.get("multi_select") is False
                 and nonblank(row.get("detail_question_ko")), "invalid detail choices: " + key)
        if "scenario" in row:
            need(row["scenario"] in catalog["scenarios"], "invalid topic scenario: " + key)
    known = set(axis_ids) | set(by_id)
    for key, row in by_id.items():
        for field in ("related_axes", "reuse_if_covered_by"):
            refs = row.get(field, [])
            need(isinstance(refs, list) and all(isinstance(r, str) and r in known and r != key for r in refs),
                 "invalid topic reference: " + key)
    core, full = spec.get("core_order"), spec.get("personal_order")
    need(isinstance(core, list) and isinstance(full, list) and all(isinstance(x, str) for x in core + full)
         and bool(core) and len(full) == len(known) and set(full) == known
         and len(core) == len(set(core)) and full[:len(core)] == core,
         "invalid interview order")
    policy = spec.get("card_policy")
    need(isinstance(policy, dict) and policy.get("transport") == "native_card_only"
         and policy.get("selection") == "per_topic" and policy.get("max_choices") == 4
         and policy.get("skip_reserved") is True and policy.get("preferred_timeout_seconds") == 0,
         "invalid interview card policy")
    return by_id


def check_interview_items(plan, topics, test_ids, need, draft=False):
    items = plan.get("interview_items", {})
    if not isinstance(items, dict):
        need(False, "interview_items must be an object")
        return
    changes = plan.get("proposed_changes", [])
    targets = {r["target"] for r in changes if isinstance(r, dict) and nonblank(r.get("target"))} if isinstance(changes, list) else set()
    memory = plan.get("capabilities", {})
    for key, item in items.items():
        if key not in topics or not isinstance(item, dict):
            need(False, "unknown/invalid interview item: " + str(key))
            continue
        status = item.get("status")
        if status == "skipped":
            need(set(item) == {"status", "value"} and item.get("value") is None, "skipped item must have null value: " + key)
            continue
        need(status == "confirmed", "invalid interview item status: " + key)
        need(valid_interview_value(item.get("value"), topics[key].get("multi_select") is True) and nonblank(item.get("source_ref")),
             "missing normalized value/evidence: " + key)
        disp = item.get("disposition")
        need(disp in ("retain_only", "apply"), "invalid topic disposition: " + key)
        base = {"status", "value", "source_ref", "disposition"}
        if disp == "apply":
            value = item.get("value")
            labels = topics[key].get("detail_required_ko", [])
            if isinstance(value, str) and isinstance(labels, list):
                need(value.strip() not in labels,
                     "specific value required before application: " + key)
            need(set(item) == base | {"target", "rule", "test_id"}, "invalid applied topic fields: " + key)
            target, rule, test = item.get("target"), item.get("rule"), item.get("test_id")
            need(nonblank(target) and nonblank(rule) and nonblank(test), "missing topic application mapping: " + key)
            if not draft:
                need(plan.get("mode") != "audit", "audit cannot apply interview items")
                need(nonblank(target) and target in targets and nonblank(test) and test in test_ids,
                     "applied topic needs approved change and acceptance test: " + key)
                if nonblank(target):
                    allowed = {"USER.md", ".hermes.md", "HERMES.md", "AGENTS.md", "AGENTS.override.md", "CLAUDE.md", ".cursorrules"}
                    need(Path(target).name in allowed, "topic target must be a verified owner-private preference/context file: " + key)
                if nonblank(target) and nonblank(rule):
                    need(any(isinstance(row, dict) and row.get("target") == target and row.get("change") == rule
                             for row in changes) if isinstance(changes, list) else False,
                         "exact topic rule must appear in proposed change: " + key)
                if nonblank(target) and Path(target).name == "USER.md":
                    need(isinstance(memory, dict) and memory.get("memory") == "consented",
                         "USER.md topic requires consented memory: " + key)
        else:
            need(set(item) == base, "retained item cannot have application fields: " + key)


def validate(plan, catalog, require_approval=False, draft=False, verify_results=False):
    errors = []
    def need(ok, message):
        if not ok:
            errors.append(message)
    def mapping(obj, key):
        val = obj.get(key)
        if not isinstance(val, dict):
            errors.append(key + ": expected object")
            return {}
        return val
    require_approval = require_approval or verify_results
    need(plan.get("schema_version") == TEMPLATE["schema_version"], "plan schema mismatch, see migration policy")
    need(plan.get("catalog_version") == catalog["catalog_version"], "catalog version mismatch")
    topics = check_interview_catalog(catalog, need)
    if draft:
        check_interview_items(plan, topics, set(), need, draft=True)
        need(not require_approval, "draft cannot authorize application")
        need(plan.get("mode") in (None, "create", "audit", "repair", "extend", "collaboration"), "invalid draft mode")
        for key in ("preferences", "permissions", "capabilities", "scenario_overrides", "professional_modules", "limits", "orchestration", "action_constraints"):
            mapping(plan, key)
        for key in ("domains", "blockers", "approved_routes", "tests", "checkpoints", "execution_records", "native_capabilities", "proposed_changes", "rollback", "role_questions"):
            need(isinstance(plan.get(key), list), key + ": expected list")
        return errors
    need(plan.get("mode") in ("create", "audit", "repair", "extend", "collaboration"), "invalid mode")
    blockers = plan.get("blockers")
    need(isinstance(blockers, list) and not blockers, "unresolved blockers: disable/defer affected scope or resolve before application")
    test_ids = check_changes(plan, need)
    check_interview_items(plan, topics, test_ids, need)
    for key in ("tests", "checkpoints", "execution_records", "native_capabilities", "role_questions", "rollback"):
        need(isinstance(plan.get(key), list), key + ": expected list")
    need(type(plan.get("revision")) is int and plan["revision"] > 0, "invalid revision")
    need(plan.get("role") in catalog["roles"], "invalid role")
    names = catalog["profile_ids"]
    def valid_profile(name):
        if not isinstance(name, str) or not re.fullmatch(names["pattern"], name) or name in names["reserved"]:
            return False
        # The standalone check is a portable subset. The installed runtime owns
        # additional reserved system names. Always check the live target before applying.
        try:
            from hermes_cli.profiles import validate_profile_name
        except ImportError:
            return True
        try:
            validate_profile_name(name)
        except ValueError:
            return False
        return True

    target_slug = plan.get("target_slug")
    need(valid_profile(target_slug), "invalid or reserved target slug")
    if plan.get("mode") == "create":
        need(target_slug not in names["existing_only"], "built-in profile already exists")
    for key in ("owner_ref", "mission"):
        need(isinstance(plan.get(key), str) and bool(plan[key].strip()), "missing " + key)
    axes = {a["id"]: a for a in catalog["axes"]}
    prefs = mapping(plan, "preferences")
    def choice(axis, val, where, allow_deferred=False):
        if axis not in axes:
            errors.append(where + ": unknown axis " + str(axis))
            return
        if not isinstance(val, dict):
            errors.append(where + ": expected choice object")
            return
        if val.get("status") == "deferred":
            need(allow_deferred and axis != "delegation", where + ": this preference cannot be deferred")
            need("choice" in val and val["choice"] is None and not any(k in val for k in ("rule", "example", "strategy")), where + ": deferred preference must have null choice and no rule")
            return
        need(val.get("status") == "confirmed", where + ": preference not confirmed")
        option = val.get("choice")
        valid = [o["id"] for o in axes[axis]["options"]]
        if option == "custom":
            for key in ("rule", "example"):
                need(isinstance(val.get(key), str) and bool(val[key].strip()), where + ": custom needs " + key)
        else:
            need(option in valid, where + ": invalid choice")
    for axis in axes:
        if axis not in prefs:
            errors.append("missing preference " + axis)
    for axis, val in prefs.items():
        choice(axis, val, "base." + axis, allow_deferred=True)
    for scenario, overrides in mapping(plan, "scenario_overrides").items():
        need(scenario in catalog["scenarios"], "unknown scenario " + scenario)
        if not isinstance(overrides, dict):
            errors.append("scenario override must be object")
            continue
        for axis, val in overrides.items():
            choice(axis, val, scenario + "." + axis)
    perms = mapping(plan, "permissions")
    need(set(perms) == set(catalog["actions"]), "permissions must cover exactly catalog actions")
    for action, value in perms.items():
        need(value in catalog["permission_values"], "invalid permission " + action)
    constraints = mapping(plan, "action_constraints")
    for action, constraint in constraints.items():
        need(action in catalog["actions"], "unknown constrained action " + action)
        need(constraint in ("deny", "ask"), "constraint must be deny or ask: " + action)
        if constraint == "deny":
            need(perms.get(action) == "deny", "explicit deny conflicts with permission: " + action)
        elif constraint == "ask":
            need(perms.get(action) in ("deny", "ask"), "explicit approval conflicts with permission: " + action)
    capabilities = mapping(plan, "capabilities")
    for key in ("memory", "learning", "sharing"):
        need(capabilities.get(key) in catalog[key + "_modes"], "invalid " + key + " mode")
    if capabilities.get("learning") == "approved_low_risk":
        need(perms.get("learning_write") == "allow", "automatic learning needs learning_write allow")
        need(capabilities.get("memory") == "consented", "automatic durable learning needs consented memory")
    if capabilities.get("sharing") == "none":
        need(perms.get("share") == "deny", "sharing none requires share deny")
    elif capabilities.get("sharing") == "approved":
        need(perms.get("share") in ("ask", "allow"), "approved sharing requires an authorized share action")
    modules = {m["id"]: m for m in catalog["modules"]}
    selections = mapping(plan, "professional_modules")
    if plan.get("role") in ("specialist", "reviewer", "operator", "orchestrator"):
        need(bool(selections), "professional role requires a module")
    if plan.get("role") == "reviewer":
        need(perms.get("write") in ("deny", "ask"), "reviewer cannot have unconditional write authority")
    mandatory = {"reviewer":"review", "operator":"operations", "orchestrator":"coordination"}
    if isinstance(plan.get("role"), str) and plan["role"] in mandatory:
        need(mandatory[plan["role"]] in selections, "role-specific module missing")
    for mid, module in selections.items():
        if mid not in modules or not isinstance(module, dict):
            errors.append("unknown or invalid module " + mid)
            continue
        need(module.get("level") in modules[mid]["levels"], "invalid level " + mid)
        for key in ("scope", "deliverable", "acceptance_test"):
            need(isinstance(module.get(key), str) and bool(module[key].strip()), mid + ": missing " + key)
        need(isinstance(module.get("tools"), list) and all(map(nonblank, module["tools"])), mid + ": tools must be a list")
    if "review" in selections and "development" in selections:
        review = selections["review"]
        if isinstance(review, dict):
            need(review.get("independence") == "separate_artifacts_or_reassign", "review and development require independent assignment")
    routed_modes = set()
    routes = plan.get("approved_routes")
    need(isinstance(routes, list), "approved_routes must be list")
    if isinstance(routes, list):
        if routes:
            need(perms.get("delegate") in ("ask", "allow"), "routes require delegate permission")
        seen = set()
        for r in routes:
            if not isinstance(r, dict):
                errors.append("invalid route")
                continue
            for key in ("caller", "target", "task_scope", "data_scope", "owner_authorization_ref"):
                need(isinstance(r.get(key), str) and bool(r[key].strip()), "route missing " + key)
            caller, target = r.get("caller"), r.get("target")
            need(caller == target_slug, "route must belong to the planned caller")
            mode = r.get("mode")
            if mode in ("specialist", "peer", "external"):
                routed_modes.add(mode)
                if mode == "specialist":
                    need(valid_profile(target), "invalid specialist profile")
            else:
                need(False, "route needs a specialist, peer or external mode")
            if isinstance(caller, str) and isinstance(target, str):
                need(caller != target, "self route prohibited")
                key = (caller, target, str(mode), str(r.get("task_scope")), str(r.get("data_scope")))
                need(key not in seen, "duplicate route")
                seen.add(key)
            if r.get("cross_owner") is True:
                need(capabilities.get("sharing") == "approved", "cross-owner route needs approved sharing")
                need(r.get("isolation_verified") is True, "cross-owner route needs verified isolation")
            need(type(r.get("cross_owner")) is bool, "route must declare cross_owner")
    limits = mapping(plan, "limits")
    for key, min_value in (("max_depth", 0), ("max_concurrency", 1), ("max_retries", 0)):
        need(type(limits.get(key)) is int and limits[key] >= min_value, "invalid " + key)
    if isinstance(routes, list) and routes:
        need(type(limits.get("max_depth")) is int and limits["max_depth"] > 0, "routes require positive depth")
    for key in ("deadline_seconds", "max_model_calls"):
        need(type(limits.get(key)) is int and limits[key] > 0, "invalid " + key)
    domains = plan.get("domains")
    required = {"mission", "type", "identity", "completion", "autonomy", "model", "workspace", "tools", "review"}
    if capabilities.get("memory") == "consented":
        required.add("memory")
    if capabilities.get("learning") != "off":
        required.add("learning")
    if capabilities.get("sharing") == "approved" or routed_modes:
        required.add("collaboration")
    if perms.get("external_send") == "allow":
        required.update(("channels", "accounts"))
    if perms.get("schedule") == "allow":
        required.add("proactivity")
    seen = set()
    if not isinstance(domains, list):
        errors.append("domains must be a list")
    else:
        for d in domains:
            if not isinstance(d, dict) or not isinstance(d.get("id"), str):
                errors.append("invalid domain")
                continue
            did = d["id"]
            need(did not in seen, "duplicate domain " + did)
            seen.add(did)
            need(did in DOMAINS, "unknown domain " + did)
            if d.get("status") == "verified default":
                need(nonblank(d.get("evidence")), "missing default evidence " + did)
            need(d.get("status") in ("answered","verified default","not applicable","deferred"), "unresolved domain " + did)
            need(isinstance(d.get("decision"), str) and bool(d["decision"].strip()), "missing decision " + did)
        need(DOMAINS <= seen, "missing required domains")
    need(plan.get("semantic_review") == "resolved", "free-text conflict review not resolved")
    orch = mapping(plan, "orchestration")
    strategy = orch.get("strategy")
    need(strategy in ("direct_first", "balanced", "active"), "choose orchestration strategy")
    modes = orch.get("enabled_modes")
    verified = orch.get("verified_modes")
    allowed_modes = {"transient", "specialist", "durable_queue", "peer", "external"}
    if not isinstance(modes, list) or not all(isinstance(m, str) for m in modes):
        errors.append("invalid enabled worker modes")
        modes = []
    if not isinstance(verified, list) or not all(isinstance(m, str) for m in verified):
        errors.append("invalid verified worker modes")
        verified = []
    need(set(modes) <= allowed_modes, "unknown worker mode")
    need(set(verified) <= allowed_modes, "unknown verified worker mode")
    need(len(verified) == len(set(verified)), "duplicate verified worker mode")
    need(set(modes) <= set(verified), "enabled worker mode is not verified")
    need(len(modes) == len(set(modes)), "duplicate worker mode")
    if modes:
        need(perms.get("delegate") in ("ask", "allow"), "worker modes need delegation permission")
        need(type(limits.get("max_depth")) is int and limits["max_depth"] > 0, "workers require positive depth")
        need(isinstance(orch.get("persistent_context_ref"), str) and bool(orch["persistent_context_ref"].strip()), "worker mode needs planned loaded routing context")
    strategy_map = {"A": "direct_first", "B": "balanced", "C": "active"}
    def strategy_for(pref):
        if not isinstance(pref, dict):
            return None
        if pref.get("choice") == "custom":
            return pref.get("strategy")
        option = pref.get("choice")
        return strategy_map.get(option) if isinstance(option, str) else None
    base_strategy = strategy_for(prefs.get("delegation"))
    need(base_strategy == strategy, "delegation preference and orchestration strategy disagree")
    effective_strategies = [strategy]
    for scenario, overrides in mapping(plan, "scenario_overrides").items():
        if isinstance(overrides, dict) and "delegation" in overrides:
            selected = strategy_for(overrides["delegation"])
            need(selected in strategy_map.values(), scenario + ": custom delegation needs canonical strategy")
            effective_strategies.append(selected)
    if "active" in effective_strategies:
        need(bool(modes), "active orchestration needs a verified worker mode")
        need(perms.get("delegate") == "allow", "automatic active delegation needs explicit delegate allow")
    need(routed_modes == set(modes) & {"specialist", "peer", "external"},
         "each routed mode needs its own approved route, disabled modes cannot have routes")
    if modes:
        required.update(("collaboration", "orchestration"))
    if plan.get("mode") != "audit":
        required.update(("skills", "operations"))
        if isinstance(domains, list):
            for d in domains:
                if isinstance(d, dict) and isinstance(d.get("id"), str) and d["id"] in required:
                    need(d.get("status") in ("answered", "verified default"), "required domain cannot be deferred: " + d["id"])
    need(orch.get("independent_review") in ("consequential", "required", "self_check"), "choose review policy")
    need(orch.get("audit_execution") == "nonblocking_scoped", "audit must be scoped and nonblocking")
    need(orch.get("audit_fallback") in ("defer_optional", "qualified_alternative"), "choose audit fallback")
    if orch.get("independent_review") == "required":
        need(bool(modes), "required independent review needs a worker mode")
        need(perms.get("delegate") in ("ask", "allow"), "required independent review needs delegation authority")
    inventory = plan.get("native_capabilities")
    by_id = {}
    if isinstance(inventory, list):
        for item in inventory:
            if not isinstance(item, dict) or not nonblank(item.get("id")):
                errors.append("invalid native capability record")
                continue
            key = item["id"]
            need(key not in by_id, "duplicate native capability: " + key)
            by_id[key] = item
            need(item.get("status") in ("enabled", "deferred", "unavailable", "not applicable"), "invalid native disposition: " + key)
            need(nonblank(item.get("evidence")), "missing capability evidence: " + key)
            if item.get("status") == "enabled":
                need(nonblank(item.get("test")), "missing capability test: " + key)
    required_native = {"skills"} | set(modes)
    if capabilities.get("memory") == "consented":
        required_native.add("memory")
    if capabilities.get("learning") in ("propose", "approved_low_risk"):
        required_native.add("learning")
    if plan.get("mode") != "audit":
        for key, row in by_id.items():
            if row.get("status") != "enabled":
                continue
            if key in allowed_modes or key in ("memory", "learning"):
                need(key in required_native, "enabled capability conflicts with scope: " + key)
            test = row.get("test")
            need(nonblank(test) and test in test_ids, "missing acceptance test for capability: " + key)
    for key in sorted(required_native):
        need(by_id.get(key, {}).get("status") == "enabled", "enabled scope lacks verified native capability inventory: " + key)
    if require_approval:
        need(plan.get("mode") != "audit", "read-only audit cannot authorize live mutation")
        approval = mapping(plan, "approval")
        need(type(approval.get("revision")) is int and approval["revision"] == plan.get("revision"), "approval revision mismatch")
        need(approval.get("digest") == digest(plan), "approval digest mismatch")
        need(nonblank(approval.get("scope")) and nonblank(approval.get("owner_evidence_ref")), "approval evidence missing")
        when = timestamp(approval.get("time"))
        need(when is not None, "approval time must be timezone-aware ISO 8601 and not in the future")
        if verify_results:
            check_results(plan, test_ids, when, need)
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    stage = parser.add_mutually_exclusive_group()
    stage.add_argument("--require-approval", action="store_true")
    stage.add_argument("--verify-results", action="store_true", help="Check evidence for the approved plan after application")
    stage.add_argument("--draft", action="store_true", help="Shape-only check, never authorizes application")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"), object_pairs_hook=unique_object, parse_constant=invalid_number)
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        if not isinstance(plan, dict):
            raise ValueError("plan must be an object")
        errors = validate(plan, catalog, args.require_approval, args.draft, args.verify_results)
        label = "draft" if args.draft else "review"
        if args.require_approval or args.verify_results:
            label = "results" if args.verify_results else "apply"
        print(json.dumps({"valid": not errors, "stage": label, "errors": errors, "digest": digest(plan)}, ensure_ascii=False))
        return 1 if errors else 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(json.dumps({"valid": False, "errors": [str(e)]}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
