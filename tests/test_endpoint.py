"""No peer checkouts are required for the local example tests."""
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

from commons_engine import DataError, Engine, parse
from tools import endpoint


class EndpointTests(unittest.TestCase):
    def test_local_replay(self):
        report = endpoint.replay()
        self.assertEqual(len(report["rows"]), 14)
        self.assertTrue(report["unresolved"])
        rule = Engine(parse((endpoint.ROOT / "fixtures/transfer/knowledge.json").read_bytes()))
        for row in report["rows"]:
            self.assertEqual(row["endpoint_link"], "withheld")
            for name, check in row["checks"].items():
                if name == "transfer":
                    self.assertEqual(check["answer"], rule.run(name, **check["inputs"]))
                else:
                    self.assertIsNone(check["answer"])
                    self.assertEqual(row["local_problems"][name], ["absent"])

    def test_order_key_and_permission(self):
        rows = {r["case"]: r for r in endpoint.replay()["rows"]}
        for label in ("proposal", "batch-limit", "import-denied"):
            self.assertIs(rows[label]["checks"]["transfer"]["answer"]["value"], True)
        for label in ("reverse", "lost-key", "permission-denied", "too-many", "combined-faults"):
            self.assertEqual(rows[label]["local_problems"]["transfer"], ["false"])
        self.assertEqual(rows["disputed"]["local_problems"]["transfer"], ["conflicting"])
        self.assertEqual(rows["disputed"]["checks"]["transfer"]["answer"]["unknown"],
                         [{"id": "conflict", "field": "sender"}])

    def test_withdrawal_and_absence_coexist(self):
        report = endpoint.replay(case="reverse", stale=["transfer", "offered"],
                                 withdrawn=["transfer", "offered"])
        row, = report["rows"]
        self.assertEqual(row["local_problems"]["transfer"], ["stale", "withdrawn"])
        self.assertEqual(row["local_problems"]["offered"], ["stale", "withdrawn", "absent"])
        self.assertTrue(all(r["answer"] is None for r in row["checks"].values()))
        self.assertEqual(row["endpoint_link"], "withheld")

    def test_changed_bytes_not_evaluated(self):
        with tempfile.TemporaryDirectory() as folder, patch.object(endpoint, "parse") as decode:
            path = Path(folder) / "fixtures/transfer/knowledge.json"
            path.parent.mkdir(parents=True)
            raw = (endpoint.ROOT / "fixtures/transfer/knowledge.json").read_bytes()
            changed = raw.replace(b'"0.1.0"', b'"0.2.0"', 1)
            self.assertNotEqual(raw, changed)
            for b in (raw + b" ", changed, b"{"):
                path.write_bytes(b)
                info, reader = endpoint.inspect_file("transfer", Path(folder), (), ())
                self.assertEqual(info["holds"], ["digest mismatch"])
                self.assertIsNone(reader)
            path.write_bytes(b"0" * 65537)
            info, reader = endpoint.inspect_file("transfer", Path(folder), (), ())
            self.assertEqual(info["holds"], ["oversize"])
            self.assertIsNone(reader)
            decode.assert_not_called()

    def test_unsupported_inputs(self):
        with patch.object(endpoint, "VERSION", "1.2.0"):
            with self.assertRaises(DataError):
                endpoint.replay()
        for options in (dict(case="extra"), dict(withdrawn=["plan"]), dict(stale=["import"])):
            with self.assertRaises(DataError):
                endpoint.replay(**options)


if __name__ == "__main__":
    unittest.main()
