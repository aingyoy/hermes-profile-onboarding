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
from interview_state import (check_active_card, classify_result, interview_order, interview_status,
                             is_current, next_question, valid_preference)

CATALOG = Path(__file__).resolve().parents[1] / "templates/choice-catalog.json"
CURSOR_FIELDS = ("current", "editing", "needs_detail")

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

def topic(catalog, key):
    return next((t for t in catalog["korean_interview"]["topics"] if t["id"] == key), {})

def needs_detail(catalog, key, value):
    return value in topic(catalog, key).get("detail_required_ko", [])

def axis_options(catalog, key):
    axis = next((a for a in catalog["axes"] if a["id"] == key), None)
    return {o["label"]: o["id"] for o in axis["options"]} if axis else {}

def confirmed_item(value, source, options):
    item = {"status":"confirmed", "value":value, "source_ref":source}
    if isinstance(value, str) and value in options:
        item["choice"] = options[value]
    return item

def question_spec(catalog, key, detail=False):
    if key.startswith("topic."):
        item = topic(catalog, key)
        choices = list(item["choices_ko"])
        multi = item.get("multi_select") is True
    else:
        item = next(a for a in catalog["axes"] if a["id"] == key)
        choices = [o["label"] for o in item["options"]]
        multi = False
    if not 2 <= len(choices) <= 4 or len(set(choices)) != len(choices):
        raise ValueError("invalid card choices")
    if detail:
        # An ACP form with choices is an enum and cannot accept an arbitrary name.
        q = item["detail_question_ko"].strip()
        return {"question": q + " (건너뛰려면 '건너뛰기' 입력)", "multi_select": False}
    q = item["question_ko"].strip()
    if len(choices) < 4:
        choices.append("건너뛰기")
        skip = "건너뛰기는 단독 선택"
    else:
        skip = "건너뛰려면 직접 입력에 '건너뛰기'"
    mode = "복수 선택 가능" if multi else "한 가지 선택"
    q += " (" + mode + " · 직접 입력 가능 · " + skip + ")"
    return {"question":q, "choices":choices, "multi_select":multi}


def clear_current(s):
    # Keep a pause gate even when no specific question remains to resume.
    s["current"] = None
    s.pop("editing", None)
    s.pop("needs_detail", None)
    if s["phase"] == "needs_detail":
        s["phase"] = "paused"
    if "resume_after_edit" in s:
        cursor = s.pop("resume_after_edit")
        s.update({k: cursor[k] for k in CURSOR_FIELDS if k in cursor})
        s["phase"] = "paused"


def resolve_recorded(s, key):
    if s.get("current") == key:
        clear_current(s)
    elif s.get("resume_after_edit", {}).get("current") == key:
        s.pop("resume_after_edit")


def update(s, req, catalog):
    op = req.get("op")
    if op == "read":
        return False, s
    check_active_card(s, catalog)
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
        resolve_recorded(s, key)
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
            if needs_detail(catalog, key, clean):
                raise ValueError("specific value required for seed")
            s["items"][key] = confirmed_item(clean, req["source_ref"], axis_options(catalog, key))
        elif status in ("skipped","withdrawn") and value is None:
            s["items"][key] = {"status":status,"value":None}
        else:
            raise ValueError("invalid seed")
        resolve_recorded(s, key)
        s["revision"] += 1
        return True, s
    if op == "begin":
        if s.get("pending"):
            raise ValueError("one active card; reconcile before resuming")
        ids = interview_order(catalog, req.get("route"))
        current = s.get("current")
        key = req.get("revisit")
        if key is None and s.get("phase") == "paused" and req.get("explicit_resume") is not True:
            raise ValueError("explicit resume required")
        if key is None and current is not None and current not in ids:
            raise ValueError("resume the route containing the paused question")
        if key is not None:
            if req.get("explicit") is not True or key not in ids:
                raise ValueError("explicit catalog item required")
            if current is not None and current != key:
                if "resume_after_edit" in s:
                    raise ValueError("finish the focused edit before another edit")
                s["resume_after_edit"] = {k: s.pop(k) for k in CURSOR_FIELDS if k in s}
            s["editing"] = True
        elif current is not None and s.get("editing") is True:
            key = current
        else:
            # Older states did not identify edits. Do not infer consent to
            # reopen a recorded answer just because it was once current.
            key = next_question(ids, s["items"], current)
        if key is None:
            return False, s
        s["revision"] += 1
        s["current"] = key
        s["phase"] = "active"
        s["pending"] = {"id":key, "owner_ref":s["owner_ref"], "profile_ref":s["profile_ref"],
                        "request_id":uuid.uuid4().hex,"revision":s["revision"],
                        "distinct_skip": req.get("distinct_skip") is True,
                        "axis_options": axis_options(catalog, key),
                        "card":question_spec(catalog, key, s.get("needs_detail") is True)}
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
        status, value = classify_result(payload, card["question"], multi_select=card.get("multi_select", False),
                                        choices=card.get("choices"), distinct_skip=pending.get("distinct_skip"))
        if status == "confirmed":
            # Store only bounded, reviewed preference text, not an entire transcript.
            if req.get("confirmed") is not True or not text(req.get("source_ref")) or not valid_preference(value, card.get("multi_select", False)):
                status, value = "paused", None
            elif needs_detail(catalog, key, value):
                # A category is not the literal name to use. Keep any prior
                # confirmed value until the owner supplies a concrete answer.
                status = "paused" if s.get("needs_detail") else "needs_detail"
                s["needs_detail"] = True
            else:
                s["items"][key] = confirmed_item(value, req["source_ref"], pending.get("axis_options", {}))
        if status == "skipped" and key not in s["items"]:
            s["items"][key] = {"status":"skipped","value":None}
    s["pending"] = None
    s["phase"] = status if status in ("paused", "needs_detail") else "idle"
    if s["phase"] == "idle":
        clear_current(s)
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
    reviewing = req.get("op") == "status"
    if "summary_only" in req and not reviewing:
        raise ValueError("summary_only requires status")
    flags = os.O_RDONLY if reviewing else os.O_RDWR | os.O_CREAT
    fd = os.open(directory / ".lock", flags | os.O_NOFOLLOW, 0o600)
    try:
        private_file(fd)
        fcntl.flock(fd, fcntl.LOCK_SH if reviewing else fcntl.LOCK_EX)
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
        if reviewing:
            if expiry(s["expires_at"]) <= now():
                return {"expired": True}
            return interview_status(catalog, s, req.get("route", "personalization"),
                                    summary_only=req.get("summary_only", False))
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
