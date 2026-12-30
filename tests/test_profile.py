"""Offline synthetic tests for plan validation and installer."""
import importlib.util
import json
import tempfile
import unittest
from unittest.mock import Mock
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

v = load("validator", ROOT / "skills/hermes-profile/scripts/validate_plan.py")
installer = load("installer", ROOT / "install.py")
CAT = json.loads((ROOT / "skills/hermes-profile/templates/choice-catalog.json").read_text(encoding="utf-8"))

def sample():
    p = json.loads((ROOT / "skills/hermes-profile/templates/profile-plan.json").read_text(encoding="utf-8"))
    p.update(mode="create", owner_ref="synthetic-owner", target_slug="example", role="personal",
             mission="Draft and research", semantic_review="resolved")
    for d in p["domains"]:
        d.update(status="answered", decision="synthetic decision")
    for a in CAT["axes"]:
        p["preferences"][a["id"]] = {"choice":"B","status":"confirmed"}
    p["orchestration"].update(strategy="balanced", independent_review="consequential")
    p["native_capabilities"] = [{"id":"skills","status":"enabled","evidence":"synthetic discovery","test":"skill discovery fixture"}]
    return p

def active():
    p = sample()
    p["preferences"]["delegation"]["choice"] = "C"
    p["permissions"]["delegate"] = "allow"
    p["orchestration"].update(strategy="active", enabled_modes=["transient"],
                              verified_modes=["transient"], persistent_context_ref="verified-workspace/AGENTS.md")
    p["native_capabilities"].append({"id":"transient","status":"enabled","evidence":"synthetic discovery","test":"worker fixture"})
    return p

class PlanTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(v.validate(sample(), CAT), [])
    def test_blank(self):
        p = json.loads((ROOT / "skills/hermes-profile/templates/profile-plan.json").read_text(encoding="utf-8"))
        self.assertTrue(v.validate(p, CAT))
    def test_deferred_optional_preferences(self):
        p = sample()
        for axis in p["preferences"]:
            if axis != "delegation":
                p["preferences"][axis] = {"choice": None, "status": "deferred"}
        self.assertEqual(v.validate(p, CAT), [])
        p["approval"] = {"revision":p["revision"],"digest":v.digest(p),"scope":"synthetic limited profile","time":"2026-12-31T00:00:00Z","owner_evidence_ref":"synthetic"}
        self.assertEqual(v.validate(p, CAT, True), [])
        p["preferences"]["tone"] = {"choice":"A","status":"confirmed"}
        self.assertTrue(v.validate(p, CAT, True))
    def test_deferred_preference_conflicts(self):
        for entry in ({"choice":"A","status":"deferred"}, {"choice":None,"status":"deferred","rule":"hidden"}, {"status":"deferred"}):
            p = sample()
            p["preferences"]["tone"] = entry
            self.assertTrue(v.validate(p, CAT))
        p = sample()
        p["preferences"]["delegation"] = {"choice":None,"status":"deferred"}
        self.assertTrue(v.validate(p, CAT))
        p = sample()
        p["scenario_overrides"]["routine"] = {"tone":{"choice":None,"status":"deferred"}}
        self.assertTrue(v.validate(p, CAT))
    def test_invalid_verified_modes_and_delegation_type(self):
        for modes in (["transient","bogus"], ["transient","transient"]):
            p = active()
            p["orchestration"]["verified_modes"] = modes
            self.assertTrue(v.validate(p, CAT))
        p = sample()
        p["preferences"]["delegation"]["choice"] = []
        self.assertTrue(v.validate(p, CAT))
    def test_unknown_axis(self):
        p = sample()
        p["preferences"]["unknown"] = {"choice":"A","status":"confirmed"}
        self.assertTrue(v.validate(p, CAT))
    def test_custom(self):
        p = sample()
        p["preferences"]["tone"] = {"choice":"custom","status":"confirmed","rule":"Plain language","example":"Explain terms"}
        self.assertEqual(v.validate(p, CAT), [])
        del p["preferences"]["tone"]["example"]
        self.assertTrue(v.validate(p, CAT))
    def test_active(self):
        self.assertEqual(v.validate(active(), CAT), [])
    def test_active_permission(self):
        p = active()
        p["permissions"]["delegate"] = "deny"
        self.assertTrue(v.validate(p, CAT))
    def test_active_verified_mode(self):
        p = active()
        p["orchestration"]["verified_modes"] = []
        self.assertTrue(v.validate(p, CAT))
    def test_strategy_conflict(self):
        p = active()
        p["preferences"]["delegation"]["choice"] = "A"
        self.assertTrue(v.validate(p, CAT))
    def test_scenario_active_conflict(self):
        p = sample()
        p["scenario_overrides"]["professional"] = {"delegation":{"choice":"C","status":"confirmed"}}
        self.assertTrue(v.validate(p, CAT))
    def test_specialist_route(self):
        p = active()
        p["orchestration"].update(enabled_modes=["specialist"],verified_modes=["specialist"])
        self.assertTrue(v.validate(p, CAT))
    def test_learning_conflict(self):
        p = sample()
        p["capabilities"]["learning"] = "approved_low_risk"
        self.assertTrue(v.validate(p, CAT))
    def test_cross_owner(self):
        p = active()
        p["approved_routes"] = [{"caller":"example","target":"other","task_scope":"research",
          "data_scope":"shared","owner_authorization_ref":"synthetic","cross_owner":True,"isolation_verified":False}]
        self.assertTrue(v.validate(p, CAT))
    def test_review_independence(self):
        p = sample()
        m = {"level":"execute","scope":"example","deliverable":"report","acceptance_test":"fixture","tools":[]}
        p["professional_modules"] = {"review":dict(m),"development":dict(m)}
        self.assertTrue(v.validate(p, CAT))
        p["professional_modules"]["review"]["independence"] = "separate_artifacts_or_reassign"
        self.assertEqual(v.validate(p, CAT), [])
    def test_approval_digest(self):
        p = active()
        p["approval"] = {"revision":p["revision"],"digest":v.digest(p),"scope":"synthetic","time":"2026-12-31T00:00:00Z","owner_evidence_ref":"synthetic-confirmation"}
        self.assertEqual(v.validate(p, CAT, True), [])
        p["mission"] = "Changed"
        self.assertTrue(v.validate(p, CAT, True))

    def test_approval_blank(self):
        p = sample()
        p["approval"] = {"revision":p["revision"],"digest":v.digest(p),"scope":" ","time":" ","owner_evidence_ref":" "}
        self.assertTrue(v.validate(p, CAT, True))
    def test_blockers(self):
        p = sample()
        p["blockers"] = ["unresolved required scope"]
        self.assertTrue(v.validate(p, CAT))
    def test_preflight_evidence_bound(self):
        p = sample()
        original = v.digest(p)
        p["tests"].append({"status":"FAIL"})
        self.assertNotEqual(v.digest(p), original)
        original = v.digest(p)
        p["checkpoints"].append({"id":"changed"})
        self.assertNotEqual(v.digest(p), original)
    def test_execution_records_separate(self):
        p = sample()
        original = v.digest(p)
        p["execution_records"].append({"status":"PASS"})
        self.assertEqual(v.digest(p), original)
    def test_action_constraint(self):
        p = sample()
        p["permissions"]["spend"] = "allow"
        p["action_constraints"]["spend"] = "ask"
        self.assertTrue(v.validate(p, CAT))
    def test_mode(self):
        p = sample()
        p["mode"] = "unknown"
        self.assertTrue(v.validate(p, CAT))
    def test_draft(self):
        p = json.loads((ROOT / "skills/hermes-profile/templates/profile-plan.json").read_text(encoding="utf-8"))
        self.assertEqual(v.validate(p, CAT, draft=True), [])
        self.assertTrue(v.validate(p, CAT, require_approval=True, draft=True))
    def test_reviewer_write(self):
        p = sample()
        p["role"] = "reviewer"
        p["professional_modules"]["review"] = {"level":"execute","scope":"example","deliverable":"report","acceptance_test":"fixture","tools":[]}
        p["permissions"]["write"] = "allow"
        self.assertTrue(v.validate(p, CAT))
    def test_nonblocking_policy(self):
        p = sample()
        p["orchestration"]["audit_execution"] = "global_block"
        self.assertTrue(v.validate(p, CAT))
    def test_native_inventory_missing(self):
        p = active()
        p["native_capabilities"] = p["native_capabilities"][:1]
        self.assertTrue(any("transient" in e for e in v.validate(p, CAT)))
    def test_native_inventory_deferred_optional(self):
        p = sample()
        p["native_capabilities"].append({"id":"external","status":"deferred","evidence":"not requested"})
        self.assertEqual(v.validate(p, CAT), [])
    def test_catalog_mismatch(self):
        p = sample()
        p["catalog_version"] = "obsolete"
        self.assertTrue(v.validate(p, CAT))

class InstallTests(unittest.TestCase):
    def test_native_install(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / "config.yaml").write_text("{}")
            runner = Mock()
            installer.install(home, runner=runner, executable="hermes")
            cmds = [c.args[0] for c in runner.call_args_list]
            self.assertEqual(cmds[0], ["hermes","skills","inspect",installer.IDENTIFIER])
            self.assertEqual(cmds[1], ["hermes","skills","install",installer.IDENTIFIER])
            self.assertEqual(cmds[2], ["hermes","skills","list"])
            self.assertEqual(runner.call_args_list[0].kwargs["env"]["HERMES_HOME"], str(home.resolve()))
            self.assertFalse((home / "skills").exists())
    def test_invalid_home(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                installer.install(Path(d), runner=Mock(), executable="hermes")
    def test_native_upgrade(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / "config.yaml").write_text("{}")
            runner = Mock()
            runner.return_value.stdout = "--force"
            installer.install(home, True, runner=runner, executable="hermes")
            self.assertIn(["hermes","skills","install",installer.IDENTIFIER,"--force"], [c.args[0] for c in runner.call_args_list])
    def test_unsupported_upgrade(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / "config.yaml").write_text("{}")
            runner = Mock()
            runner.return_value.stdout = "no replacement option"
            with self.assertRaises(RuntimeError):
                installer.install(home, True, runner=runner, executable="hermes")

if __name__ == "__main__":
    unittest.main()
