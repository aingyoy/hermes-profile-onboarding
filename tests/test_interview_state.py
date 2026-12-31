"""Synthetic tests; no actual clarify calls or personal data."""
import importlib.util
import json
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills/hermes-profile"
spec = importlib.util.spec_from_file_location("interview_state", ROOT / "scripts/interview_state.py")
state = importlib.util.module_from_spec(spec)
spec.loader.exec_module(state)


def result(outcome="submitted", status="answered", answer="선택", question="질문"):
    return {"outcome": outcome, "responses": [{"question": question, "status": status, "user_response": answer}]}


class InterviewTests(unittest.TestCase):
    def test_skip_and_confirmed_not_selected(self):
        items = {"a": {"status":"confirmed"}, "b": {"status":"skipped"}}
        self.assertEqual(state.next_question(["a","b","c"], items), "c")
        self.assertIsNone(state.next_question(["a","b"], items))
        items["b"] = {"status":"unanswered"}
        self.assertEqual(state.next_question(["a","b","c"], items), "b")

    def test_resume_pending(self):
        self.assertEqual(state.next_question(["a","b"], {}, "b"), "b")

    def test_confirmed_and_skipped(self):
        self.assertEqual(state.classify_result(result(), "질문"), ("confirmed", "선택"))
        self.assertEqual(state.classify_result(result(answer="건너뛰기"), "질문"), ("skipped", None))
        blank = result(status="skipped", answer=None)
        self.assertEqual(state.classify_result(blank, "질문"), ("paused", None))
        self.assertEqual(state.classify_result(blank, "질문", distinct_skip=True), ("skipped", None))
        self.assertEqual(state.classify_result(blank, "질문", distinct_skip=True, choices=None), ("paused", None))

    def test_stop_on_non_submission_even_with_answer(self):
        for outcome in ("timed_out","cancelled","undelivered","error",None):
            self.assertEqual(state.classify_result(result(outcome=outcome), "질문"), ("paused", None))

    def test_malformed_or_unanswered(self):
        for payload in (None, {}, result(status="unanswered", answer=None), result(answer=" "),
                        result(answer=["선택"]), result(question="다른 질문"),
                        {"outcome":"submitted","responses":[{},{}]}):
            self.assertEqual(state.classify_result(payload, "질문"), ("paused", None))

    def test_current_binding(self):
        p = {"owner_ref":"o", "profile_ref":"p", "request_id":"r", "revision":2}
        self.assertTrue(state.is_current(p,"o","p","r",2))
        self.assertFalse(state.is_current(p,"other","p","r",2))
        self.assertFalse(state.is_current(p,"o","other","r",2))
        self.assertFalse(state.is_current(p,"o","p","old",2))
        self.assertFalse(state.is_current(p,"o","p","r",1))

    def test_catalog_is_additive(self):
        cat = json.loads((ROOT / "templates/choice-catalog.json").read_text(encoding="utf-8"))
        self.assertEqual(len(cat["axes"]),12)
        self.assertTrue(all(a.get("question_ko") and a.get("scenario_ko") for a in cat["axes"]))
        topics = cat["korean_interview"]["topics"]
        self.assertEqual(len({t["id"] for t in topics}),25)
        self.assertTrue(all(t["optional"] and 1 <= len(t["choices_ko"]) <= 4 for t in topics))
        domains = {d["id"] for d in json.loads((ROOT / "templates/profile-plan.json").read_text(encoding="utf-8"))["domains"]}
        self.assertTrue(all(t["domain"] in domains for t in topics))

    def test_personal_first_order_and_existing_state(self):
        cat = json.loads((ROOT / "templates/choice-catalog.json").read_text(encoding="utf-8"))
        core = state.interview_order(cat, "personal_core")
        full = state.interview_order(cat, "personalization")
        self.assertEqual(core[0], "tone")
        self.assertEqual(full[:len(core)], core)
        self.assertEqual(len(full), 37)
        self.assertIn("topic.emotional_response", core)
        self.assertNotIn("delegation", core)
        items = {"tone":{"status":"confirmed"}, "topic.speech_register":{"status":"skipped"}}
        self.assertEqual(state.next_question(core, items), "topic.relationship")
        self.assertEqual(state.next_question(full, items, "topic.growth_goal"), "topic.growth_goal")
        self.assertEqual(state.next_question(core, items, "tone"), "topic.relationship")

    def test_order_validation_and_v1_ids(self):
        cat = json.loads((ROOT / "templates/choice-catalog.json").read_text(encoding="utf-8"))
        spec = cat["korean_interview"]
        ids = {t["id"] for t in spec["topics"]}
        old = {"values","goals","interests","reasoning","tradeoffs","risk_preference","root_cause",
               "routine","knowledge","motivation","relationship","avoidances","format","privacy_preference","growth_goal"}
        self.assertTrue({"topic." + i for i in old} <= ids)
        scenarios = set(cat["scenarios"])
        self.assertTrue(all(t["scenario"] in scenarios for t in spec["topics"] if "scenario" in t))
        with self.assertRaises(ValueError):
            state.interview_order(cat, "specialist")
        spec["personal_order"].append("tone")
        with self.assertRaises(ValueError):
            state.interview_order(cat, "personalization")

    def test_normalized_question_and_tool_error(self):
        self.assertEqual(state.classify_result(result(question="질문"), "  질문  "), ("confirmed", "선택"))
        bad = result()
        bad["tool_error"] = "not delivered"
        self.assertEqual(state.classify_result(bad, "질문"), ("paused", None))
        self.assertEqual(state.classify_result(result(answer=" 건너뛰기 "), "질문"), ("skipped", None))


    def test_multi_native_result(self):
        opts = ["정확성", "성장"]
        def reply(answer):
            r = result(answer=answer)
            r["responses"][0]["choices_offered"] = opts
            return r
        for answer in (opts, [opts[0]], ["직접 입력"]):
            self.assertEqual(state.classify_result(reply(answer), "질문", multi_select=True, choices=opts), ("confirmed", answer))
        self.assertEqual(state.classify_result(reply(["건너뛰기"]), "질문", multi_select=True, choices=opts), ("skipped", None))
        for answer in ([opts[0],"건너뛰기"], [opts[0],opts[0]], [], "잘못된 반환", [1], [" "]):
            self.assertEqual(state.classify_result(reply(answer), "질문", multi_select=True, choices=opts), ("paused", None))
        self.assertEqual(state.classify_result(reply(opts), "질문", choices=opts), ("paused", None))
        self.assertEqual(state.classify_result(reply(opts), "질문", multi_select=True, choices=opts[:1]), ("paused", None))
