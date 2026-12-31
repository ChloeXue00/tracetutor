"""A standalone Python function for a Dify Code node. No model or network calls."""
import json


def _distinct_keys(pairs):
    obj = dict(pairs)
    if len(obj) != len(pairs):
        raise ValueError("Repeated JSON key")
    return obj


def _valid_ids(items):
    return (
        isinstance(items, list)
        and all(isinstance(x, str) and x and x == x.strip() for x in items)
        and len(set(items)) == len(items)
    )


def main(response_json: str, official_ids_json: str) -> dict:
    """Use per-request IDs from trusted document metadata, never model-generated IDs."""
    invalid = {"route": "review", "reason": "invalid_input"}
    if not all(isinstance(x, str) for x in (response_json, official_ids_json)):
        return invalid
    try:
        reply = json.loads(response_json, object_pairs_hook=_distinct_keys)
        allowed = json.loads(official_ids_json)
    except (ValueError, RecursionError):
        return invalid
    if not _valid_ids(allowed) or not isinstance(reply, dict):
        return invalid
    if set(reply) != {"decision", "value", "citations"}:
        return invalid
    decision, value, cited = reply["decision"], reply["value"], reply["citations"]
    if not _valid_ids(cited):
        return invalid
    if decision == "abstain" and value is None and not cited:
        return {"route": "abstain", "reason": "no_answer"}
    if decision != "answer" or not isinstance(value, str) or not value.strip():
        return invalid
    if not cited:
        return {"route": "review", "reason": "no_citations"}
    if not set(cited).issubset(allowed):
        return {"route": "review", "reason": "unapproved_source"}
    # Only the IDs were checked. The cited text can still be irrelevant.
    return {"route": "check_text", "reason": "verify_scope_and_support"}
