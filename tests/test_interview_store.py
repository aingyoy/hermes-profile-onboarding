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
              "choices_offered":s["pending"]["card"]["choices"],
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
            self.assertEqual(self.call("read"), s)
            rev = s["revision"]
        final = self.begin(rev)
        self.assertIsNone(final["pending"])
        self.assertEqual({k:v["value"] for k,v in final["items"].items()}, expected)
