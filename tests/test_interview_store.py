import importlib.util
import json
import os
import sys
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path
from unittest.mock import patch

ROOT = Path(__file__).resolve().parents[1] / "skills/hermes-profile"
sys.path.insert(0, str(ROOT / "scripts"))
import interview_store as store
CAT = json.loads((ROOT / "templates/choice-catalog.json").read_text(encoding="utf-8"))

class StoreTests(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.dir = Path(self.tmp.name).resolve()
        self.base = {"owner_ref":"synthetic-owner","profile_ref":"h"}
        self.call("init", consent_ref="fixture",expires_at="2099-01-01T00:00:00Z")

    def tearDown(self):
        self.tmp.cleanup()

    def call(self,op,**kwargs):
        return store.transact(self.dir,dict(self.base,op=op,**kwargs),CAT)

    def begin(self,rev=0,**kwargs):
        return self.call("begin",expected_revision=rev,route="personalization",**kwargs)

    def finish(self,s,outcome="submitted",answer="선택",**kwargs):
        r = {"outcome":outcome,"responses":[{"question":s["pending"]["card"]["question"].strip(),
              "choices_offered":s["pending"]["card"].get("choices"),
              "status":"answered","user_response":answer}]}
        return self.call("finish",expected_revision=s["revision"],request_id=s["pending"]["request_id"],
                         result=r,confirmed=True,source_ref="fixture",**kwargs)

    def test_reopen_and_stale(self):
        s = self.begin()
        with self.assertRaises(ValueError):
            self.begin(s["revision"])
        end = self.finish(s)
        self.assertEqual(end["items"]["tone"]["value"],"선택")
        with self.assertRaises(ValueError):
            self.finish(s)
        self.assertEqual(self.call("read"),end)
        self.assertEqual(self.begin(end["revision"])["current"],"topic.speech_register")

    def test_timeout_pause_and_edit_preserves(self):
        s = self.begin()
        paused = self.finish(s,outcome="timed_out")
        self.assertEqual(paused["current"],"tone")
        self.assertFalse(paused["items"])
        with self.assertRaises(ValueError):
            self.begin(paused["revision"])
        s = self.begin(paused["revision"],explicit_resume=True)
        end = self.finish(s)
        edit = self.begin(end["revision"],revisit="tone",explicit=True)
        paused = self.finish(edit,outcome="cancelled")
        self.assertEqual(paused["items"]["tone"]["value"],"선택")
        again = self.begin(paused["revision"],explicit_resume=True)
        self.assertEqual(again["current"],"tone")

    def test_concurrent_response_and_owner(self):
        s = self.begin()
        def run(_):
            try:
                self.finish(s)
                return True
            except ValueError:
                return False
        with ThreadPoolExecutor(max_workers=2) as ex:
            self.assertEqual(sum(ex.map(run,range(2))),1)
        with self.assertRaises(ValueError):
            store.transact(self.dir,{"op":"read","owner_ref":"other","profile_ref":"h"},CAT)

    def test_write_failure_and_retire(self):
        s = self.begin()
        with patch.object(store.os,"replace",side_effect=OSError("fixture failure")):
            with self.assertRaises(OSError):
                self.finish(s)
        self.assertEqual(self.call("read"),s)
        r = self.call("retire",expected_revision=s["revision"],request_id=s["pending"]["request_id"],retired_evidence="closed-fixture")
        self.assertEqual(r["phase"],"paused")

    def test_skip_withdraw_and_purge(self):
        s = self.begin()
        end = self.finish(s,answer="건너뛰기")
        self.assertEqual(end["items"]["tone"],{"status":"skipped","value":None})
        s = self.begin(end["revision"])
        end = self.finish(s)
        end = self.call("withdraw",expected_revision=end["revision"],explicit=True,id="topic.speech_register")
        self.assertEqual(end["items"]["topic.speech_register"]["status"],"withdrawn")
        self.assertIsNone(end["items"]["topic.speech_register"]["value"])
        self.assertIsNone(self.call("purge",expected_revision=end["revision"],explicit=True))
        self.assertFalse((self.dir/"state.json").exists())

    def test_private_file_and_expiry(self):
        self.assertEqual((self.dir/"state.json").stat().st_mode & 0o777,0o600)
        with patch.object(store,"now",return_value=store.expiry("2100-01-01T00:00:00Z")):
            self.assertTrue(self.call("read")["expired"])
            with self.assertRaises(ValueError):
                self.begin()
        os.chmod(self.dir,0o755)
        with self.assertRaises(ValueError):
            self.call("read")

    def test_expired_pending_can_be_retired_without_revealing_answers(self):
        s = self.begin()
        with patch.object(store,"now",return_value=store.expiry("2100-01-01T00:00:00Z")):
            expired = self.call("read")
            self.assertEqual(expired["pending"],{"request_id":s["pending"]["request_id"]})
            with self.assertRaises(ValueError):
                self.finish(s)
            done = self.call("retire",expected_revision=expired["revision"],
                             request_id=expired["pending"]["request_id"],retired_evidence="closed-fixture")
            self.assertIsNone(done["pending"])
            self.assertNotIn("items",done)

    def test_pause_route_mismatch(self):
        s = self.call("seed",expected_revision=0,id="topic.humor",status="confirmed",value="가끔",source_ref="fixture")
        edit = self.begin(s["revision"],revisit="topic.humor",explicit=True)
        paused = self.finish(edit,outcome="cancelled")
        with self.assertRaises(ValueError):
            self.call("begin",expected_revision=paused["revision"],route="personal_core",explicit_resume=True)
        self.assertEqual(self.begin(paused["revision"],explicit_resume=True)["current"],"topic.humor")


    def test_all_card_choices_and_mode(self):
        axes = {a["id"]:a for a in CAT["axes"]}
        topics = {t["id"]:t for t in CAT["korean_interview"]["topics"]}
        for key in store.interview_order(CAT,"personalization"):
            card = store.question_spec(CAT,key)
            expected = topics[key]["choices_ko"] if key in topics else [o["label"] for o in axes[key]["options"]]
            self.assertEqual([x for x in card["choices"] if x != "건너뛰기"],expected)
            self.assertTrue(2 <= len(card["choices"]) <= 4)
            self.assertEqual(card["multi_select"],key in topics and topics[key]["multi_select"])
            self.assertIn("복수 선택 가능" if card["multi_select"] else "한 가지 선택",card["question"])

    def test_multi_round_trip_and_mixed_skip(self):
        s = self.call("seed",expected_revision=0,id="topic.values",status="confirmed",value="정확성과 정직",source_ref="fixture")
        s = self.begin(s["revision"],revisit="topic.values",explicit=True)
        values = ["정확성과 정직","성장과 창의성"]
        end = self.finish(s,answer=values)
        self.assertEqual(end["items"]["topic.values"]["value"],values)
        self.assertEqual(self.call("read"),end)
        edit = self.begin(end["revision"],revisit="topic.values",explicit=True)
        paused = self.finish(edit,answer=[values[0],"건너뛰기"])
        self.assertEqual(paused["phase"],"paused")
        self.assertEqual(paused["items"]["topic.values"]["value"],values)

    def test_blank_skip_requires_distinct_transport(self):
        s = self.begin()
        def blank(state):
            pending = state["pending"]
            card = pending["card"]
            row = {"question":card["question"], "choices_offered":card["choices"],
                   "status":"skipped", "user_response":None}
            return self.call("finish", expected_revision=state["revision"], request_id=pending["request_id"],
                             result={"outcome":"submitted", "responses":[row]})
        paused = blank(s)
        self.assertEqual(paused["phase"], "paused")
        self.assertEqual(paused["items"], {})
        resumed = self.begin(paused["revision"], explicit_resume=True, distinct_skip=True)
        self.assertEqual(blank(resumed)["items"]["tone"], {"status":"skipped","value":None})

    def test_axis_id_bound_to_presented_options(self):
        import copy
        s = self.begin()
        choice = s["pending"]["card"]["choices"][1]
        changed = copy.deepcopy(CAT)
        axis = next(a for a in changed["axes"] if a["id"] == "tone")
        axis["options"][1]["id"] = "changed"
        with patch.dict(CAT, changed):
            saved = self.finish(s, answer=choice)
        self.assertEqual(saved["items"]["tone"]["choice"], "B")
        edit = self.begin(saved["revision"], explicit=True, revisit="tone")
        custom = self.finish(edit, answer="직접 입력한 예시")
        self.assertNotIn("choice", custom["items"]["tone"])

    def test_status_read_only_projection_and_expiry(self):
        s = self.finish(self.begin(), answer="private-answer")
        s = self.finish(self.begin(s["revision"]), answer="건너뛰기")
        s = self.call("seed", expected_revision=s["revision"], id="topic.humor",
                      status="withdrawn", value=None, source_ref="private-source")
        s = self.begin(s["revision"], explicit=True, revisit="tone")
        before = (self.dir / "state.json").stat()
        with patch.object(store, "write_atomic", side_effect=AssertionError):
            report = self.call("status")
            self.assertEqual(report["counts"], {"confirmed":1, "skipped":1, "withdrawn":1, "unanswered":34})
            self.assertEqual(report["items"]["confirmed"], ["tone"])
            self.assertEqual((report["phase"], report["current"]), ("active", "tone"))
            core = self.call("status", route="personal_core")
            self.assertEqual(core["total"], len(CAT["korean_interview"]["core_order"]))
            self.assertEqual(sum(core["counts"].values()), core["total"])
            self.assertEqual(core["items"]["withdrawn"], [])
            for secret in ("private-answer", "private-source", "synthetic-owner", "fixture",
                           s["pending"]["request_id"], s["pending"]["card"]["question"]):
                self.assertNotIn(secret, json.dumps(report, ensure_ascii=False))
            with self.assertRaises(ValueError):
                self.call("status", profile_ref="foreign")
            with patch.object(store, "now", return_value=store.expiry("2100-01-01T00:00:00Z")):
                self.assertEqual(self.call("status"), {"expired":True})
        self.assertEqual((self.dir / "state.json").stat().st_mtime_ns, before.st_mtime_ns)
        self.assertEqual(self.call("read"), s)

    def test_summary_only_never_returns_per_item_data_or_changes_state(self):
        s = self.finish(self.begin(), answer="private-answer")
        s = self.finish(self.begin(s["revision"]), outcome="timed_out")
        s = self.begin(s["revision"], revisit="tone", explicit=True)
        before = (self.dir / "state.json").read_bytes()
        report = self.call("status", summary_only=True)
        self.assertEqual(report, {
            "route":"personalization", "phase":"active", "total":37,
            "counts":{"confirmed":1, "skipped":0, "withdrawn":0, "unanswered":36}})
        self.assertEqual(self.call("status", route="personal_core", summary_only=True)["total"], 16)
        self.assertEqual(self.call("status")["current"], "tone")
        with self.assertRaises(ValueError):
            self.call("status", summary_only="true")
        with self.assertRaises(ValueError):
            self.call("read", summary_only=True)
        with self.assertRaises(ValueError):
            self.call("status", summary_only=True, owner_ref="foreign")
        with patch.object(store, "now", return_value=store.expiry("2100-01-01T00:00:00Z")):
            self.assertEqual(self.call("status", summary_only=True), {"expired":True})
        self.assertEqual((self.dir / "state.json").read_bytes(), before)
        self.assertEqual(self.call("read"), s)

    def test_inconsistent_active_card_is_neither_reported_nor_committed(self):
        s = self.begin()
        for field, value in (("id", "topic.relationship"), ("profile_ref", "another"),
                             ("owner_ref", "another"), ("revision", True), ("request_id", " ")):
            with self.subTest(field=field):
                bad = dict(s, pending={**s["pending"], field:value})
                store.write_atomic(self.dir, bad)
                with self.assertRaises(ValueError):
                    self.call("status", summary_only=True)
                with self.assertRaises(ValueError):
                    self.finish(s)
                self.assertEqual(self.call("read"), bad)
        store.write_atomic(self.dir, s)
        self.assertEqual(self.finish(s)["items"]["tone"]["status"], "confirmed")

    def test_phase_and_pending_must_agree_before_advancing(self):
        s = self.begin()
        for bad in (dict(s, pending=None), dict(s, phase="idle")):
            store.write_atomic(self.dir, bad)
            with self.assertRaises(ValueError):
                self.call("status")
            with self.assertRaises(ValueError):
                self.begin(s["revision"])
            self.assertEqual(self.call("read"), bad)

    def test_status_does_not_initialize_a_directory(self):
        empty = self.dir / "empty"
        empty.mkdir(mode=0o700)
        with self.assertRaises(FileNotFoundError):
            store.transact(empty, dict(self.base, op="status"), CAT)
        self.assertEqual(list(empty.iterdir()), [])

    def test_seed_after_timeout_does_not_reopen_recorded_items(self):
        for status in ("confirmed", "skipped", "withdrawn"):
            with self.subTest(status=status), tempfile.TemporaryDirectory() as tmp:
                directory = Path(tmp).resolve()
                def call(op, **kw):
                    return store.transact(directory, dict(self.base, op=op, **kw), CAT)
                call("init", consent_ref="fixture", expires_at="2099-01-01T00:00:00Z")
                card = call("begin", expected_revision=0, route="personalization")
                paused = call("finish", expected_revision=card["revision"],
                              request_id=card["pending"]["request_id"], result={"outcome":"timed_out"})
                saved = call("seed", expected_revision=paused["revision"], id="tone", status=status,
                             value="brief" if status == "confirmed" else None, source_ref="prior")
                self.assertIsNone(saved["current"])
                with self.assertRaises(ValueError):
                    call("begin", expected_revision=saved["revision"], route="personalization")
                resumed = call("begin", expected_revision=saved["revision"], route="personalization",
                               explicit_resume=True)
                self.assertEqual(resumed["current"], "topic.speech_register")

    def test_withdraw_paused_edit_can_continue(self):
        s = self.finish(self.begin())
        edit = self.begin(s["revision"], explicit=True, revisit="tone")
        paused = self.finish(edit, outcome="cancelled")
        s = self.call("withdraw", explicit=True, expected_revision=paused["revision"], id="tone")
        self.assertEqual(s["phase"], "paused")
        resumed = self.begin(s["revision"], explicit_resume=True)
        self.assertEqual(resumed["current"], "topic.speech_register")
        self.assertEqual(resumed["items"]["tone"]["status"], "withdrawn")

    def test_edit_while_paused_restores_the_interrupted_question(self):
        s = self.finish(self.begin())
        paused = self.finish(self.begin(s["revision"]), outcome="timed_out")
        edit = self.begin(paused["revision"], explicit=True, revisit="tone")
        self.assertEqual(self.call("status")["suspended"], paused["current"])
        saved = self.finish(edit, answer="revised")
        self.assertEqual((saved["phase"], saved["current"]), ("paused", paused["current"]))
        self.assertEqual(saved["items"]["tone"]["value"], "revised")
        with self.assertRaises(ValueError):
            self.begin(saved["revision"])
        self.assertEqual(self.begin(saved["revision"], explicit_resume=True)["current"], paused["current"])

    def test_focused_address_without_prior_interview(self):
        with self.assertRaises(ValueError):
            self.begin(revisit="topic.address")
        with self.assertRaises(ValueError):
            self.begin(revisit="unknown", explicit=True)
        s = self.begin(revisit="topic.address", explicit=True)
        s = self.finish(s, answer="이름이나 닉네임")
        self.assertNotIn("topic.address", s["items"])
        self.assertEqual(s["phase"], "needs_detail")
        saved = self.finish(self.begin(s["revision"]), answer="하늘")
        self.assertEqual(set(saved["items"]), {"topic.address"})
        self.assertEqual(saved["items"]["topic.address"]["value"], "하늘")
        self.assertIsNone(saved["pending"])
        self.assertIsNone(saved["current"])

    def test_legacy_paused_skip_is_not_edit_permission(self):
        s = self.finish(self.begin(), answer="건너뛰기")
        s.update(current="tone", phase="paused")
        store.write_atomic(self.dir, s)
        resumed = self.begin(s["revision"], explicit_resume=True)
        self.assertEqual(resumed["current"], "topic.speech_register")

    def test_address_needs_a_literal_and_preserves_previous_choice(self):
        key = "topic.address"
        with self.assertRaises(ValueError):
            self.call("seed", expected_revision=0, id=key, status="confirmed",
                      value="이름이나 닉네임", source_ref="prior")
        s = self.call("seed", expected_revision=0, id=key, status="confirmed",
                      value="기존 호칭", source_ref="prior")
        for category in ("이름이나 닉네임", "직함이나 정해진 호칭"):
            edit = self.begin(s["revision"], explicit=True, revisit=key)
            s = self.finish(edit, answer=category)
            self.assertEqual((s["phase"], s["current"]), ("needs_detail", key))
            self.assertTrue(self.call("status")["needs_detail"])
            detail = self.begin(s["revision"])
            self.assertNotIn("choices", detail["pending"]["card"])
            paused = self.finish(detail, outcome="timed_out")
            self.assertEqual(paused["items"][key]["value"], "기존 호칭")
            again = self.begin(paused["revision"], explicit_resume=True)
            self.assertEqual(detail["pending"]["card"], again["pending"]["card"])
            s = self.finish(again, answer="건너뛰기")
            self.assertEqual(s["items"][key]["value"], "기존 호칭")
        edit = self.begin(s["revision"], explicit=True, revisit=key)
        s = self.finish(edit, answer="직함이나 정해진 호칭")
        saved = self.finish(self.begin(s["revision"]), answer="팀장님")
        self.assertEqual(saved["items"][key]["value"], "팀장님")
        self.assertFalse(self.call("status")["needs_detail"])

    def test_complete_interview_round_trip(self):
        ids = store.interview_order(CAT, "personalization")
        rev = 0
        expected = {}
        for key in ids:
            s = self.begin(rev)
            self.assertEqual(s["current"], key)
            card = s["pending"]["card"]
            available = [x for x in card["choices"] if x != "건너뛰기"]
            answer = available[:2] if card["multi_select"] else available[0]
            s = self.finish(s, answer=answer)
            self.assertEqual(s["phase"], "idle")
            expected[key] = answer
            self.assertEqual(s["items"][key]["value"], answer)
            if key.startswith("topic."):
                self.assertNotIn("choice", s["items"][key])
            else:
                self.assertEqual(s["items"][key]["choice"], "A")
            self.assertEqual(self.call("read"), s)
            rev = s["revision"]
        final = self.begin(rev)
        self.assertIsNone(final["pending"])
        self.assertEqual({k:v["value"] for k,v in final["items"].items()}, expected)
