# Would export and import get the invoice posted?

Imagine moving 20 invoices from `book-2` to `ledger-3`. The proposed
link calls its operation `post`. An analyst finds a plan that lists
`export`, an `import` that returns a receipt and a `post-invoice` contract.
Would these references justify relying on that link?

Run [the offline example](endpoint.py). In the first row, all five local
rules return true. **The endpoint link is still withheld.** The plan has
no verified connection to either product. A plan listing cannot define the
sender's export behavior. The receiver has no verified mapping from
`post` to either of the two other operations. Even if an import returned
a receipt, posting an entry to the ledger would need separate evidence.

## Replay

Use the [adoption setup](../ADOPTION.md#records-and-replay) with CPython
3.12. The only dependency for the first command is the pinned Engine.
Run from this checkout with a trusted `READER` path. For the other commands
also set `SOFTWARE` and `CAPABILITY` to absolute paths of trusted local
checkouts of the [Software][sw] and [Capability][cap] examples. Check the
revisions in a POSIX shell.

~~~sh
set -eu
test "$(git -C "$READER" rev-parse HEAD)" = a86b40ced8a6c064b47033a14bcfcbd16f16a35f
export PYTHONPATH="$READER"
python -B -m tools.endpoint
test "$(git -C "$SOFTWARE" rev-parse HEAD)" = b918c068c74e23b1a8ec606ae7958106c2d6d4a5
test "$(git -C "$CAPABILITY" rev-parse HEAD)" = 17c1d2504c16b5e6078d8d5a280e96eec5f6b873
python -B -m tools.endpoint --software "$SOFTWARE" --capability "$CAPABILITY"
python -B -m tools.endpoint --software "$SOFTWARE" --capability "$CAPABILITY" --case proposal --json
python -B -m tools.endpoint --software "$SOFTWARE" --capability "$CAPABILITY" --withdraw offered --stale accept-request
python -B -m tools.endpoint --software "$SOFTWARE" --capability "$CAPABILITY" --case combined-faults --json
python -B -m unittest discover -s tests -v
python -B tests/check_endpoint_peers.py "$SOFTWARE" "$CAPABILITY"
~~~

The script reads five fixed files under `fixtures` in these checkouts.
It does not import peer code or initiate any exchange. It checks the
exact file digest before parsing each document. A changed edition, another
operation or even different whitespace produces a digest mismatch. The
JSON report gives the expected file digest and the observed digest for
each readable input within the 64 KiB limit. Available answers include the
Engine's separate canonical identity, request, evidence trace and status.
A stale or withdrawn input here is a local simulation. The reader withholds
its check and still runs every independent check.

## Reading the table

Each row starts again from the same proposal. Each column tests a separate
synthetic question with the inputs in that row. There are no joined
product or operation identities. Shared strings and counts are deliberate
assumptions for the exercise.

| Check | What the proposal asks | Try changing |
| --- | --- | --- |
| [transfer](../fixtures/transfer/knowledge.json) | Do the direction, operation, permission, key assumption and count fit the connector rule? | Reverse the endpoints, lose the identifier or revoke permission. Each change affects this column alone. |
| [offered][offer] | Is the team plan for release 2.1 offered in the north region on day 60? | Day 89 still passes. Day 90 falls outside the half-open window. |
| [plan-support][support] | Is export listed for two seats on that plan and release? | Ask about import instead. The proposed plan fails that check even though the separate request rule accepts import. |
| [accept-request][accept] | Would a permitted import of the batch meet the invoice and receipt requirements? | Remove the receiver's authorization or change the count from 50 to 51. Only the count change also affects transfer. |
| [identify-contract][identify] | Does the revision 3 invoice contract specify the ledger effect and acceptance tests needed for review? | Ask about revision 2. This cannot establish conformance of either product. |

In `combined-faults`, the key fails, the offer has ended, the seat count
is 13 and the receiver lacks authorization. The fifth check reports a
dispute over the contract revision. In the JSON, inspect `local_problems`
and the five independent `checks`. Removing an input changes a local
answer into a held check with explicit reasons. An unavailable check
cannot supply a negative observation.

## Limits

The [endpoint link requirements](../ADOPTION.md#external-scope) call for
both owner bindings at each endpoint. Neither owner supplies qualified
facts here. The Format input also remains open for directional payload
preservation. The transfer question takes a Boolean key assumption and
never inspects the payload. No conclusion about reverse support, actual
loss, recovery, authentication, deployment, runtime or a callable
signature follows. Those questions need the corresponding owner inputs.
The [in-memory exchange](../research/local-exchange.md) is a separate
experiment. The program offers no path to approval, permission or release.

[sw]: https://github.com/software-commons/software-index/tree/b918c068c74e23b1a8ec606ae7958106c2d6d4a5
[cap]: https://github.com/software-commons/capability-index/tree/17c1d2504c16b5e6078d8d5a280e96eec5f6b873
[offer]: https://github.com/software-commons/software-index/blob/b918c068c74e23b1a8ec606ae7958106c2d6d4a5/fixtures/offered/knowledge.json
[support]: https://github.com/software-commons/software-index/blob/b918c068c74e23b1a8ec606ae7958106c2d6d4a5/fixtures/plan-support/knowledge.json
[accept]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/fixtures/accept-request/knowledge.json
[identify]: https://github.com/software-commons/capability-index/blob/17c1d2504c16b5e6078d8d5a280e96eec5f6b873/fixtures/identify-contract/knowledge.json
