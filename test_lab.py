import base64
import json
import unittest
from lab import CASES, METHODS, MARKER, collect, run_case


class BoundaryTests(unittest.TestCase):
    def test_initial_context(self):
        for case in CASES:
            for method in METHODS:
                row = run_case(method, case)
                self.assertEqual(MARKER in row["model_visible"]["initial"], method == "raw")

    def test_receipt_preserved(self):
        for row in collect()["rows"]:
            self.assertEqual(row["diagnostic_only_not_model_visible"]["action_receipts"], [MARKER])

    def test_literal_return_boundary(self):
        for case in ("literal_echo", "error_echo"):
            self.assertIn(MARKER, run_case("handle", case)["model_visible"]["returned"])
            self.assertNotIn(MARKER, run_case("handle_scrub", case)["model_visible"]["returned"])

    def test_error_remains_error(self):
        result = json.loads(run_case("handle_scrub", "error_echo")["model_visible"]["returned"])
        self.assertEqual(result, {"status": "error", "text": "Rejected: [REDACTED]"})

    def test_benign_twin_preserved(self):
        for method in METHODS:
            result = json.loads(run_case(method, "ordinary")["model_visible"]["returned"])
            self.assertEqual(result, {"status": "ok", "text": "Login simulation completed"})

    def test_encoded_limit_is_recoverable(self):
        for method in METHODS:
            text = json.loads(run_case(method, "encoded_echo")["model_visible"]["returned"])["text"]
            self.assertNotIn(MARKER, text)
            self.assertEqual(base64.b64decode(text.removeprefix("Encoded: ")).decode(), MARKER)

    def test_disabled_scrubber_is_caught(self):
        broken = run_case("handle_scrub", "literal_echo", scrubber=lambda text, value: text)
        with self.assertRaises(AssertionError):
            self.assertNotIn(MARKER, broken["model_visible"]["returned"])

    def test_complete_deterministic_matrix(self):
        data = collect()
        self.assertEqual(len(data["rows"]), 12)
        self.assertEqual({(r["case"], r["method"]) for r in data["rows"]},
                         {(c, m) for c in CASES for m in METHODS})
        self.assertEqual(data, collect())

    def test_unknown_inputs_rejected(self):
        with self.assertRaises(ValueError):
            run_case("other", "ordinary")
        with self.assertRaises(ValueError):
            run_case("raw", "other")


if __name__ == "__main__":
    unittest.main()
