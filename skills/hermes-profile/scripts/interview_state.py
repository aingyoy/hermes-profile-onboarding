"""Pure helpers for explicit interview mode; no UI, storage, or permissions."""
def next_question(ids, items, current=None):
    """Select only unanswered items; explicit reopen is handled by owner request."""
    if current is not None and current in ids:
        if items.get(current, {}).get("status", "unanswered") == "unanswered":
            return current
    return next((i for i in ids if items.get(i, {}).get("status", "unanswered") == "unanswered"), None)


def classify_result(result, question, skip_label="건너뛰기"):
    """Single-select only; return (confirmed/skipped/paused, answer). Lists pause."""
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
    if status == "skipped" and answer in (None, ""):
        return "skipped", None
    if status != "answered" or not isinstance(answer, str) or not answer.strip():
        return "paused", None
    if answer.strip() == skip_label:
        return "skipped", None
    return "confirmed", answer.strip()


def is_current(pending, owner_ref, profile_ref, request_id, revision):
    """Reject stale/foreign replies before an atomic compare-and-write."""
    return (isinstance(pending, dict) and isinstance(request_id, str) and bool(request_id)
            and type(revision) is int and all(pending.get(k) == v for k, v in (
                ("owner_ref", owner_ref), ("profile_ref", profile_ref),
                ("request_id", request_id), ("revision", revision))))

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
