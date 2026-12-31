"""Pure helpers for explicit interview mode; no UI, storage, or permissions."""
def next_question(ids, items, current=None):
    """Select only unanswered items; explicit reopen is handled by owner request."""
    if current is not None and current in ids:
        if items.get(current, {}).get("status", "unanswered") == "unanswered":
            return current
    return next((i for i in ids if items.get(i, {}).get("status", "unanswered") == "unanswered"), None)


def valid_preference(value, multi_select=False, skip_label="건너뛰기"):
    if isinstance(value, str):
        return bool(value.strip()) and value.strip() != skip_label and len(value.strip()) <= 1000
    if not multi_select or not isinstance(value, list) or not 1 <= len(value) <= 16:
        return False
    if not all(isinstance(x, str) and x.strip() and x.strip() != skip_label for x in value):
        return False
    clean = [x.strip() for x in value]
    return len(set(clean)) == len(clean) and sum(map(len, clean)) <= 1000


_UNSPECIFIED = object()


def classify_result(result, question, skip_label="건너뛰기", multi_select=False,
                    choices=_UNSPECIFIED, distinct_skip=False):
    """Preserve selected values; reject malformed and mismatched native replies."""
    if not isinstance(result, dict) or result.get("outcome") != "submitted" or result.get("tool_error"):
        return "paused", None
    responses = result.get("responses")
    if not isinstance(responses, list) or len(responses) != 1:
        return "paused", None
    row = responses[0]
    if (not isinstance(row, dict) or not isinstance(question, str)
            or not isinstance(row.get("question"), str)
            or row["question"].strip() != question.strip()):
        return "paused", None
    status, answer = row.get("status"), row.get("user_response")
    if choices is not _UNSPECIFIED and row.get("choices_offered", _UNSPECIFIED) != choices:
        return "paused", None
    if status == "skipped" and answer in (None, ""):
        # Some ACP clients collapse Cancel and Skip into the same blank reply.
        return ("skipped", None) if distinct_skip is True else ("paused", None)
    if status != "answered":
        return "paused", None
    if isinstance(answer, str) and answer.strip() == skip_label:
        return "skipped", None
    if multi_select:
        if not isinstance(answer, list):
            return "paused", None
        if len(answer) == 1 and isinstance(answer[0], str) and answer[0].strip() == skip_label:
            return "skipped", None
        if valid_preference(answer, True, skip_label):
            return "confirmed", [x.strip() for x in answer]
        return "paused", None
    if not isinstance(answer, str) or not valid_preference(answer, False, skip_label):
        return "paused", None
    return "confirmed", answer.strip()


def is_current(pending, owner_ref, profile_ref, request_id, revision):
    """Reject stale/foreign replies before an atomic compare-and-write."""
    return (isinstance(pending, dict) and isinstance(request_id, str) and bool(request_id.strip())
            and type(revision) is int and type(pending.get("revision")) is int
            and all(pending.get(k) == v for k, v in (
                ("owner_ref", owner_ref), ("profile_ref", profile_ref),
                ("request_id", request_id), ("revision", revision))))


def check_active_card(state, catalog):
    """Validate the envelope without rebuilding a previously issued card."""
    pending = state.get("pending")
    if state.get("phase") != "active":
        if pending is not None:
            raise ValueError("pending card outside active phase")
        return
    if (not isinstance(pending, dict)
            or pending.get("id") != state.get("current")
            or pending.get("id") not in interview_order(catalog, "personalization")
            or not is_current(pending, state["owner_ref"], state["profile_ref"],
                              pending.get("request_id"), state["revision"])):
        raise ValueError("active card does not match interview state")


def interview_order(catalog, route):
    """Return the configured stable-ID order; no UI/state changes."""
    spec = catalog["korean_interview"]
    axis_ids = [a["id"] for a in catalog["axes"]]
    topic_ids = [t["id"] for t in spec["topics"]]
    known = axis_ids + topic_ids
    full = spec["personal_order"]
    core = spec["core_order"]
    if (len(set(known)) != len(known) or len(full) != len(known)
            or set(full) != set(known) or not core
            or full[:len(core)] != core or len(set(core)) != len(core)):
        raise ValueError("invalid interview order")
    if route == "personal_core":
        return list(core)
    if route == "personalization":
        return list(full)
    raise ValueError("unknown personalization interview route")


def interview_status(catalog, state, route, summary_only=False):
    """Count each saved decision once. A paused edit can still have a confirmed value."""
    if type(summary_only) is not bool:
        raise ValueError("summary_only must be a boolean")
    check_active_card(state, catalog)
    ids = interview_order(catalog, route)
    groups = {k: [] for k in ("confirmed", "skipped", "withdrawn", "unanswered")}
    for key in ids:
        status = state["items"].get(key, {}).get("status", "unanswered")
        if status not in groups:
            raise ValueError("invalid interview item status")
        groups[status].append(key)
    # Build a projection, never return the stored object, card or evidence.
    current = state.get("current")
    suspended = state.get("resume_after_edit", {}).get("current")
    known = interview_order(catalog, "personalization")
    if any(key is not None and key not in known for key in (current, suspended)):
        raise ValueError("unknown current item")
    if state["phase"] not in ("idle", "active", "paused", "needs_detail"):
        raise ValueError("invalid interview phase")
    report = {"route": route, "total": len(ids), "phase": state["phase"],
              "counts": {k: len(v) for k, v in groups.items()}}
    if not summary_only:
        report.update(items=groups, current=current, suspended=suspended,
                      needs_detail=state.get("needs_detail") is True)
    return report
