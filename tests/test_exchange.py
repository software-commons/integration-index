"""Predictions for II-01. Test the database effects separately from policy."""

from contextlib import closing
import csv
import sqlite3
import unittest

from tools import exchange as lab


EMPTY = {"rows": [], "receipts": []}
PAIR = [["00123", "text", 500, "integer"], ["123", "text", -125, "integer"]]


class ExchangeTests(unittest.TestCase):
    def test_signed_cents_and_quoted_keys(self):
        body = lab.HEADER + b'"00123",-9007199254740991\n123,9007199254740991\n0,0'
        self.assertEqual(list(lab.decode(body)), [
            ("00123", -9007199254740991), ("123", 9007199254740991), ("0", 0)])
        with closing(lab.database()) as db:
            self.assertTrue(lab.send(db, body)["preserved"])

    def test_rejected_inputs(self):
        for text in ("", "-0", "+1", "01", "1.", "3e2", " 1", "9_0", "1,2",
                     "9007199254740992", "-9007199254740992", "6" * 6000):
            with self.subTest(text=text[:20]), self.assertRaises(lab.Rejected):
                list(lab.decode(lab.HEADER + b"123," + text.encode()))
        for body in (b"", lab.HEADER, b"nums,cents\n1,2", lab.HEADER + b'1,"123',
                     lab.HEADER + b"\xff,1", lab.HEADER + b",2", lab.HEADER + b"1a,0",
                     lab.HEADER + b'"1\r\n2",100', lab.HEADER + "２,100".encode()):
            with self.subTest(body=body), self.assertRaises(lab.Rejected):
                list(lab.decode(body))

    def test_field_limit(self):
        current = csv.field_size_limit()
        try:
            csv.field_size_limit(10)
            self.assertEqual(list(lab.decode(lab.HEADER + b"0123456789,1")), [("0123456789", 1)])
            with self.assertRaisesRegex(lab.Rejected, "csv"):
                list(lab.decode(lab.HEADER + b"01234567890,1"))
        finally:
            csv.field_size_limit(current)

    def test_typed_identity(self):
        for numeric in (False, True):
            with closing(lab.database(numeric)) as db:
                first = lab.send(db, lab.SINGLE)
                self.assertEqual(first["status"], "committed")
                self.assertIs(first["preserved"], not numeric)
                expected = [[123, "integer", 500, "integer"]] if numeric else PAIR[:1]
                self.assertEqual(lab.state(db)["rows"], expected)
                self.assertEqual(len(lab.state(db)["receipts"]), 1)

    def test_rollback_after_one_write(self):
        for numeric, body, reason in ((False, lab.SINGLE + b"00123,1", "collision"),
                                      (False, lab.SINGLE + b"7,0.1", "cents"),
                                      (True, lab.PAIR, "collision")):
            with closing(lab.database(numeric)) as db:
                result = lab.send(db, body)
                self.assertEqual(result["status"], reason)
                self.assertEqual(len(result["before_rollback"]["rows"]), 1)
                self.assertEqual(result["before_rollback"]["receipts"], [])
                self.assertEqual(lab.state(db), EMPTY)
                self.assertFalse(db.in_transaction)

    def test_database_permission(self):
        with closing(lab.database()) as db:
            denied = lab.send(db, lab.PAIR, deny=True)
            self.assertEqual(denied["status"], "denied")
            self.assertEqual(denied["before_rollback"], EMPTY)
            self.assertEqual(denied["after"], EMPTY)
            self.assertTrue(lab.send(db, lab.PAIR)["preserved"])

    def test_unexpected_database_errors_surface(self):
        with closing(lab.database()) as db:
            db.execute("DROP TABLE receipt")
            with self.assertRaises(sqlite3.OperationalError):
                lab.send(db, lab.PAIR)
            self.assertFalse(db.in_transaction)
            self.assertEqual(list(db.execute("SELECT * FROM ledger")), [])

    def test_resume_after_interruption(self):
        with closing(lab.database()) as db:
            first = lab.send(db, lab.PAIR, interrupt=True)
            self.assertEqual(first["before_rollback"]["rows"], PAIR[:1])
            self.assertEqual(first["after"], EMPTY)
            retry = lab.retry(db, first)
            self.assertEqual(retry["status"], "committed")
            self.assertEqual(retry["after"]["rows"], PAIR)
            self.assertEqual(len(retry["after"]["receipts"]), 1)

    def test_reply_loss(self):
        self.assertEqual(list(lab.decode(lab.PAIR)), list(lab.decode(lab.PAIR.replace(b"00123", b'"00123"'))))
        trials = lab.observe()["trials"]
        self.assertEqual(len(trials), 18)
        for name in ("before", "first", "last", "expired", "changed-key", "changed-value",
                     "changed-quotes", "disabled", "withdrawn", "conflict"):
            with self.subTest(name=name):
                first = trials[name]["first"]
                retry = trials[name]["retry"]
                self.assertEqual(first["status"], "lost-reply")
                self.assertEqual(first["after"]["rows"], PAIR)
                self.assertEqual(len(first["after"]["receipts"]), 1)
                self.assertEqual(retry["after"], first["after"])
                self.assertEqual(retry["status"], "receipt" if name in ("first", "last") else "withheld")
                status = {"withdrawn": "unresolved", "conflict": "conflicting"}.get(name, "unqualified")
                self.assertEqual(retry["rule_status"], status)
                expected = name in ("first", "last", "disabled")
                self.assertIs(retry["eligible"], expected if status == "unqualified" else None)

    def test_missing_or_changed_receipt_never_triggers_blind_write(self):
        for sql in ("DELETE FROM receipt", "UPDATE receipt SET payload=x'00'",
                    "DELETE FROM ledger", "UPDATE ledger SET cents=-1"):
            with closing(lab.database()) as db:
                first = lab.send(db, lab.PAIR, lose_reply=True)
                db.execute(sql)
                before = lab.state(db)
                retry = lab.retry(db, first)
                self.assertEqual(retry["status"], "unresolved")
                self.assertEqual(retry["after"], before)

    def test_retry_is_bound_to_the_interrupted_request(self):
        for original in (lab.PAIR.replace(b"500", b"501"), lab.PAIR.replace(b"123", b"124"),
                         lab.PAIR.replace(b"-125", b"-126"), lab.PAIR.replace(b"00123", b'"00123"')):
            with closing(lab.database()) as db:
                first = lab.send(db, original, interrupt=True)
                refused = lab.retry(db, first)
                self.assertIs(refused["inputs"]["sameBody"], False)
                self.assertEqual(refused["status"], "withheld")
                self.assertEqual(lab.state(db), EMPTY)
                retried = lab.retry(db, first, body=original)
                self.assertEqual(retried["status"], "committed")
                self.assertTrue(retried["attempt"]["preserved"])
                self.assertEqual(retried["attempt"]["request"], first["request"])

    def test_invalid_switch_or_payload_cannot_reenable_writes(self):
        with closing(lab.database()) as db:
            first = lab.send(db, lab.PAIR, interrupt=True)
            for options in ({"enabled": "false"}, {"enabled": 1}, {"enabled": None},
                            {"key": None}, {"body": bytearray(lab.PAIR)}):
                with self.assertRaises(TypeError):
                    lab.retry(db, first, **options)
                self.assertEqual(lab.state(db), EMPTY)
            self.assertEqual(lab.retry(db, first, enabled=False)["status"], "withheld")
            self.assertEqual(lab.state(db), EMPTY)

    def test_effective_policy(self):
        trials = lab.observe()["trials"]
        normal = trials["first"]["retry"]["policy"]
        changed = trials["withdrawn"]["retry"]["policy"]
        self.assertNotEqual(normal["identity"]["sha256"], changed["identity"]["sha256"])
        self.assertEqual(normal["operation_sha256"], changed["operation_sha256"])
        self.assertTrue(changed["explanation"])
        self.assertEqual(changed["trace"][0]["evidence"]["premise"]["status"], "withdrawn")
        self.assertIsNone(changed["identity"]["approval"])
