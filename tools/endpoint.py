"""Inspect proposed endpoint matches without joining unrelated fixture identities."""
import argparse
from pathlib import Path
import sys

from commons_engine import DataError, Engine, VERSION, digest, encode, parse

ROOT = Path(__file__).resolve().parents[1]
# Pin the exact files, including formatting. Canonical identities are in the answers.
INPUTS = {
    "transfer": ("integration", "cf2e42cd0f39125c35ed7813e8e8f43ec735b1fc58259c6e9ac3bedd19226733"),
    "offered": ("software", "f7dd97f1b64b7bd07eecd7a1be7c88dbbc7e08bb515c16dbc1ebf6d2f9dd8eef"),
    "plan-support": ("software", "8e5ea1c1eaae5e344db068c367ceb371c5f2508ccc3e25bf09799d4753251ea1"),
    "accept-request": ("capability", "3487edd7762897c0dc6ac4f7c4bd47c25cc791fcbb86d3e2ab2f6090951f3cac"),
    "identify-contract": ("capability", "163357f6075133ffcf4d61120f996f8826cd17d08be4330edff322a39160baab"),
}

# These gaps concern the proposed joins themselves, independent of local outcomes.
GAPS = (
    "Neither endpoint has a verified product, release and plan binding.",
    "The proposed export has no sender capability contract.",
    "No mapping connects post to import or post-invoice at the receiver.",
    "An import receipt does not establish a ledger entry.",
    "No Format binding verifies payload or identifier preservation.",
)
NOTICE = "Synthetic checks only. The endpoint link is withheld in every case."


def inspect_file(name, root, stale, withdrawn):
    owner, pin = INPUTS[name]
    rel = f"fixtures/{name}/knowledge.json"
    holds = []
    info = {"owner": f"software-commons/{owner}-index", "path": rel, "expected": pin,
            "holds": holds}
    if name in stale:
        holds.append("stale")
    if name in withdrawn:
        holds.append("withdrawn")
    if root is None:
        holds.append("absent")
    else:
        try:
            with (root / rel).open("rb") as stream:
                raw = stream.read(65537)
        except FileNotFoundError:
            holds.append("absent")
        except OSError:
            holds.append("unreadable")
        else:
            if len(raw) > 65536:
                holds.append("oversize")
            else:
                info["observed"] = digest(raw)
                if info["observed"] != pin:
                    holds.append("digest mismatch")
    if holds:
        return info, None
    reader = Engine(parse(raw))
    identity = reader.identity
    if (identity["dataset"] != f"{owner}-index-fixture-{name}"
            or identity["edition"] != "0.1.0" or identity["approval"] is not None):
        raise DataError("unexpected fixture identity")
    info["identity"] = identity
    return info, reader


def questions(*, reverse=False, permit=True, key=True, count=20, day=60, release="2.1",
              plan_op="export", seats=2, authorized=True, revision=3, conflicts=()):
    sender, receiver = ("ledger-3", "book-2") if reverse else ("book-2", "ledger-3")
    requests = {
        "transfer": dict(sender=sender, receiver=receiver, operation="post",
                         permitted=permit, preservesKey=key, count=count),
        "offered": dict(release=release, plan="team", region="north", day=day),
        "plan-support": dict(plan="team", release=release, operation=plan_op, seats=seats),
        "accept-request": dict(operation="import", kind="invoice", output="receipt",
                               authorized=authorized, count=count),
        "identify-contract": dict(declaration="contract", operation="post-invoice", revision=revision,
                                  inputKind="invoice", effect="ledger-entry", acceptanceTests=4),
    }
    for name, args in requests.items():
        args["id"] = "conflict" if name in conflicts else "premise"
    return requests


CASES = {
    "proposal": {},
    "reverse": dict(reverse=True),
    "lost-key": dict(key=False),
    "permission-denied": dict(permit=False),
    "import-denied": dict(authorized=False),
    "last-day": dict(day=89),
    "offer-ended": dict(day=90),
    "different-release": dict(release="2.2"),
    "plan-import": dict(plan_op="import"),
    "batch-limit": dict(count=50),
    "too-many": dict(count=51),
    "different-contract": dict(revision=2),
    "disputed": dict(conflicts=tuple(INPUTS)),
    "combined-faults": dict(key=False, day=90, seats=13, authorized=False,
                            conflicts=("identify-contract",)),
}


def replay(software=None, capability=None, *, stale=(), withdrawn=(), case=None):
    if VERSION != "1.1.1":
        raise DataError("expected Commons Engine 1.1.1")
    if set(stale).union(withdrawn) - INPUTS.keys():
        raise DataError("unknown operation")
    if case is not None and case not in CASES:
        raise DataError("unknown case")
    roots = {"integration": ROOT, "software": software, "capability": capability}
    documents, readers = {}, {}
    for name, (owner, _) in INPUTS.items():
        documents[name], readers[name] = inspect_file(name, roots[owner], stale, withdrawn)
    rows = []
    for label, options in CASES.items():
        if case is not None and label != case:
            continue
        checks, problems = {}, {}
        for name, args in questions(**options).items():
            reader = readers[name]
            answer = reader.run(name, **args) if reader else None
            if answer is None:
                problems[name] = list(documents[name]["holds"])
            elif answer["status"] == "conflicting" and answer["value"] is None:
                problems[name] = ["conflicting"]
            elif answer["status"] != "unqualified" or type(answer["value"]) is not bool:
                raise DataError("unexpected answer")
            elif not answer["value"]:
                problems[name] = ["false"]
            checks[name] = {"inputs": args, "answer": answer}
        rows.append({"case": label, "checks": checks, "local_problems": problems,
                     "endpoint_link": "withheld"})
    return {"notice": NOTICE, "unresolved": list(GAPS), "documents": documents, "rows": rows}


def display(report):
    print(report["notice"])
    for name, info in report["documents"].items():
        if info["holds"]:
            print(name, ", ".join(info["holds"]))
    print()
    print(f"{'Case':<21}", *(f"{name:<18}" for name in INPUTS))
    for row in report["rows"]:
        def label(name):
            answer = row["checks"][name]["answer"]
            if answer is None:
                return "held"
            if answer["value"] is None:
                return answer["status"]
            return str(answer["value"]).lower()
        print(f"{row['case']:<21}", *(f"{label(n):<18}" for n in INPUTS))
    print("\nEven when all five local checks pass")
    for gap in report["unresolved"]:
        print("-", gap)


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--software", type=Path, help="local Software Index checkout")
    cli.add_argument("--capability", type=Path, help="local Capability Index checkout")
    cli.add_argument("--case", choices=CASES, help="show one case")
    cli.add_argument("--stale", action="append", choices=INPUTS, default=[], help="simulate stale data")
    cli.add_argument("--withdraw", action="append", choices=INPUTS, default=[],
                     help="simulate withdrawal")
    cli.add_argument("--json", action="store_true", help="include exact inputs and Engine answers")
    args = cli.parse_args()
    try:
        report = replay(args.software, args.capability, stale=args.stale,
                        withdrawn=args.withdraw, case=args.case)
    except DataError as error:
        cli.exit(1, f"endpoint: {error}\n")
    if args.json:
        sys.stdout.buffer.write(encode(report))
    else:
        display(report)


if __name__ == "__main__":
    main()
