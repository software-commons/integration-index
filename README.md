# Integration Index

Integration Index is intended to determine whether products can run together and exchange the required information. It will make this knowledge independently usable by software researchers and practitioners, with the distinctions needed to interpret and compare it.

## Development status

The [adopted review process](ADOPTION.md) includes executable, synthetic examples for transfer, retry, bind-call-signature, deployment-listed, adapter-mode-enabled. The charter below describes intended coverage. Scientific review, qualification and distribution remain open.

## Can you put a record back where it came from?

A reader sees two topics. A writer has both original names and a
configured destination. Which one wins? The [direction study](research/direction-findings.md)
compares the field lists in two tagged Spark Kafka guides. A configured
destination takes precedence in both. A shared column name alone
cannot guarantee that the original topic or key survives.

Read the [independent review](research/direction-review.md) and
[coverage record](registry/coverage/current.json) for the four provisional
directions. Run `python -B -m unittest discover -s tests -p test_direction_study.py`
from this checkout to check the question bindings, compare the column
lists and replay the routing example. These checks use documentation
and invented topic names. No live exchange or peer match is asserted.

## Would five passing checks establish a connection?

[Inspect a proposed invoice link](tools/endpoint.md) using the local transfer
example and optional fixtures from Software Index and Capability Index.
Compare a reversed transfer, an expired offer and an import request for a
receipt. The example keeps each check separate and explains which links
remain unproved.

## Try a directed exchange

Use the [adoption setup](ADOPTION.md#records-and-replay) with CPython 3.12,
SQLite and the pinned Commons Engine on your Python path. From this checkout run

```sh
python -B -m tools.exchange
python -B -m tools.exchange --json
```

Compare what the writer committed with what the sender could learn after
an interrupted write or a lost reply. The JSON includes typed rows,
intermediate writes, receipt digests, policy traces and the runtime.
The raw input bytes in the report are for invented examples only.
A dash in the table
means the column does not apply. A replay decision uses the synthetic rule
and the sender's local permission separately. A recovered receipt shows a
previous write, with no new transfer. Keep the command, Git tree and JSON
together for comparison. File digests describe the local files when available.
A missing module path gives a null digest.

Read the [study design](research/local-exchange.md) before interpreting the
results. This uses invented data and a single in-memory connection. It leaves
reverse exchange untested and makes no support or qualification claim.

## Purpose

Determine whether products can run together and exchange the required information. This domain merits independent stewardship because its identities, evidence, revisions, and maintenance cadence differ from those of its neighbors. A completed index should let a reader identify the relevant subject, distinguish its variants and conditions, trace its evidence, and understand where the answer is unknown.

## Information coverage

The intended inventory includes: Directed compatibility records, adapters, deployment support, product-to-runtime requirements, operation mappings, identity preservation, permissions, losses, retries, failure paths and version windows. Records should preserve stable identities and aliases, applicable classifications and relationships, source editions, version or time boundaries, historical changes, and conditions that affect interpretation. Where quantities or results are relevant, record their units, method, context and uncertainty rather than treating a bare value as universal. Expected evidence includes endpoint and adapter documentation, exact support matrices and reproducible exchange tests.

## Examples

These are illustrative modeling examples, not qualified research findings:

- A connector may transfer invoices in one direction while losing identifiers required for reconciliation.
- A pair of releases may exchange routine events but fail on retries or exception events; the reverse path is a separate claim.

## Scope limits

Describe one directed link and its conditions. Never infer reverse support or enumerate every possible combination.

[Software Commons knowledge architecture](https://github.com/software-commons/.github/blob/main/docs/KNOWLEDGE_ARCHITECTURE.md)

## Evidence and methodology

Future work should identify authoritative primary sources for each kind of claim, inspect exact editions and relevant passages, and record provenance, scope, conditions and reuse restrictions. Claims need stable identities and revisions, explicit evidence and independent verification; preserve conflicting evidence and distinguish unknown, untested and inapplicable from negative results. Explain discovery methods, coverage, exclusions and remaining gaps without implying completeness. Publish reproducible versioned outputs with immutable references and qualification evidence only when applicable gates have been satisfied.

The [index policy](https://github.com/software-commons/.github/blob/main/docs/INDEX_POLICY.md), [index repository standard](https://github.com/software-commons/.github/blob/main/docs/standards/INDEX_REPOSITORY_STANDARD.md), and [evidence standard](https://github.com/software-commons/.github/blob/main/docs/standards/EVIDENCE_STANDARD.md) govern future work. SCES adoption is required before substantive research. Verify the protected checks against each candidate before relying on them.

## License and attribution

For authorized original contributions, [Apache-2.0](LICENSE) covers code and tests. [CC BY 4.0](LICENSE-DATA) covers data and documentation. Credit Software Commons Integration Index contributors and retain individual credits. See [NOTICE](NOTICE) for attribution, exclusions and upstream terms. Existing grants and specific notices remain in effect.
