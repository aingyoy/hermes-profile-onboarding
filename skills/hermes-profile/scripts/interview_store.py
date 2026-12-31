"""Opt-in private local JSON state. POSIX only; no native tool calls or profile writes."""
import argparse
import fcntl
import json
import os
import stat
import sys
import tempfile
import uuid
from datetime import datetime, timezone
from pathlib import Path
from interview_state import classify_result, interview_order, is_current, next_question, valid_preference

CATALOG = Path(__file__).resolve().parents[1] / "templates/choice-catalog.json"
def text(value):
    return isinstance(value, str) and bool(value.strip())

def now():
    return datetime.now(timezone.utc)

def expiry(value):
    try:
        t = datetime.fromisoformat(value.replace("Z", "+00:00"))
        if t.tzinfo is not None:
            return t
    except (AttributeError, ValueError, TypeError):
        pass
    raise ValueError("timezone-aware expiry required")

def unique(pairs):
    d = {}
    for k, v in pairs:
        if k in d:
            raise ValueError("duplicate JSON key")
        d[k] = v
    return d

def read_json(stream):
    return json.load(stream, object_pairs_hook=unique)

def private_file(fd):
    st = os.fstat(fd)
    if not stat.S_ISREG(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077 or st.st_nlink != 1:
        raise ValueError("unsafe private state file")

def write_atomic(directory, state):
    fd, name = tempfile.mkstemp(prefix=".interview-", dir=directory)
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as out:
            json.dump(state, out, ensure_ascii=False, allow_nan=False)
            out.flush()
            os.fsync(out.fileno())
        os.replace(name, directory / "state.json")
        dfd = os.open(directory, os.O_RDONLY | os.O_DIRECTORY)
        try:
            os.fsync(dfd)
        finally:
            os.close(dfd)
    finally:
        if os.path.exists(name):
            os.unlink(name)

def question_spec(catalog, key):
    if key.startswith("topic."):
        item = next(t for t in catalog["korean_interview"]["topics"] if t["id"] == key)
        choices = list(item["choices_ko"])
        multi = item.get("multi_select") is True
    else:
        item = next(a for a in catalog["axes"] if a["id"] == key)
        choices = [o["label"] for o in item["options"]]
        multi = False
    if not 2 <= len(choices) <= 4 or len(set(choices)) != len(choices):
        raise ValueError("invalid card choices")
    q = item["question_ko"].strip()
    if len(choices) < 4:
        choices.append("건너뛰기")
        skip = "건너뛰기는 단독 선택"
    else:
        skip = "건너뛰려면 직접 입력에 '건너뛰기'"
    mode = "복수 선택 가능" if multi else "한 가지 선택"
    q += " (" + mode + " · 직접 입력 가능 · " + skip + ")"
    return {"question":q, "choices":choices, "multi_select":multi}


def update(s, req, catalog):
    op = req.get("op")
    if op == "read":
        return False, s
    if req.get("expected_revision") != s["revision"] or type(req.get("expected_revision")) is not int:
        raise ValueError("state revision mismatch")
    if op == "purge":
        if s.get("pending") or req.get("explicit") is not True:
            raise ValueError("purge needs explicit request and no pending card")
        return True, None
    if op == "withdraw":
        key = req.get("id")
        if req.get("explicit") is not True or s.get("pending") or key not in s["items"]:
            raise ValueError("withdraw needs explicit request, known item and no pending card")
        s["items"][key] = {"status":"withdrawn", "value":None}
        if s.get("current") == key:
            s["current"] = None
        s["revision"] += 1
        return True, s
    if op == "renew":
        if req.get("explicit") is not True or not text(req.get("consent_ref")) or s.get("pending"):
            raise ValueError("renew needs consent and no pending card")
        if expiry(req.get("expires_at")) <= now():
            raise ValueError("expiry must be future")
        s.update(consent_ref=req["consent_ref"], expires_at=req["expires_at"])
        s["revision"] += 1
        return True, s
    if expiry(s["expires_at"]) <= now() and op != "retire":
        raise ValueError("retention expired; renew or withdraw/purge")
    if op == "seed":
        if s.get("pending") or not text(req.get("source_ref")):
            raise ValueError("seed needs verified prior evidence and no pending card")
        key = req.get("id")
        if key not in interview_order(catalog, "personalization") or key in s["items"]:
            raise ValueError("unknown or already recorded item")
        status, value = req.get("status"), req.get("value")
        if status == "confirmed" and valid_preference(value, question_spec(catalog,key)["multi_select"]):
            clean = [x.strip() for x in value] if isinstance(value, list) else value.strip()
            s["items"][key] = {"status":status,"value":clean,"source_ref":req["source_ref"]}
        elif status in ("skipped","withdrawn") and value is None:
            s["items"][key] = {"status":status,"value":None}
        else:
            raise ValueError("invalid seed")
        s["revision"] += 1
        return True, s
    if op == "begin":
        if s.get("pending"):
            raise ValueError("one active card; reconcile before resuming")
        if s.get("phase") == "paused" and req.get("explicit_resume") is not True:
            raise ValueError("explicit resume required")
        ids = interview_order(catalog, req.get("route"))
        if s.get("phase") == "paused" and s.get("current") not in ids and req.get("revisit") is None:
            raise ValueError("resume the route containing the paused question")
        key = req.get("revisit")
        if key is None and s.get("phase") == "paused" and s.get("current") in ids and s["items"].get(s.get("current"), {}).get("status") in ("confirmed","skipped","withdrawn"):
            key = s["current"]
            req = dict(req, explicit=True)
        if key is not None:
            if req.get("explicit") is not True or key not in ids or s["items"].get(key, {}).get("status") not in ("confirmed","skipped","withdrawn"):
                raise ValueError("explicit known revisit required")
        else:
            key = next_question(ids, s["items"], s.get("current"))
        if key is None:
            return False, s
        s["revision"] += 1
        s["current"] = key
        s["phase"] = "active"
        s["pending"] = {"id":key, "owner_ref":s["owner_ref"], "profile_ref":s["profile_ref"],
                        "request_id":uuid.uuid4().hex,"revision":s["revision"],
                        "card":question_spec(catalog,key)}
        return True, s
    if op not in ("finish","retire"):
        raise ValueError("unknown operation")
    pending = s.get("pending")
    if not is_current(pending,s["owner_ref"],s["profile_ref"],req.get("request_id"),s["revision"]):
        raise ValueError("stale or foreign card")
    key = pending["id"]
    if op == "retire":
        if not text(req.get("retired_evidence")):
            raise ValueError("confirm native card is closed before retiring")
        status, value = "paused", None
    else:
        payload = req.get("result")
        if isinstance(payload,str):
            try:
                payload = json.loads(payload, object_pairs_hook=unique)
            except ValueError:
                payload = None
        card = pending["card"]
        status, value = classify_result(payload, card["question"], multi_select=card.get("multi_select", False), choices=card["choices"])
        if status == "confirmed":
            # Store only bounded, reviewed preference text, not an entire transcript.
            if req.get("confirmed") is not True or not text(req.get("source_ref")) or not valid_preference(value, card.get("multi_select", False)):
                status, value = "paused", None
            else:
                s["items"][key] = {"status":"confirmed","value":value,"source_ref":req["source_ref"]}
        if status == "skipped" and s["items"].get(key, {}).get("status") != "confirmed":
            s["items"][key] = {"status":"skipped","value":None}
    s["pending"] = None
    s["phase"] = "paused" if status == "paused" else "idle"
    s["current"] = key if status == "paused" else None
    s["revision"] += 1
    return True, s

def transact(directory, req, catalog):
    # Caller must authenticate owner/profile and choose an existing owner-private
    # directory outside the repository on a tested local filesystem.
    directory = Path(directory).expanduser().absolute()
    if directory.resolve(strict=True) != directory:
        raise ValueError("symlink in state directory path")
    st = directory.stat()
    if not stat.S_ISDIR(st.st_mode) or st.st_uid != os.getuid() or st.st_mode & 0o077:
        raise ValueError("state directory must be owned and private")
    if not all(text(req.get(k)) for k in ("owner_ref","profile_ref")):
        raise ValueError("owner and profile required")
    fd = os.open(directory / ".lock", os.O_RDWR | os.O_CREAT | os.O_NOFOLLOW, 0o600)
    try:
        private_file(fd)
        fcntl.flock(fd, fcntl.LOCK_EX)
        path = directory / "state.json"
        try:
            rfd = os.open(path, os.O_RDONLY | os.O_NOFOLLOW)
        except FileNotFoundError:
            if req.get("op") != "init" or not text(req.get("consent_ref")) or expiry(req.get("expires_at")) <= now():
                raise ValueError("initialize only with consent and future retention expiry")
            s = {"owner_ref":req["owner_ref"],"profile_ref":req["profile_ref"],
                 "consent_ref":req["consent_ref"],"expires_at":req["expires_at"],
                 "revision":0,"items":{},"current":None,"pending":None,"phase":"idle"}
            write_atomic(directory,s)
            return s
        with os.fdopen(rfd, "r", encoding="utf-8") as stream:
            private_file(stream.fileno())
            s = read_json(stream)
        if (s["owner_ref"],s["profile_ref"]) != (req["owner_ref"],req["profile_ref"]):
            raise ValueError("owner/profile mismatch")
        changed, s = update(s,req,catalog)
        if changed:
            if s is None:
                path.unlink()
                dfd = os.open(directory,os.O_RDONLY | os.O_DIRECTORY)
                try:
                    os.fsync(dfd)
                finally:
                    os.close(dfd)
            else:
                write_atomic(directory,s)
        if s is not None and expiry(s["expires_at"]) <= now():
            # Expired answers are not returned, even for read.
            pending = s.get("pending")
            # Expose only the opaque token needed to retire a verified closed card.
            return {"revision":s["revision"],"expired":True,
                    "pending": {"request_id":pending["request_id"]} if pending else None,
                    "item_ids":list(s["items"])}
        return s
    finally:
        os.close(fd)

def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--dir",type=Path,required=True)
    args = parser.parse_args()
    try:
        req = read_json(sys.stdin)
        catalog = json.loads(CATALOG.read_text(encoding="utf-8"))
        print(json.dumps({"ok":True,"state":transact(args.dir,req,catalog)},ensure_ascii=False))
        return 0
    except (OSError, ValueError, KeyError, TypeError, StopIteration) as exc:
        print(json.dumps({"ok":False,"error":str(exc)},ensure_ascii=False))
        return 1

if __name__ == "__main__":
    raise SystemExit(main())
