# What survives a change of direction?

[II-DIRECTION-01](direction-brief.md) is a documentary study. Four provisional
leads cover two directions at two fixed Apache Spark tags. For each tag we
asked five questions about a source and six about a sink. The 22 readings
have 44 bindings. Each needs the relevant guide for the interface and
the matching documentation configuration for the printed coordinate.
These files come from one project. No field comparison here qualifies a
connector, a deployment or a peer.

## Which record is the same?

Imagine a reader returns two records with binary keys and identical
values on different topics. Its output schema includes both topic and
offset. A projection could retain only the value. A writer accepting
that projection with a configured topic would have no original key
column and would use the configured destination. The two descriptions
alone cannot recover the earlier identifiers. Even retaining a topic
column does not protect it against the option taking precedence.

The source schema lists seven ordinary fields and an optional headers
array. The sink lists five fields. Of those five, only value is
unconditionally required as a column. The topic footnote qualifies the
more general wording immediately below it. Removing both ways to name
the topic leaves the input short of a documented routing requirement.
The server setting is a separate requirement. The listed types also
matter. A string value is a listed sink input while the unconverted
source value column is binary. An integer value has no listed route
through that pair of declarations. Neither observation establishes
which implicit casts, if any, work on a live system.

An existing binary key column need not carry a usable identifier.
Its absence on input to a writer is a different question. A source
partition number could be dropped or supplied as null to the writer,
which leaves the producer to choose. The source offset, timestamp and
timestampType have no matching entry in the short list of sink
columns. Their absence from that list cannot prove actual loss or
rejection of extra columns.

The two tables for includeHeaders have similar wording, even on the
write side. The reading here is limited to what is printed. We have
no writer flag experiment, header element contract or guarantee that
headers survive. The client version caveat also rules out inferring
header support from the guide title alone. An explicit subscription
example is no permission to combine the three selector options.

The writing discussion warns about duplicates after a lost
acknowledgement. See lines 676 through 685 in the first guide and
690 through 699 in the second. Losing a reply after a partial write
leaves the commit set unknown. A retry may duplicate data. An imposed
topic, missing key or revoked permission leaves recovery unanswered.
No live clients, brokers, credentials, transfers or failure tests were
used. These examples describe limits on inference. No failure, retry,
delivery, format, identity preservation or authentication result enters
the selection.

## Reopen the exact files

The upstream is [Apache Spark](https://github.com/apache/spark).
Start at each tag, follow the commit tree to docs and inspect the
paths below. Compare the unmodified HTTPS identity response to both
its recorded SHA-256 and Git blob ID. Read citation ranges without
normalizing whitespace. Substitute only the two named site variables
into the linking template. The coordinate changes with both the
Spark release and the Scala binary line. Do not copy a coordinate to
the other release. Inspect each direction separately even when
passages have the same wording.

### v3.5.0

Commit ce5ddad990373636e94071e7cef2f31021add07b\
Tree 16d6481f94e333544fecde554347e09406e0026c\
Documentation tree 06117b6945d7608f114ac6c71523faacd9b0bebd

- [docs/structured-streaming-kafka-integration.md](https://raw.githubusercontent.com/apache/spark/ce5ddad990373636e94071e7cef2f31021add07b/docs/structured-streaming-kafka-integration.md)\
  Blob 66e6efb1c8a9fd5f1d3b72a6ba3ead34527800fc\
  SHA-256 c308fb0451a45dc0d9ba55688b3c0861f9ffa40c0919550c817d764796fd5423\
  GET b22119cc-9389-44a3-b83e-0fa23517e9fb at 2026-12-31T14:20:30Z
- [docs/_config.yml](https://raw.githubusercontent.com/apache/spark/ce5ddad990373636e94071e7cef2f31021add07b/docs/_config.yml)\
  Blob 19cadd69e61ba6759fecbf622f80221db020afbf\
  SHA-256 e97fa50c9aedff35c27e2acac4f27cb7e206bc9ef1b4f0053d14209826ab1c12\
  GET 3fba5494-3bb4-488a-8e20-379f885a2bca at 2026-12-31T14:21:12Z

### v4.0.0

Commit fa33ea000a0bda9e5a3fa1af98e8e85b8cc5e4d4\
Tree c269d162986b506b7152fa523298a87f04c0d7be\
Documentation tree 66ed487f2f6e4de6aae0812956f8f7f3497bc1ee

- [docs/streaming/structured-streaming-kafka-integration.md](https://raw.githubusercontent.com/apache/spark/fa33ea000a0bda9e5a3fa1af98e8e85b8cc5e4d4/docs/streaming/structured-streaming-kafka-integration.md)\
  Blob a8f2bcdeb9bc1a3db335042f6572945f7d14bb75\
  SHA-256 5bf652945831fea3848fa6b6f2f264b4078dce4a32be044fb2834ce67f23929a\
  GET 6a3628f1-6387-4096-be72-46d1acab55e9 at 2026-12-31T14:21:12Z
- [docs/_config.yml](https://raw.githubusercontent.com/apache/spark/fa33ea000a0bda9e5a3fa1af98e8e85b8cc5e4d4/docs/_config.yml)\
  Blob 9f4ea23f51811da0964ea36e83d25d197aa24745\
  SHA-256 1e413c5d7da96dbc9970e07e931fd521b9682066d2cd050b49522a33388cea4b\
  GET a4e0c09c-66ae-40c5-b34d-72005bcc53bc at 2026-12-31T14:21:12Z
- [docs/structured-streaming-kafka-integration.md](https://raw.githubusercontent.com/apache/spark/fa33ea000a0bda9e5a3fa1af98e8e85b8cc5e4d4/docs/structured-streaming-kafka-integration.md)\
  Blob 17bb858bace051be4f789820838554d21c601073\
  SHA-256 fbed6ce5bde08c9ed909b8ca064ea2fc2a01e9fc6b52c4ddec981272faba0e2f\
  GET a9ea82b9-f436-4fec-b810-580c7078cbce at 2026-12-31T14:20:31Z

The short root guide at 4.0.0 points to the streaming subdirectory.
It was inspected for discovery only. Author retrieval used anonymous
Python urllib requests without redirects. The immutable guides were
fetched again to compare field positions. At the selected source schema,
only opening table markup differed. The selected later rows used the
second guide's own positions, including a fourteen line shift for
the sink. These comparisons concern chosen passages only.

## Checks for disagreement

Separate discovery included searches for the Spark Kafka sink,
includeHeaders, topic override and partition column issues. The
published guides for 3.5.6 and 4.0.4 also retain a conditional
topic footnote. They cannot repair missing evidence for the fixed tags.
The 3.5.0 website request returned a redirect and supplied no controlling
bytes in this inspection. The 4.0.0 rendered coordinate agreed with
the tagged configuration.

The Apache issue tracker search included a partition request in an
earlier line (SPARK-29500), the reported path synonym (SPARK-20597)
and a batch save mode question (SPARK-44774). None adjudicates the
wording of the selected streaming passages. Treat the reported behavior
as an open challenge for implementation work. The search is incomplete
and cannot establish the absence of errata. Requests below are
discovery metadata only. The authoritative bindings use tagged files.

- [3.5.0](https://spark.apache.org/docs/3.5.0/structured-streaming-kafka-integration.html) on 2026-12-31T14:23:30Z\
  HTTP 301
- [4.0.0](https://spark.apache.org/docs/4.0.0/streaming/structured-streaming-kafka-integration.html) on 2026-12-31T14:23:30Z\
  SHA-256 b150580718b7e10bab0d55270f0e8cd77369586531c4110d89788609dbf3122a
- [3.5.6](https://spark.apache.org/docs/3.5.6/structured-streaming-kafka-integration.html) on 2026-12-31T14:23:30Z\
  SHA-256 d11cc1df69e43b2044ae94563cf40aad82ef1ee91fb727da3c18acc9ac6f6a7a
- [4.0.4](https://spark.apache.org/docs/4.0.4/streaming/structured-streaming-kafka-integration.html) on 2026-12-31T14:23:31Z\
  SHA-256 39b7b324128708145ae659a41eb7014987fe13f224a6351fab1af3d30a76a82f
- [SPARK-29500](https://issues.apache.org/jira/browse/SPARK-29500) on 2026-12-31T14:23:31Z\
  SHA-256 e30564eb135a697412febae3cfe4d5d60689bbe2acee7905da8b354ab115f945
- [SPARK-20597](https://issues.apache.org/jira/browse/SPARK-20597) on 2026-12-31T14:23:32Z\
  SHA-256 1a2fe68c0c19ecd977c7d67b1507d49492cbd9b5296ebe38215e8836db79302f
- [SPARK-44774](https://issues.apache.org/jira/browse/SPARK-44774) on 2026-12-31T14:23:32Z\
  SHA-256 742e35703c864839f5575b6959e67d4c7261c0a6d1e918848a1f69e92f539841

The original readings and inspection metadata credit the Apache Spark
project. No upstream document, capture body or application code is
distributed. Rights, invocation authentication, independent examination,
dispositions, peer evidence, reader qualification and release are separate
questions. The candidate population is deliberately small. No inference
to every deployment, intervening release or other adapter follows.
