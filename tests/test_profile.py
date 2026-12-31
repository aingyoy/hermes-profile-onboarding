"""Offline synthetic tests for plan validation and installer."""
import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from unittest.mock import Mock, patch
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
    p["proposed_changes"] = [{"target":"SOUL.md", "change":"Set research mission"}]
    p["rollback"] = ["Restore previous SOUL.md from the private backup"]
    p["checkpoints"] = [{"check":"Check target and backup path", "status":"PASS", "evidence":"fixture-1"}]
    p["tests"] = [{"id":"discovery", "check":"Open the skill in the intended home"}]
    p["native_capabilities"] = [{"id":"skills","status":"enabled","evidence":"synthetic discovery","test":"discovery"}]
    return p

def active():
    p = sample()
    p["preferences"]["delegation"]["choice"] = "C"
    p["permissions"]["delegate"] = "allow"
    p["orchestration"].update(strategy="active", enabled_modes=["transient"],
                              verified_modes=["transient"], persistent_context_ref="verified-workspace/AGENTS.md")
    p["tests"].append({"id":"worker", "check":"Confirm bounded child delivery"})
    p["native_capabilities"].append({"id":"transient","status":"enabled","evidence":"synthetic discovery","test":"worker"})
    return p

def routed():
    p = active()
    p["orchestration"].update(enabled_modes=["specialist"], verified_modes=["specialist"])
    p["native_capabilities"][1]["id"] = "specialist"
    p["approved_routes"] = [{"caller":"example", "mode":"specialist", "target":"other",
        "task_scope":"research", "data_scope":"shared", "owner_authorization_ref":"synthetic",
        "cross_owner":False}]
    return p


def approve(p):
    p["approval"] = {"revision":p["revision"], "digest":v.digest(p), "scope":"synthetic limited profile",
                     "time":"2026-01-01T00:00:00Z", "owner_evidence_ref":"synthetic-confirmation"}
    return p


def observation(p, test_id="discovery"):
    return {"test_id":test_id, "plan_digest":v.digest(p), "status":"PASS", "observed":"fixture loaded",
            "evidence":"synthetic-log", "version":"fixture-build", "time":"2026-01-02T01:00:00+01:00"}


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
        approve(p)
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
        p = routed()
        route = p["approved_routes"][0]
        route.update(cross_owner=True, isolation_verified=False)
        self.assertTrue(v.validate(p, CAT))
        p["capabilities"]["sharing"] = "approved"
        p["permissions"]["share"] = "ask"
        self.assertTrue(v.validate(p, CAT))
        route["isolation_verified"] = True
        self.assertEqual(v.validate(p, CAT), [])
    def test_review_independence(self):
        p = sample()
        m = {"level":"execute","scope":"example","deliverable":"report","acceptance_test":"fixture","tools":[]}
        p["professional_modules"] = {"review":dict(m),"development":dict(m)}
        self.assertTrue(v.validate(p, CAT))
        p["professional_modules"]["review"]["independence"] = "separate_artifacts_or_reassign"
        self.assertEqual(v.validate(p, CAT), [])
    def test_approval_digest(self):
        p = active()
        approve(p)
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

    def test_profile_name_compatibility(self):
        for name in ("a", "kim_dev", "a" * 64):
            p = sample()
            p["target_slug"] = name
            self.assertEqual(v.validate(p, CAT), [])
        for name in ("a" * 65, "root", "default", "hermes", "tmp", "test", "_x", "../x"):
            p = sample()
            p["target_slug"] = name
            self.assertTrue(v.validate(p, CAT), name)
        p = sample()
        p.update(mode="extend", target_slug="default")
        self.assertEqual(v.validate(p, CAT), [])

    def test_installed_hermes_reserved_names(self):
        try:
            from hermes_cli.profiles import validate_profile_name
        except ImportError:
            self.skipTest("run in Hermes Python to check native reserved names")
        for name in ("sudo", "test", "root", "tmp", "hermes"):
            with self.assertRaises(ValueError):
                validate_profile_name(name)
            p = sample()
            p["target_slug"] = name
            self.assertTrue(v.validate(p, CAT), name)

    def test_mutation_plan_cannot_be_empty_or_malformed(self):
        for key in ("proposed_changes", "checkpoints", "rollback", "tests"):
            for value in (None, [], [" "], [{}]):
                p = sample()
                p[key] = value
                self.assertTrue(v.validate(approve(p), CAT, True), key)

    def test_failed_checkpoint_and_premature_results(self):
        for status in ("FAIL", "NOT TESTED", "N/A", None):
            p = sample()
            p["checkpoints"][0]["status"] = status
            self.assertTrue(v.validate(approve(p), CAT, True))
        p = sample()
        p["tests"][0]["status"] = "PASS"
        self.assertTrue(v.validate(approve(p), CAT, True))

    def test_domain_scope_and_evidence(self):
        for key in ("mission", "model", "autonomy", "skills", "orchestration", "collaboration", "review"):
            p = active()
            next(d for d in p["domains"] if d["id"] == key)["status"] = "deferred"
            self.assertTrue(v.validate(approve(p), CAT, True), key)
        p = sample()
        d = next(d for d in p["domains"] if d["id"] == "communication")
        d["status"] = "deferred"
        self.assertEqual(v.validate(p, CAT), [])
        d["status"] = "verified default"
        self.assertTrue(v.validate(p, CAT))
        d["evidence"] = "fixture"
        self.assertEqual(v.validate(p, CAT), [])
        p["domains"].append(dict(d, id="unknown"))
        self.assertTrue(v.validate(p, CAT))

    def test_route_belongs_to_caller_and_mode(self):
        self.assertEqual(v.validate(routed(), CAT), [])
        for change in ({"caller":"another"}, {"target":"example"}, {"target":"test"},
                       {"mode":"peer"}, {"mode":None}, {"target":"../worker"}):
            p = routed()
            p["approved_routes"][0].update(change)
            self.assertTrue(v.validate(approve(p), CAT, True), change)
        p = routed()
        p["approved_routes"] *= 2
        self.assertTrue(v.validate(p, CAT))

    def test_enabled_feature_has_recorded_test(self):
        p = active()
        p["native_capabilities"][1]["test"] = "missing"
        self.assertTrue(v.validate(p, CAT))
        p = sample()
        p["tests"] *= 2
        self.assertTrue(v.validate(p, CAT))
        p = sample()
        p["native_capabilities"].append({"id":"memory","status":"enabled","test":"discovery","evidence":"fixture"})
        self.assertTrue(v.validate(p, CAT))

    def test_read_only_audit(self):
        p = sample()
        p.update(mode="audit", proposed_changes=[], tests=[], checkpoints=[], rollback=[])
        self.assertEqual(v.validate(p, CAT), [])
        self.assertTrue(v.validate(approve(p), CAT, True))
        p["proposed_changes"] = [{"target":"config.yaml","change":"write"}]
        self.assertTrue(v.validate(p, CAT))

    def test_future_approval_and_boolean_revision(self):
        for change in ({"time":"2999-01-01T00:00:00Z"}, {"time":"2025-01-01"}, {"revision":True}):
            p = approve(sample())
            p["approval"].update(change)
            self.assertTrue(v.validate(p, CAT, True))

    def test_results_need_current_evidence_for_all_checks(self):
        p = approve(active())
        self.assertEqual(v.validate(p, CAT, True), [])
        self.assertTrue(v.validate(p, CAT, verify_results=True))
        p["execution_records"].append(observation(p))
        self.assertTrue(v.validate(p, CAT, verify_results=True))
        p["execution_records"].append(observation(p, "worker"))
        self.assertEqual(v.validate(p, CAT, verify_results=True), [])
        p["revision"] += 1
        self.assertTrue(v.validate(approve(p), CAT, verify_results=True))

    def test_result_failures_and_retries(self):
        for change in ({"test_id":"unrelated"}, {"evidence":" "}, {"observed":""}, {"version":""},
                       {"time":"2025-01-01T00:00:00Z"}, {"time":"2999-01-01T00:00:00Z"},
                       {"status":"NOT TESTED"}, {"status":"FAIL"}, {"status":"N/A"}):
            p = approve(sample())
            p["execution_records"] = [dict(observation(p), **change)]
            self.assertTrue(v.validate(p, CAT, verify_results=True), change)
        p = approve(sample())
        p["execution_records"] = [dict(observation(p), status="FAIL"), observation(p)]
        self.assertEqual(v.validate(p, CAT, verify_results=True), [])
        p["execution_records"].append(dict(observation(p), status="FAIL"))
        self.assertTrue(v.validate(p, CAT, verify_results=True))

    def test_cli_invalid_json_and_stage_separation(self):
        with tempfile.TemporaryDirectory() as d:
            f = Path(d) / "plan.json"
            def run(*opts):
                return subprocess.run([sys.executable, v.__file__, str(f), *opts], capture_output=True, text=True)
            for bad in ('{"x":1,"x":2}', '{"x":NaN}', '[]'):
                f.write_text(bad)
                r = run()
                self.assertEqual(r.returncode, 2)
                self.assertFalse(json.loads(r.stdout)["valid"])
            p = approve(sample())
            f.write_text(json.dumps(p))
            self.assertEqual(run("--require-approval").returncode, 0)
            self.assertEqual(run("--verify-results").returncode, 1)
            self.assertNotEqual(run("--draft","--verify-results").returncode, 0)
            p["execution_records"] = [observation(p)]
            f.write_text(json.dumps(p))
            self.assertEqual(run("--verify-results").returncode, 0)

    def test_legacy_plans_need_explicit_migration(self):
        p = sample()
        p["schema_version"] = 4
        self.assertTrue(v.validate(approve(p), CAT, True))


class InstallTests(unittest.TestCase):
    def setUp(self):
        tmp = tempfile.TemporaryDirectory()
        self.addCleanup(tmp.cleanup)
        self.home = Path(tmp.name)
        (self.home / "config.yaml").write_text("{}")
        self.runner = Mock(side_effect=self.respond)
        self.files = {str(p.relative_to(installer.SOURCE)):p for p in installer.SOURCE.rglob("*")
                      if p.is_file() and "__pycache__" not in p.parts and not p.name.startswith(".")}

    def put_bundle(self, home, identifier=installer.IDENTIFIER):
        root = home / "skills"
        hub = root / ".hub"
        hub.mkdir(parents=True, exist_ok=True)
        entry = {"identifier":identifier, "source":"github", "install_path":"hermes-profile"}
        (hub / "lock.json").write_text(json.dumps({"installed":{"hermes-profile":entry}}))
        for rel, source in self.files.items():
            path = root / "hermes-profile" / rel
            path.parent.mkdir(parents=True, exist_ok=True)
            path.write_bytes(source.read_bytes())

    def respond(self, cmd, **kwargs):
        if cmd[4] == "install":
            self.put_bundle(Path(kwargs["env"]["HERMES_HOME"]))
        lines = ["Name: hermes-profile", "Source: github", "Identifier: " + installer.IDENTIFIER, *self.files]
        return subprocess.CompletedProcess(cmd, 0, stdout="\n".join(lines), stderr="")

    def invoke(self, home=None, upgrade=False):
        with patch("builtins.print"):
            installer.install(home or self.home, upgrade, self.runner, executable="hermes")

    def test_native_install(self):
        (self.home / "active_profile").write_text("other")
        self.invoke()
        cmds = [c.args[0] for c in self.runner.call_args_list]
        full_id = "aingyoy/hermes-profile-skill/skills/hermes-profile"
        self.assertEqual(cmds[0], ["hermes", "-p", "default", "skills", "inspect", full_id])
        self.assertEqual(cmds[1], ["hermes", "-p", "default", "skills", "install", full_id])
        self.assertEqual(cmds[2][4:], ["list", "--source", "hub"])
        self.assertEqual(self.runner.call_args_list[0].kwargs["env"]["HERMES_HOME"], str(self.home.resolve()))

    def test_named_profile(self):
        named = self.home / "profiles" / "kim_dev"
        named.mkdir(parents=True)
        (named / "config.yaml").write_text("{}")
        self.invoke(named)
        self.assertEqual(self.runner.call_args.args[0][1:3], ["-p", "kim_dev"])
        self.assertFalse((self.home / "skills").exists())

    def test_invalid_home(self):
        other = self.home / "empty"
        other.mkdir()
        with self.assertRaises(ValueError):
            self.invoke(other)
        self.runner.assert_not_called()

    def test_native_upgrade(self):
        self.put_bundle(self.home)
        self.invoke(upgrade=True)
        self.assertEqual(self.runner.call_args_list[1].args[0][4:], ["update","hermes-profile"])
        self.assertNotIn("--force", str(self.runner.call_args_list))

    def test_untracked_or_different_source(self):
        with self.assertRaises(ValueError):
            self.invoke(upgrade=True)
        self.put_bundle(self.home, "other/repo/skills/hermes-profile")
        with self.assertRaises(ValueError):
            self.invoke(upgrade=True)
        self.runner.assert_not_called()

    def test_zero_exit_does_not_mean_inspection_succeeded(self):
        self.runner.side_effect = None
        self.runner.return_value = subprocess.CompletedProcess([], 0, stdout="Error: Could not find " + installer.IDENTIFIER)
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(self.runner.call_count, 1)

    def test_no_install_on_partial_preview(self):
        self.files.pop("templates/profile-plan.json")
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(self.runner.call_count, 1)

    def test_cancelled_install(self):
        self.runner.side_effect = lambda cmd, **kw: self.respond(cmd, **kw) if cmd[4] == "inspect" else None
        with self.assertRaises(RuntimeError):
            self.invoke()
        self.assertEqual(self.runner.call_count, 2)

    def test_preserve_local_edits(self):
        self.put_bundle(self.home)
        changed = self.home / "skills/hermes-profile/SKILL.md"
        changed.write_text("local edits")
        with self.assertRaises(RuntimeError):
            self.invoke(upgrade=True)
        self.assertEqual(changed.read_text(), "local edits")

    def test_documented_bundle(self):
        readme = (ROOT / "README.md").read_text(encoding="utf-8")
        self.assertIn("skills inspect " + installer.IDENTIFIER, readme)
        self.assertIn("skills install " + installer.IDENTIFIER, readme)
        self.assertEqual(set(CAT["actions"]), set(v.TEMPLATE["permissions"]))
        self.assertEqual({a["id"] for a in CAT["axes"]}, set(v.TEMPLATE["preferences"]))
        self.assertEqual(CAT["catalog_version"], v.TEMPLATE["catalog_version"])
        self.assertEqual(len(v.DOMAINS), len(v.TEMPLATE["domains"]))



# Topic plan contract tests; no live profile writes.
class InterviewPlanTests(unittest.TestCase):
    def test_optional_and_digest_bound(self):
        p = sample()
        p.pop("interview_items", None)
        self.assertEqual(v.validate(p, CAT), [])
        approve(p)
        p["interview_items"] = {"topic.speech_register":{"status":"confirmed","value":"존댓말","source_ref":"fixture","disposition":"retain_only"}}
        self.assertTrue(v.validate(p, CAT, True))
        approve(p)
        self.assertEqual(v.validate(p, CAT, True), [])

    def test_skip_unknown_and_apply_mapping(self):
        p = sample()
        p["interview_items"] = {"topic.speech_register":{"status":"skipped","value":None}}
        self.assertEqual(v.validate(p, CAT), [])
        p["interview_items"]["topic.speech_register"]["value"] = "반말"
        self.assertTrue(v.validate(p, CAT))
        p["interview_items"] = {"tone":{"status":"skipped","value":None}}
        self.assertTrue(v.validate(p, CAT))
        p["interview_items"] = {"topic.speech_register":{"status":"confirmed","value":"존댓말","source_ref":"fixture",
            "disposition":"apply","target":"AGENTS.md","rule":"Use honorifics.","test_id":"discovery"}}
        p["proposed_changes"].append({"target":"AGENTS.md","change":"Use honorifics."})
        self.assertEqual(v.validate(p, CAT), [])
        for change in ("Never Use honorifics.", "Use honorifics. Only on weekends."):
            p["proposed_changes"][-1]["change"] = change
            self.assertTrue(any("exact topic rule" in e for e in v.validate(p, CAT)))
        p["proposed_changes"][-1]["change"] = "Use honorifics."
        p["interview_items"]["topic.speech_register"]["rule"] = "Unplanned behavior."
        self.assertTrue(any("exact topic rule" in e for e in v.validate(p, CAT)))
        p["interview_items"]["topic.speech_register"]["rule"] = "Use honorifics."
        p["interview_items"]["topic.speech_register"]["target"] = "memories/USER.md"
        p["proposed_changes"].append({"target":"memories/USER.md","change":"Use honorifics."})
        self.assertTrue(any("consented memory" in e for e in v.validate(p, CAT)))
        p["interview_items"]["topic.speech_register"]["test_id"] = "missing"
        self.assertTrue(any("acceptance test" in e for e in v.validate(p, CAT)))

    def test_multi_topic_plan_value(self):
        p = sample()
        p["interview_items"] = {"topic.values":{"status":"confirmed","value":["정확성과 정직","성장과 창의성"],
            "source_ref":"fixture","disposition":"retain_only"}}
        self.assertEqual(v.validate(p, CAT), [])
        approve(p)
        self.assertEqual(v.validate(p, CAT, True), [])
        p["interview_items"]["topic.values"]["value"].append("건너뛰기")
        self.assertTrue(v.validate(p, CAT))
        p["interview_items"] = {"topic.speech_register":{"status":"confirmed","value":["존댓말","반말"],
            "source_ref":"fixture","disposition":"retain_only"}}
        self.assertTrue(v.validate(p, CAT))

    def test_address_category_cannot_be_an_applied_name(self):
        p = sample()
        rule = "Use the confirmed title."
        item = {"status":"confirmed", "value":"팀장님", "source_ref":"fixture",
                "disposition":"apply", "rule":rule, "target":"AGENTS.md", "test_id":"discovery"}
        p["interview_items"] = {"topic.address":item}
        p["proposed_changes"].append({"target":"AGENTS.md", "change":rule})
        self.assertEqual(v.validate(p, CAT), [])
        for category in ("이름이나 닉네임", " 직함이나 정해진 호칭 "):
            item["value"] = category
            self.assertTrue(any("specific value required" in e for e in v.validate(p, CAT)))

    def test_reserved_skip_after_trim(self):
        import copy
        catalog = copy.deepcopy(CAT)
        catalog["korean_interview"]["topics"][0]["choices_ko"][0] = " 건너뛰기 "
        self.assertTrue(any("invalid topic choices" in e for e in v.validate(sample(), catalog)))

    def test_invalid_catalog_mapping(self):
        import copy
        catalog = copy.deepcopy(CAT)
        catalog["korean_interview"]["topics"][0]["domain"] = "unknown"
        self.assertTrue(any("topic domain" in e for e in v.validate(sample(), catalog)))

if __name__ == "__main__":
    unittest.main()
