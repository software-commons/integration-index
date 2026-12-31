"""Run explicitly with Software Index and Capability Index paths."""
import argparse
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

from commons_engine import Engine, encode, parse

ROOT = Path(__file__).resolve().parents[1]
TRANSFER = "transfer"
OFFER = "offered"
SUPPORT = "plan-support"
ACCEPT = "accept-request"
CONTRACT = "identify-contract"
NAMES = (TRANSFER, OFFER, SUPPORT, ACCEPT, CONTRACT)


def replay(*args):
    flags = ["-I"] if sys.flags.isolated else []
    raw = subprocess.check_output([sys.executable, *flags, "-B", ROOT / "tools/endpoint.py",
                                   "--json", *args], cwd=ROOT, timeout=60)
    return parse(raw)


class EndpointPeerChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.peers = ("--software", args.software, "--capability", args.capability)
        cls.baseline = replay(*cls.peers)
        cls.rows = {r["case"]: r for r in cls.baseline["rows"]}

    def test_all_engine_calls(self):
        self.assertEqual(len(self.rows), 14)
        self.assertTrue(self.baseline["unresolved"])
        for name, root in zip(NAMES, [ROOT, args.software, args.software,
                                      args.capability, args.capability], strict=True):
            reader = Engine(parse((root / "fixtures" / name / "knowledge.json").read_bytes()))
            info = self.baseline["documents"][name]
            self.assertEqual(info["identity"], reader.identity)
            self.assertEqual(info["holds"], [])
            for row in self.rows.values():
                check = row["checks"][name]
                self.assertEqual(encode(check["answer"]), encode(reader.run(name, **check["inputs"])))
                self.assertIsNone(check["answer"]["identity"]["approval"])
                self.assertTrue(check["answer"]["trace"])
                self.assertEqual(row["endpoint_link"], "withheld")

    def test_every_obstacle(self):
        rejected = {
            "proposal": [], "reverse": [TRANSFER], "lost-key": [TRANSFER],
            "permission-denied": [TRANSFER], "import-denied": [ACCEPT], "last-day": [],
            "offer-ended": [OFFER], "different-release": [OFFER, SUPPORT],
            "plan-import": [SUPPORT], "batch-limit": [], "too-many": [TRANSFER, ACCEPT],
            "different-contract": [CONTRACT],
        }
        for name, ops in rejected.items():
            self.assertEqual(self.rows[name]["local_problems"], {op: ["false"] for op in ops})
        self.assertEqual(self.rows["disputed"]["local_problems"],
                         {op: ["conflicting"] for op in NAMES})
        mixed = {op: ["false"] for op in NAMES}
        mixed[CONTRACT] = ["conflicting"]
        self.assertEqual(self.rows["combined-faults"]["local_problems"], mixed)

    def check_loss(self, report, holds):
        self.assertEqual(len(report["rows"]), 14)
        for row in report["rows"]:
            self.assertEqual(row["endpoint_link"], "withheld")
            before = self.rows[row["case"]]
            for name in NAMES:
                if name in holds:
                    self.assertIsNone(row["checks"][name]["answer"])
                    self.assertEqual(row["local_problems"][name], holds[name])
                else:
                    self.assertEqual(row["checks"][name], before["checks"][name])
                    self.assertEqual(row["local_problems"].get(name),
                                     before["local_problems"].get(name))

    def test_missing_stale_and_withdrawn(self):
        self.check_loss(replay(*self.peers[:2]), {ACCEPT: ["absent"], CONTRACT: ["absent"]})
        self.check_loss(replay(*self.peers[2:]), {OFFER: ["absent"], SUPPORT: ["absent"]})
        for name in NAMES:
            self.check_loss(replay(*self.peers, "--withdraw", name), {name: ["withdrawn"]})
            self.check_loss(replay(*self.peers, "--stale", name), {name: ["stale"]})

    def test_altered_edition_and_wrong_operation(self):
        for flag, root, first, other in (("--software", args.software, OFFER, SUPPORT),
                                         ("--capability", args.capability, ACCEPT, CONTRACT)):
            raw = (root / "fixtures" / first / "knowledge.json").read_bytes()
            changed = raw.replace(b'"0.1.0"', b'"0.2.0"', 1)
            self.assertNotEqual(raw, changed)
            with tempfile.TemporaryDirectory() as folder:
                for name, data in ((first, changed), (other, raw)):
                    path = Path(folder) / "fixtures" / name / "knowledge.json"
                    path.parent.mkdir(parents=True)
                    path.write_bytes(data)
                options = list(self.peers)
                options[options.index(flag) + 1] = folder
                self.check_loss(replay(*options), {first: ["digest mismatch"],
                                                   other: ["digest mismatch"]})


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("software", type=Path)
    cli.add_argument("capability", type=Path)
    args = cli.parse_args()
    args.software = args.software.resolve()
    args.capability = args.capability.resolve()
    unittest.main(argv=[sys.argv[0]])
