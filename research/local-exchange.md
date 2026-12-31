# Can a local write lose an identifier?

Study II-01 · Prospective method only · 31 December 2026 UTC

Compare a CSV reader and a SQLite writer in the same process. Ask whether
a completed insert is enough to recover the exact identifiers and amounts.
Then distinguish a rejected write from a write whose reply was lost.
The input is constructed. No assertion about a commercial connector,
service guarantee or peer edition follows.

## Frame fixed before execution

The source is the executing CPython CSV module with UTF-8 input, a comma,
double quotes with doubling, strict reader mode, no newline translation
and a recorded field limit. The payload itself is not an endpoint.
The destination is the loaded SQLite library through that interpreter's
sqlite3 module, in a fresh private in-memory database. The adapter is
this repository's local experiment at the tested Git tree. Use a single
writer. Record the exact interpreter, platform, reader and library
identities, input and rule digests, trial results and full command for
each run. Compare each implementation separately.

Require the exact parsed header `id,usd_cents`, followed by at least one row.
Quotes and either CRLF or LF line endings can give the same parsed values.
Keep distinct ASCII decimal identifiers as text, including leading zeros.
Use signed whole US cents within minus to plus 9,007,199,254,740,991,
matching `0|-?[1-9][0-9]{0,15}` in full, with no leading zeros,
leading plus sign, negative zero, fractional part or unit conversion.
Compare every recovered identifier, storage type and amount. Read in
insertion order. A count or a sum cannot prove identity.

| Question | Trial and expected observation |
| --- | --- |
| Is this path bidirectional? | Read back local rows as evidence. Do not attempt a reverse exchange. Leave reverse support untested. |
| Do both schemes preserve keys? | Compare text with numeric affinity on one zero-padded ID, then on the pair 00123 and 123. Predict silent identity loss for numeric storage, then collision on the second insert. |
| Is a failed batch atomic? | Duplicate the second key, reject a later malformed row and inject a stop after one insert. Expect a visible intermediate write and zero rows and receipts after rollback. |
| Do permissions matter? | Deny a write through the database authorizer. Distinguish refusal from malformed input. After commit, test a disabled sender separately from destination permissions. |
| Did a lost response imply failure? | Commit, simulate a dropped response and inspect the committed state on the same connection. Expect a matching retry to recover the existing receipt without another write. |
| Do keys and bytes matter? | Change the key, the amount or just the quoting. Keep semantic equality separate from byte equality. Deny all three as replays of the first request. |
| When is a retry eligible? | Check ages −1, 0, 119 and 120 in synthetic steps. Use the existing [retry rule](../fixtures/retry/knowledge.json). Withhold replay on missing or conflicting evidence. |
| Can a rejected transfer recover? | Retry the unchanged request after the injected stop is removed. Compare final state with a first successful transfer. |

Use a separate fresh database per scenario. Inspect intermediate state
before rollback and effects and receipts after each attempt. Keep unexpected
database errors visible. Distinguish missing dependencies and infrastructure
failure from a controlled refusal. A CSV error can also reflect the process
field limit. Restrict the numeric comparison to the two stipulated identifiers.
Neither reboot durability nor concurrent access is tested.
Use only the original in-process observation in the same trial. Its key
and complete input bytes bind the retry. Never load such a record from a
caller or log private data. The lab records invented values in hexadecimal
for exact comparison. The sender switch must be Boolean. A receipt only
acknowledges the earlier transaction. Withhold recovery on observed state
drift. Neither the observation nor the receipt authenticates a writer.
The outer rule digest identifies the source file. For each replay the
`policy` result carries its own effective document identity, trace and
explanation, including any in-memory withdrawal.
Preserve all failures. Test parse boundaries,
limits, duplicate identities, type errors and withdrawn premises separately.

## Evidence and review

The [adoption](../ADOPTION.md) binds SCES-1.0 at
`ab26f278422772f2d9e5d4dd016407d14372a710`, bundle
`14da3f31f697ab828d4a4560f060dbe511861020db54bea7bc531e20ea0855ce`.
The base for this design is `176123b0690190e1de32f61411d1074f6b3f261e`.
Discovery for this method stops at those inputs, the pinned reader,
the prior synthetic rule and the local runtime. Use the synthetic
`post-v1` token only for that rule. It supplies a comparison policy,
with no network or authentication implication.

Keep this study outside the registry. The adopted predicates do not
admit observed claims. A future measurement needs reviewed adoption,
method identity and separate source and claim records with real execution
receipts and independent recomputation. Preserve the research and reviewer
logs separately. Never promote this rehearsal to a service guarantee.
Stop relying on a run when its inputs, code, conditions or premises change.
Retain the prior run to diagnose disagreement.

For an actual endpoint link, freeze a dated inventory of directed entries
from published connector support matrices, including unsupported entries.
Count ordered releases, plans, adapter revision, operation and deployment.
Verify source and destination operations against Software and Capability.
For this design also resolve Format, Failure, Software Interface, Platform
and Runtime at exact revisions. Include Protocol when authentication or
transport is involved. Compare excluded plans, absent parameters, unsupported
host paths, disabled modules, ended adapter windows and reversed roles.
This lab supplies none of those peer admissions. Require the full evidence,
contradiction, applicability, rights and withdrawal checks in the adoption.

An independent execution should freeze expected rows and classifications
before seeing output, reopen the exact code and inputs, recompute effects
without the adapter and challenge both the data and retry decision. Retain
the invocation history and digest-bound observations. Original inputs use
the repository [notice](../NOTICE). Include no outside records or binaries.
