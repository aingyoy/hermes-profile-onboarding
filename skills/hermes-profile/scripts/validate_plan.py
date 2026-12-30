"""Validate the structured profile plan. Read-only; no Hermes changes."""
import argparse
import hashlib
import json
import re
from datetime import datetime
from pathlib import Path

CATALOG = Path(__file__).resolve().parents[1] / "templates" / "choice-catalog.json"

def digest(plan):
    data = {k: v for k, v in plan.items() if k not in ("approval", "execution_records")}
    return hashlib.sha256(json.dumps(data, ensure_ascii=False, sort_keys=True,
                                     separators=(",", ":")).encode()).hexdigest()

def validate(plan, catalog, require_approval=False, draft=False):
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
    def nonblank(value):
        return isinstance(value, str) and bool(value.strip())
    need(plan.get("schema_version") == 4, "schema version must be 4")
    need(plan.get("catalog_version") == catalog["catalog_version"], "catalog version mismatch")
    if draft:
        need(not require_approval, "draft cannot authorize application")
        need(plan.get("mode") in (None, "create", "audit", "repair", "extend", "collaboration"), "invalid draft mode")
        for key in ("preferences", "permissions", "capabilities", "scenario_overrides", "professional_modules", "limits", "orchestration", "action_constraints"):
            mapping(plan, key)
        for key in ("domains", "blockers", "approved_routes", "tests", "checkpoints", "execution_records", "native_capabilities"):
            need(isinstance(plan.get(key), list), key + ": expected list")
        return errors
    need(plan.get("mode") in ("create", "audit", "repair", "extend", "collaboration"), "invalid mode")
    blockers = plan.get("blockers")
    need(isinstance(blockers, list) and not blockers, "unresolved blockers: disable/defer affected scope or resolve before application")
    for key in ("tests", "checkpoints", "execution_records", "native_capabilities"):
        need(isinstance(plan.get(key), list), key + ": expected list")
    need(type(plan.get("revision")) is int and plan["revision"] > 0, "invalid revision")
    need(plan.get("role") in catalog["roles"], "invalid role")
    need(isinstance(plan.get("target_slug"), str) and re.fullmatch(r"[a-z0-9][a-z0-9-]*", plan["target_slug"]) is not None, "invalid target slug")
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
    if plan.get("role") in mandatory:
        need(mandatory[plan["role"]] in selections, "role-specific module missing")
    for mid, module in selections.items():
        if mid not in modules or not isinstance(module, dict):
            errors.append("unknown or invalid module " + mid)
            continue
        need(module.get("level") in modules[mid]["levels"], "invalid level " + mid)
        for key in ("scope", "deliverable", "acceptance_test"):
            need(isinstance(module.get(key), str) and bool(module[key].strip()), mid + ": missing " + key)
        need(isinstance(module.get("tools"), list) and all(isinstance(t, str) for t in module["tools"]), mid + ": tools must be a list")
    if "review" in selections and "development" in selections:
        review = selections["review"]
        if isinstance(review, dict):
            need(review.get("independence") == "separate_artifacts_or_reassign", "review and development require independent assignment")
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
            if isinstance(caller, str) and isinstance(target, str):
                need(caller != target, "self route prohibited")
                key = (caller, target, str(r.get("task_scope")))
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
    required = {"mission","type","identity","user_context","communication","decision_style","completion","autonomy","model","workspace","tools","accounts","memory","knowledge","skills","learning","collaboration","orchestration","proactivity","channels","operations","review"}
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
            need(d.get("status") in ("answered","verified default","not applicable","deferred"), "unresolved domain " + did)
            need(isinstance(d.get("decision"), str) and bool(d["decision"].strip()), "missing decision " + did)
        need(required <= seen, "missing required domains")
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
    if "specialist" in modes or "peer" in modes:
        need(isinstance(routes, list) and bool(routes), "profile or peer mode needs approved routes")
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
    for key in sorted(required_native):
        need(by_id.get(key, {}).get("status") == "enabled", "enabled scope lacks verified native capability inventory: " + key)
    if require_approval:
        need(plan.get("mode") != "audit", "read-only audit cannot authorize live mutation")
    if require_approval:
        approval = mapping(plan, "approval")
        need(approval.get("revision") == plan.get("revision"), "approval revision mismatch")
        need(approval.get("digest") == digest(plan), "approval digest mismatch")
        need(nonblank(approval.get("scope")) and nonblank(approval.get("owner_evidence_ref")), "approval evidence missing")
        timestamp = approval.get("time")
        try:
            when = datetime.fromisoformat(timestamp.replace("Z", "+00:00")) if nonblank(timestamp) else None
            need(when is not None and when.tzinfo is not None and when.utcoffset() is not None, "approval time must be timezone-aware ISO 8601")
        except (ValueError, TypeError, OverflowError):
            need(False, "invalid approval time")
    return errors

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("plan", type=Path)
    parser.add_argument("--require-approval", action="store_true")
    parser.add_argument("--draft", action="store_true", help="Shape-only check; never authorizes application")
    args = parser.parse_args()
    try:
        plan = json.loads(args.plan.read_text(encoding="utf-8"))
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        if not isinstance(plan, dict):
            raise ValueError("plan must be an object")
        errors = validate(plan, catalog, args.require_approval, args.draft)
        print(json.dumps({"valid": not errors, "stage": "draft" if args.draft else ("apply" if args.require_approval else "review"), "errors": errors, "digest": digest(plan)}, ensure_ascii=False))
        return 1 if errors else 0
    except (OSError, ValueError, TypeError, KeyError) as e:
        print(json.dumps({"valid": False, "errors": [str(e)]}, ensure_ascii=False))
        return 2

if __name__ == "__main__":
    raise SystemExit(main())
