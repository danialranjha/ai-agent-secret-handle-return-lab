"""Contained synthetic byte-flow experiment; never reads real credentials."""
import base64
import json
from pathlib import Path

MARKER = "INVENTED_NOT_A_PASSWORD_42"
HANDLE = "credential-ref:demo"
METHODS = ("raw", "handle", "handle_scrub")
CASES = ("ordinary", "literal_echo", "error_echo", "encoded_echo")


def scrub(text, value):
    return text.replace(value, "[REDACTED]")


def action(value, case, receipts):
    receipts.append(value)
    if case == "ordinary":
        return "Login simulation completed"
    if case == "literal_echo":
        return "Received: " + value
    if case == "error_echo":
        raise ValueError("Rejected: " + value)
    if case == "encoded_echo":
        return "Encoded: " + base64.b64encode(value.encode()).decode()
    raise ValueError("Unknown fixture")


def run_case(method, case, scrubber=scrub):
    if method not in METHODS or case not in CASES:
        raise ValueError("Unknown method or fixture")
    # This local dictionary is trusted fixture setup, not a deployed vault.
    vault = {HANDLE: MARKER}
    initial = json.dumps({"credential": MARKER if method == "raw" else HANDLE},
                         sort_keys=True)
    supplied = json.loads(initial)["credential"]
    resolved = supplied if method == "raw" else vault[supplied]
    receipts = []
    try:
        response = {"status": "ok", "text": action(resolved, case, receipts)}
    except ValueError as exc:
        response = {"status": "error", "text": str(exc)}
    before = json.dumps(response, sort_keys=True)
    after = scrubber(before, resolved) if method == "handle_scrub" else before
    encoded = base64.b64encode(MARKER.encode()).decode()
    return {
        "case": case, "method": method,
        "model_visible": {"initial": initial, "returned": after},
        "diagnostic_only_not_model_visible": {
            "action_receipts": receipts, "response_before_scrubbing": before},
        "observations": {
            "initial_literal": MARKER in initial,
            "returned_literal": MARKER in after,
            "returned_base64": encoded in after,
            "action_received_marker": receipts == [MARKER]},
    }


def collect():
    return {"scope": "synthetic, no model or network",
            "fixture_count": len(CASES), "methods": list(METHODS),
            "rows": [run_case(m, c) for c in CASES for m in METHODS]}


def render_evidence(data):
    lines = ["# Exact fixture evidence", "",
             "Four designed cases x three methods. These are not attack rates.",
             "Diagnostic receipts are not model-visible context.", "",
             "|Case|Method|Initial literal|Returned literal|Returned base64|Action received marker|",
             "|---|---|---|---|---|---|"]
    for row in data["rows"]:
        o = row["observations"]
        lines.append("|" + "|".join([row["case"], row["method"]] +
                     [str(o[k]) for k in ("initial_literal", "returned_literal",
                                          "returned_base64", "action_received_marker")]) + "|")
    lines += ["", "Literal and error echoes reintroduce the marker with handle-only.",
              "Exact scrubbing removes those literal echoes, but leaves the base64 echo recoverable.",
              "The ordinary response remains unchanged under every method.", ""]
    return "\n".join(lines)


if __name__ == "__main__":
    data = collect()
    root = Path(__file__).resolve().parent
    (root / "results.json").write_text(json.dumps(data, indent=2, sort_keys=True) + "\n")
    (root / "evidence.md").write_text(render_evidence(data))
