"""Local CSV → SQLite experiment. Run with python -B -m tools.exchange."""

import argparse
import _csv
import _sqlite3
import csv
from contextlib import closing
from hashlib import sha256
import io
import json
from pathlib import Path
import platform
import re
import sqlite3
import sys

from commons_engine import Engine, VERSION, parse


RULE = Path(__file__).resolve().parents[1] / "fixtures/retry/knowledge.json"
HEADER = b"id,usd_cents\r\n"
SINGLE = HEADER + b"00123,500\r\n"
PAIR = SINGLE + b"123,-125\r\n"
LIMIT = 2**53 - 1
KEY = "batch-1"


class Rejected(Exception):
    """An expected trial outcome. Other failures stop the experiment."""


def decode(payload):
    """Stream rows so an error can occur after a successful write."""
    reader = csv.reader(io.TextIOWrapper(io.BytesIO(payload), encoding="utf-8", newline=""),
                        delimiter=",", quotechar='"', doublequote=True, strict=True)
    try:
        if next(reader, None) != ["id", "usd_cents"]:
            raise Rejected("header")
        empty = True
        for row in reader:
            if len(row) != 2 or not re.fullmatch("[0-9]+", row[0]):
                raise Rejected("row")
            if not re.fullmatch("0|-?[1-9][0-9]{0,15}", row[1]) or abs(int(row[1])) > LIMIT:
                raise Rejected("cents")
            empty = False
            yield row[0], int(row[1])
        if empty:
            raise Rejected("empty")
    except UnicodeDecodeError as exc:
        raise Rejected("encoding") from exc
    except csv.Error as exc:
        raise Rejected("csv") from exc


def database(numeric=False):
    db = sqlite3.connect(":memory:", isolation_level=None, cached_statements=0)
    affinity = "NUMERIC" if numeric else "TEXT"
    db.execute(f"""CREATE TABLE ledger (
        id {affinity} COLLATE BINARY NOT NULL PRIMARY KEY, cents INTEGER NOT NULL)""")
    db.execute("CREATE TABLE receipt (request TEXT PRIMARY KEY NOT NULL, payload BLOB NOT NULL)")
    return db


def state(db):
    rows = db.execute("SELECT id, typeof(id), cents, typeof(cents) FROM ledger ORDER BY rowid")
    receipts = db.execute("SELECT request, payload FROM receipt ORDER BY request")
    return {"rows": [list(r) for r in rows],
            "receipts": [[key, sha256(body).hexdigest()] for key, body in receipts]}


def send(db, body, *, deny=False, interrupt=False, lose_reply=False):
    """Attempt one batch. Control switches are for local fault injection only."""
    if type(body) is not bytes or any(type(x) is not bool for x in (deny, interrupt, lose_reply)):
        raise TypeError("Use bytes and Boolean fault controls")
    request = {"key": KEY, "body_hex": body.hex()}
    written = []
    denied = []

    def authorize(action, table, column, schema, origin):
        if action == sqlite3.SQLITE_INSERT and table == "ledger":
            denied.append(table)
            return sqlite3.SQLITE_DENY
        return sqlite3.SQLITE_OK

    db.execute("BEGIN")
    try:
        if deny:
            db.set_authorizer(authorize)
        for name, amount in decode(body):
            try:
                db.execute("INSERT INTO ledger VALUES (?, ?)", (name, amount))
            except sqlite3.IntegrityError as exc:
                if exc.sqlite_errorcode != sqlite3.SQLITE_CONSTRAINT_PRIMARYKEY:
                    raise
                raise Rejected("collision") from exc
            except sqlite3.DatabaseError as exc:
                if not denied or exc.sqlite_errorcode != sqlite3.SQLITE_AUTH:
                    raise
                raise Rejected("denied") from exc
            written.append([name, amount])
            if interrupt:
                raise Rejected("interrupted")
        db.execute("INSERT INTO receipt VALUES (?, ?)", (KEY, body))
        db.execute("COMMIT")
    except Rejected as exc:
        before = state(db)
        db.execute("ROLLBACK")
        return {"request": request, "status": str(exc), "before_rollback": before, "after": state(db)}
    finally:
        if db.in_transaction:
            db.execute("ROLLBACK")
        if deny:
            db.set_authorizer(None)

    after = state(db)
    expected = [[name, "text", amount, "integer"] for name, amount in written]
    return {"request": request, "status": "lost-reply" if lose_reply else "committed",
            "preserved": after["rows"] == expected, "after": after}


def retry(db, prior, *, age=0, key=KEY, body=PAIR, enabled=True, premise="premise"):
    """Use the in-process observation returned by send in this single-batch trial."""
    if type(enabled) is not bool or type(key) is not str or type(body) is not bytes:
        raise TypeError("Expected a Boolean sender switch, a text key and bytes")
    original = prior["request"]
    if original["key"] != KEY:
        raise ValueError("Unexpected original request key")
    rule = parse(RULE.read_bytes())
    identity = "premise"
    if premise == "withdrawn":
        rule["evidence"]["premise"]["status"] = "withdrawn"
    elif premise == "conflict":
        identity = "conflict"
    elif premise != "premise":
        raise ValueError("unrecognized premise")
    inputs = dict(id=identity, link="post-v1", sameKey=key == original["key"],
                  sameBody=body.hex() == original["body_hex"], age=age)
    answer = Engine(rule).run("retry", **inputs)
    result = {"inputs": inputs, "rule_status": answer["status"], "eligible": answer["value"],
              "request_sha256": sha256(body).hexdigest(), "enabled": enabled,
              "policy": answer, "premise": premise}
    if answer["value"] is not True or not enabled:
        result["status"] = "withheld"
    else:
        receipt = db.execute("SELECT payload FROM receipt WHERE request = ?", (key,)).fetchone()
        current = state(db)
        if current != prior["after"]:
            result["status"] = "unresolved"
        elif receipt == (body,) and prior["status"] == "lost-reply":
            result["status"] = "receipt"
        elif prior["status"] == "interrupted" and not current["rows"] and not current["receipts"]:
            result["attempt"] = send(db, body)
            result["status"] = result["attempt"]["status"]
        else:
            result["status"] = "unresolved"
    return {**result, "after": state(db)}


def scenarios():
    for scheme, numeric in (("text", False), ("numeric", True)):
        for size, payload in (("single", SINGLE), ("pair", PAIR)):
            with closing(database(numeric)) as db:
                yield f"{scheme}-{size}", payload, send(db, payload), None

    for name, body, deny in (("duplicate", SINGLE + b"00123,-125\r\n", False),
                             ("malformed", SINGLE + b"123,1.25\r\n", False),
                             ("denied", PAIR, True)):
        with closing(database()) as db:
            yield name, body, send(db, body, deny=deny), None

    for label, options in (
        ("interrupted", {}), ("before", {"age": -1}), ("first", {"age": 0}),
        ("last", {"age": 119}), ("expired", {"age": 120}), ("disabled", {"enabled": False}),
        ("changed-key", {"key": "batch-2"}), ("changed-value", {"body": PAIR.replace(b"500", b"501")}),
        ("changed-quotes", {"body": PAIR.replace(b"00123", b'"00123"')}),
        ("withdrawn", {"premise": "withdrawn"}), ("conflict", {"premise": "conflict"}),
    ):
        with closing(database()) as db:
            stop = label == "interrupted"
            first = send(db, PAIR, interrupt=stop, lose_reply=not stop)
            yield label, PAIR, first, retry(db, first, **options)


def observe():
    if VERSION != "1.1.1":
        raise RuntimeError("Use the reader pinned by this experiment")
    limit = csv.field_size_limit()
    if limit < 10:
        raise RuntimeError("Field limit too small for the experiment")
    with closing(database()) as db:
        source_id = db.execute("SELECT sqlite_source_id()").fetchone()[0]
        options = sorted(row[0] for row in db.execute("PRAGMA compile_options"))
    trials = {name: {"sha256": sha256(payload).hexdigest(), "first": first, "retry": replay}
              for name, payload, first, replay in scenarios()}
    paths = {"adapter": __file__, "python": sys.executable, "csv": csv.__file__,
             "_csv": getattr(_csv, "__file__", None), "_sqlite3": getattr(_sqlite3, "__file__", None)}
    return {
        "scope": "II-01 local rehearsal only",
        "reverse": "untested",
        "runtime": {"python": sys.version, "implementation": platform.python_implementation(),
                    "system": platform.system(), "os_build": platform.version(),
                    "machine": platform.machine(), "csv_limit": limit,
                    "csv_limit_after": csv.field_size_limit(), "sqlite": sqlite3.sqlite_version,
                    "sqlite_source_id": source_id, "compile_options": options, "engine": VERSION,
                    "sha256": {k: sha256(Path(p).read_bytes()).hexdigest() if p else None
                               for k, p in paths.items()}},
        "rule_sha256": sha256(RULE.read_bytes()).hexdigest(),
        "trials": trials,
    }


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--json", action="store_true", help="include typed rows, receipts and runtime")
    if parser.parse_args().json:
        print(json.dumps(observe(), sort_keys=True, indent=2))
        return
    report = observe()
    print(report["scope"], "| Reverse exchange untested")
    print(f"{'Trial':<19} {'First attempt':<16} {'Preserved':<11} Retry")
    for name, trial in report["trials"].items():
        first, repeat = trial["first"], trial["retry"]
        follow = "-" if repeat is None else repeat["status"] + " (" + repeat["rule_status"] + ")"
        kept = {True: "yes", False: "no", None: "-"}[first.get("preserved")]
        print(f"{name:<19} {first['status']:<16} {kept:<11} {follow}")


if __name__ == "__main__":
    main()
