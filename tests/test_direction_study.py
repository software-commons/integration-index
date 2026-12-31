"""Replay documentary comparisons. No Spark, Kafka, peers or network."""
import hashlib
import json
import re
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
STUDY = "ii-direction-01"


def read(path):
    return json.loads((ROOT / path).read_bytes())


def claim_path(identifier, revision):
    if (type(revision) is not int or revision != 1
            or not isinstance(identifier, str)
            or not re.fullmatch(r"[a-z][a-z0-9]*(?:-[a-z0-9]+)*", identifier)):
        raise ValueError("invalid study reference")
    return ROOT / "sces/records/claim" / f"{identifier}--{revision}.json"


def registered():
    frame = read(f"registry/coverage/snapshots/{STUDY}.json")
    if (frame["study"] != "II-DIRECTION-01" or len(frame["leads"]) != 4
            or len(set(frame["leads"])) != 4):
        raise ValueError("study mismatch")
    for uid in frame["leads"]:
        if not re.fullmatch("[0-9a-f]{32}", uid):
            raise ValueError("invalid candidate identifier")
        candidate = read(f"registry/candidates/{uid[:2]}/{uid}.json")
        if (candidate["id"] != uid or candidate["study"] != frame["study"]
                or candidate["status"] != "provisional"):
            raise ValueError("candidate mismatch")
        for aspect, ref in candidate["claims"].items():
            claim = claim_path(ref["id"], ref["revision"])
            raw = claim.read_bytes()
            if hashlib.sha256(raw).hexdigest() != ref["sha256"]:
                raise ValueError("claim mismatch")
            data = json.loads(raw)
            scope = data["scope"]
            if (data["subject"] != "lead-" + uid or data["id"] != ref["id"]
                    or type(data["revision"]) is not int or data["revision"] != ref["revision"]
                    or data["category"] != "documented"
                    or scope != dict(candidate["scope"], aspect=aspect)):
                raise ValueError("scope mismatch")
            yield scope["revision"], scope["direction"], aspect, data


class DirectionStudy(unittest.TestCase):
    def test_revision_must_match_the_frozen_study(self):
        name = "spark-kafka-3-5-0-read-key"
        self.assertTrue(claim_path(name, 1).is_file())
        for revision in (2, 0, -1, True, 1.0, "1", None):
            with self.subTest(revision=revision), self.assertRaises(ValueError):
                claim_path(name, revision)
        for other in ("../" + name, name + "--1", "", None):
            with self.subTest(identifier=other), self.assertRaises(ValueError):
                claim_path(other, 1)

    def test_release_and_direction_are_part_of_the_question(self):
        cases = list(registered())
        self.assertEqual(len(cases), 22)
        lookup = {(ed, mode, name): c for ed, mode, name, c in cases}
        self.assertEqual(len(lookup), 22)
        comparison = read("sces/artifacts/direction-review-comparison.json")
        self.assertEqual(len(comparison["sources"]), 4)
        self.assertEqual(sum(s["bindings"] for s in comparison["sources"]), 44)
        self.assertEqual(sum(s["occurrences"] for s in comparison["sources"]), 528)
        self.assertEqual({item["edition"] for item in comparison["checks"]},
                         {"3.5.0", "4.0.0"})
        for item in comparison["checks"]:
            ed = item["edition"]
            for direction, other, method, count in (
                ("read", ["Kafka", "Spark-DataFrame"], "readStream", 5),
                ("write", ["Spark-DataFrame", "Kafka"], "writeStream", 6),
            ):
                rows = [c for release, side, _, c in cases
                        if release == ed and side == direction]
                self.assertEqual(len(rows), count)
                for claim in rows:
                    scope = claim["scope"]
                    self.assertEqual([scope["source"], scope["destination"]], other)
                    self.assertEqual(scope["interface"], method)
                    self.assertEqual(scope["artifact"], item["coordinate"])
            self.assertEqual(lookup[ed, "read", "key"]["value"], "key binary")
            self.assertIn("omission adds null", lookup[ed, "write", "key"]["value"])
            self.assertIn("required", lookup[ed, "write", "value"]["value"])
            self.assertIn("without option", lookup[ed, "write", "topic-column"]["value"])
            self.assertIn("precedence", lookup[ed, "write", "topic-option"]["value"])

    def test_five_shared_names_leave_three_unmatched_and_two_types_different(self):
        comparison = read("sces/artifacts/direction-review-comparison.json")
        for item in comparison["checks"]:
            columns = {}
            for ed, side, aspect, c in registered():
                if ed != item["edition"]:
                    continue
                if aspect in ("key", "value"):
                    types = c["value"].split(" ", 1)[1]
                    columns[side, aspect] = {t for t in ("binary", "string") if t in types}
                if aspect == "position":
                    metadata = dict(x.split() for x in c["value"].split(", "))
                    self.assertEqual(len(metadata), 5)
                if aspect == "headers":
                    self.assertIn("optional", c["value"])
                    self.assertIn("default false", c["value"])
            read_fields = set(metadata) | {"key", "value", "headers"}
            write_fields = {"key", "value", "headers", "topic", "partition"}
            self.assertEqual(len(read_fields), item["source_columns"])
            self.assertEqual(len(write_fields), item["sink_columns"])
            self.assertEqual(sorted(read_fields & write_fields), item["both"])
            self.assertEqual(sorted(read_fields - write_fields), item["source_only_in_list"])
            self.assertEqual(sorted(write_fields - read_fields), item["sink_only_in_list"])
            self.assertEqual([k for k in ("key", "value") if
                              columns["read", k] != columns["write", k]],
                             item["type_alternatives_differ"])

    def test_distinct_topic_rows_can_have_the_same_destination(self):
        # A counterexample to inferring an inverse from the two column lists.
        # These are symbolic names. None here means an omitted input only.
        for edition in ("3.5.0", "4.0.0"):
            write = {a: c["value"] for ed, side, a, c in registered()
                     if ed == edition and side == "write"}
            self.assertEqual(write["topic-option"], "topic option takes precedence")
            self.assertEqual(write["topic-column"], "topic string required without option")
            rows = ("east", "west")
            results = {(row, option): option if option is not None else row
                       for row in (*rows, None) for option in (*rows, "fixed", None)}
            self.assertEqual(sum(v is None for v in results.values()), 1)
            self.assertIsNone(results[None, None])
            self.assertEqual({results[row, None] for row in rows}, set(rows))
            self.assertEqual({results[row, "fixed"] for row in rows}, {"fixed"})
            self.assertEqual(results[None, "fixed"], "fixed")
