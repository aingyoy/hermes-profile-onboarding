"""Offline synthetic tests for plan validation and installer."""
import importlib.util
import json
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
def load(name, path):
    spec = importlib.util.spec_from_file_location(name, path)
    mod = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(mod)
    return mod

v = load("validator", ROOT / "hermes-profile/scripts/validate_plan.py")
installer = load("installer", ROOT / "install.py")
CAT = json.loads((ROOT / "hermes-profile/templates/choice-catalog.json").read_text(encoding="utf-8"))

def sample():
    p = json.loads((ROOT / "hermes-profile/templates/profile-plan.json").read_text(encoding="utf-8"))
    p.update(owner_ref="synthetic-owner", target_slug="example", role="personal",
             mission="Draft and research", semantic_review="resolved")
    for d in p["domains"]:
        d.update(status="answered", decision="synthetic decision")
    for a in CAT["axes"]:
        p["preferences"][a["id"]] = {"choice":"B","status":"confirmed"}
    p["orchestration"].update(strategy="balanced", independent_review="consequential")
    return p

def active():
    p = sample()
    p["preferences"]["delegation"]["choice"] = "C"
    p["permissions"]["delegate"] = "allow"
    p["orchestration"].update(strategy="active", enabled_modes=["transient"],
                              verified_modes=["transient"], persistent_context_ref="verified-workspace/AGENTS.md")
    return p

class PlanTests(unittest.TestCase):
    def test_valid(self):
        self.assertEqual(v.validate(sample(), CAT), [])
    def test_blank(self):
        p = json.loads((ROOT / "hermes-profile/templates/profile-plan.json").read_text(encoding="utf-8"))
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
        p["approval"] = {"revision":p["revision"],"digest":v.digest(p),"scope":"synthetic","time":"synthetic"}
        self.assertEqual(v.validate(p, CAT, True), [])
        p["mission"] = "Changed"
        self.assertTrue(v.validate(p, CAT, True))

class InstallTests(unittest.TestCase):
    def test_install_and_upgrade(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / "config.yaml").write_text("{}")
            target, backup = installer.install(home)
            self.assertTrue((target / "SKILL.md").is_file())
            self.assertIsNone(backup)
            with self.assertRaises(FileExistsError):
                installer.install(home)
            target, backup = installer.install(home, True)
            self.assertTrue((backup / "SKILL.md").is_file())
            self.assertTrue((target / "SKILL.md").is_file())
    def test_invalid_home(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                installer.install(Path(d))
    def test_symlink_target(self):
        with tempfile.TemporaryDirectory() as d:
            home = Path(d)
            (home / "config.yaml").write_text("{}")
            (home / "skills").mkdir()
            (home / "skills/hermes-profile").symlink_to(home)
            with self.assertRaises(ValueError):
                installer.install(home, True)

if __name__ == "__main__":
    unittest.main()
