"""Contract tests using the real pinned upstream pure functions (no live UI)."""
# The extracted functions use PEP 604 hints. Defer them under Python 3.9.
from __future__ import annotations

import ast
import json
import os
import sys
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1] / "skills/hermes-profile"
sys.path.insert(0, str(ROOT / "scripts"))
import interview_state
import interview_store

CAT = json.loads((ROOT / "templates/choice-catalog.json").read_text(encoding="utf-8"))
UPSTREAM = os.environ.get("HERMES_CONTRACT_SOURCE")

def selected_functions(path, names, constants=()):
    source = ast.parse(path.read_text(encoding="utf-8"), filename=str(path))
    nodes = []
    for node in source.body:
        if isinstance(node, ast.FunctionDef) and node.name in names:
            nodes.append(node)
        elif isinstance(node, ast.Assign) and any(isinstance(x, ast.Name) and x.id in constants for x in node.targets):
            nodes.append(node)
    module = ast.Module(body=nodes, type_ignores=[])
    scope = {"json": json}
    exec(compile(module, str(path), "exec"), scope)
    return scope

@unittest.skipUnless(UPSTREAM, "pinned upstream checkout not provided")
class UpstreamClarifyContractTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        upstream = Path(UPSTREAM)
        cls.tool = selected_functions(upstream / "tools/clarify_tool.py",
            {"mark_recommended","strip_recommended","_clean_answer","_normalize_questions","_response_status","_result"},
            {"MAX_CHOICES","MAX_QUESTIONS","MAX_CHOICE_CHARS","RECOMMENDED_LABEL","_SHAPE"})
        cls.gateway = selected_functions(upstream / "approval/clarify_gateway.py", {"resolve_clarify_timeout"})

    def test_all_37_card_contracts(self):
        normalize, result = self.tool["_normalize_questions"], self.tool["_result"]
        for key in interview_state.interview_order(CAT, "personalization"):
            with self.subTest(key=key):
                card = interview_store.question_spec(CAT,key)
                normalized, error = normalize([card])
                self.assertIsNone(error)
                self.assertEqual(normalized[0]["choices_offered"],card["choices"])
                self.assertEqual(normalized[0]["question"],card["question"])
                self.assertEqual(normalized[0]["multi_select"],card["multi_select"])
                labels = [x for x in card["choices"] if x != "건너뛰기"]
                expected = labels[:2] if card["multi_select"] else labels[0]
                raw = [normalized[0]["choices"][0],labels[1]] if card["multi_select"] else normalized[0]["choices"][0]
                reply = json.loads(result(normalized,{"answers":{"q0":raw},"outcome":"submitted"}))
                self.assertEqual(interview_state.classify_result(reply,card["question"],multi_select=card["multi_select"],choices=card["choices"]),("confirmed",expected))
                for outcome in ("timed_out","cancelled","undelivered"):
                    reply = json.loads(result(normalized,{"answers":{},"outcome":outcome}))
                    self.assertEqual(interview_state.classify_result(reply,card["question"],multi_select=card["multi_select"],choices=card["choices"]),("paused",None))

    def test_address_detail_card_accepts_custom_input(self):
        card = interview_store.question_spec(CAT, "topic.address", detail=True)
        normalized, err = self.tool["_normalize_questions"]([card])
        self.assertIsNone(err)
        self.assertIsNone(normalized[0]["choices_offered"])
        for answer, expected in (("팀장님", ("confirmed", "팀장님")), ("건너뛰기", ("skipped", None))):
            payload = self.tool["_result"](normalized, {"answers":{"q0":answer}, "outcome":"submitted"})
            self.assertEqual(interview_state.classify_result(
                json.loads(payload), card["question"], choices=None), expected)

    def test_empty_transport_reply_is_not_explicit_skip(self):
        card = interview_store.question_spec(CAT, "tone")
        normalized, err = self.tool["_normalize_questions"]([card])
        self.assertIsNone(err)
        result = self.tool["_result"](normalized, {"answers":{"q0":""}, "outcome":"submitted"})
        self.assertEqual(interview_state.classify_result(
            json.loads(result), card["question"], choices=card["choices"]), ("paused", None))

    def test_other_skip_and_timeout_precedence(self):
        normalize, result = self.tool["_normalize_questions"],self.tool["_result"]
        for key in ("tone","topic.values"):
            card = interview_store.question_spec(CAT,key)
            n,err = normalize([card])
            self.assertIsNone(err)
            for raw in ("직접 입력한 답변","건너뛰기"):
                reply = json.loads(result(n,{"answers":{"q0":raw},"outcome":"submitted"}))
                expected = ("skipped",None) if raw=="건너뛰기" else ("confirmed",[raw] if card["multi_select"] else raw)
                self.assertEqual(interview_state.classify_result(reply,card["question"],multi_select=card["multi_select"],choices=card["choices"]),expected)
        timeout = self.gateway["resolve_clarify_timeout"]
        self.assertEqual(timeout({"agent":{"clarify_timeout":0}}),0)
        self.assertEqual(timeout({"clarify":{"timeout":0},"agent":{"clarify_timeout":600}}),0)
        self.assertEqual(timeout({"clarify":{"timeout":600},"agent":{"clarify_timeout":0}}),600)
