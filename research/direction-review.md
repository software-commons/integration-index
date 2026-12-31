# Independent review of the Spark Kafka guide

For [II-DIRECTION-01](direction-brief.md), the independent reading supports
all 22 statements within the limits of the two tagged guides. These remain
provisional research records. No connector, broker or recovery path was
tested.

## One field name can have two roles

Suppose a read produces two rows from different topics. Passing both topic
names to a writer still leaves a way to change their destination. In both
editions a configured topic takes precedence for every row. With no topic
option the specific footnote requires a string topic column. The general
remark about value describes the one unconditional column requirement.
It gives no basis for omitting both ways of naming the destination.

Each guide lists eight source columns and five sink columns. All five
sink names also occur on the source side. Key and value differ in their
listed type alternatives. Offset, timestamp and timestampType appear only
in the source list. That difference leaves actual preservation open.
A writer can omit a key even though a reader has a key column. The null
key supplied upon omission cannot recover a discarded identifier.

The sink table lists a false default for includeHeaders. Its row repeats
the source wording. A write with a populated array and a false option
would test a question the text leaves open. The Kafka client version
advice for headers cannot establish a broker guarantee. A retry after a
lost acknowledgement also leaves duplication possible under the guide's
own warning. A permission change after a partial write remains untested.

## What was checked

The review reopened all four files from [Apache Spark](https://github.com/apache/spark)
by commit. Both tags, commit dates, Git blob IDs and whole-file digests
matched. Across 44 bindings, all 528 line references matched the original
byte offsets and digests. Repeated citations account for the difference
between that count and the 228 distinct file and line pairs. The guide
template and matching site configuration yielded different Scala binary
suffixes for the two releases. The first extraction missed indentation in
the template. Correcting that parser and rerunning both editions reproduced
the coordinates and field comparison.

The [3.5.0 archive](https://archive.apache.org/dist/spark/docs/3.5.0/structured-streaming-kafka-integration.html)
and [4.0.0 guide](https://spark.apache.org/docs/4.0.0/streaming/structured-streaming-kafka-integration.html)
provided checks on the rendering. A bounded search of later guide changes
and issue reports found no correction that displaced these readings.
The [comparison and search record](../sces/artifacts/direction-review-comparison.json)
describes the search limits. All four files share a publisher. No upstream
text or code is included.

## Independence and replay

Both executions used GPT-6. The reviewer saw the study brief, four source
records, 22 claims and 44 bindings before reopening the sources. The
independent findings were frozen at 2026-12-31T14:31:03Z before reading
the [author's findings](direction-findings.md). Reconciliation found no
material disagreement. The author recorded a redirect for the 3.5.0
website. The reviewer could read its archived rendering. Both readings
depend on the same commit-pinned files.

| Record | SHA-256 |
| --- | --- |
| Blind input manifest | `abc023af66634ca89fb8ea31eb1cfa5ff8237f6f8600c94f6b02192a2bfe3c89` |
| Private review freeze manifest | `24ddef8f2e5f4cff6f33ac426caaf99035ac8000cadbb884bea123f1318fe3a1` |
| [Review receipts](../sces/artifacts/direction-review-01a2cc7e-c5a1-7610-95da-07b622be202f.jsonl) | `fad771a2c8d561db8d3a94c5bfe69699a65abfd12433ef696cbdf3802cbc7634` |
| Independent comparison | `63a2de6d7d22a84b34913b9d55d42f6f9b42e647a2c1f8d36b07df2827ec7514` |

The receipts identify the capture call and each source inspected in
that call. Invocation authentication, reuse review, dispositions and
release decisions remain separate.
