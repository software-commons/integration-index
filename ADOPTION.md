# Integration Index review proposal

The [charter](README.md) defines the scope. This first adoption has no predecessor selection.
Require protection of main, observed SCES validation and Domain fixtures jobs and authenticated
review of gate changes before substantive research. Terms for original material remain open.
This proposal establishes no external facts or product qualification.

## Scientific review

Both endpoints’ versioned contracts, adapter mapping tables and reproducible exchange tests are the starting points. Check exact editions and corrections.
Scope predicates to the dimensions in [the manifest](sces/adoption.json).
Documented claims require official documentation. Limit normative claims to governing
text and reported claims to the original study. Derive results from exact qualified
premises. Retain failed and disputed cases and seek independent counterevidence.

Reverse the endpoints, lose an identifier, revoke permission and retry after partial failure. An available connector alone does not establish payload preservation.

## Proposed operations

- [transfer](fixtures/transfer/knowledge.json) — Match ordered endpoint releases and the operation, permission and identifier guarantee before accepting a batch. The conflict case disputes `sender`.
- [retry](fixtures/retry/knowledge.json) — A replay requires an unchanged key and body before the deduplication window ends. The conflict case disputes `window`.
- [bind-call-signature](fixtures/bind-call-signature/knowledge.json) — Check the connector's two named arguments against the destination signature and detect any additional unbound required parameter in this revision window. The conflict case disputes `removed`.
- [deployment-listed](fixtures/deployment-listed/knowledge.json) — Check whether the adapter support entry explicitly lists the requested deployment path, host and platform revision. An unlisted path leaves actual compatibility unresolved. The conflict case disputes `paths`.
- [adapter-mode-enabled](fixtures/adapter-mode-enabled/knowledge.json) — Require the adapter's execution mode and module to be enabled on a matching host and runtime build. Installed but disabled modes cannot satisfy this path. The conflict case disputes `mode`.

The supported state models a premise inside a synthetic fixture only.
Source is SHA-256 of the compact, sorted JSON array containing the records array
and the sole operation definition, without a trailing newline. Recheck each premise
on correction, new edition, dispute, expiry or withdrawal.

## External scope

- Capability (R) for operations at each endpoint.
- Failure (C) for failure and recovery semantics.
- Format (C) for directional data exchange.
- Platform (C) for deployment target.
- Protocol (C) for protocol and authentication.
- Runtime (C) for runtime requirements.
- Software (R) for exact products, releases and plans.
- Software Interface (C) for connector binds a specific callable signature.

R applies to the named combined output. C applies only when its condition is invoked.
Check the owner, edition, record revision, digest, rights, evidence and applicability
before using a peer. Missing or withdrawn premises withhold the dependent conclusion.

## Records and replay

Allocate opaque lowercase UUIDs without hyphens once. Use registry/entities/SHARD/ID.json
with the first two characters as SHARD. Retain prior IDs and directed changes.
Record leads in registry/candidates/, cutoffs and dispositions in registry/coverage/current.json
and immutable snapshots in registry/coverage/snapshots/. Store domain schemas in schemas/domain/,
plans in research/, SCES revisions in sces/records/ and permitted bytes in sces/artifacts/.

Use SCES at the [protected baseline](https://github.com/software-commons/.github/tree/ab26f278422772f2d9e5d4dd016407d14372a710)
and the [SCIRS standard](https://github.com/software-commons/.github/tree/6f4a00c43d0fa31469294469ce9df0bf785f534f).
Use Python 3.12 with pinned SCES requirements and Commons Engine 1.1.1 at
`a86b40ced8a6c064b47033a14bcfcbd16f16a35f`. With POLICY and STANDARD pointing to those checkouts
and BASE_SHA set to the trusted parent, run these commands in a POSIX shell.

```sh
python -I -B "$POLICY/tools/sces/validate.py" --repo . --base "$BASE_SHA" --repository software-commons/integration-index
python -B -m unittest discover -s tests -v
for p in fixtures/*/; do
  python -B "$STANDARD/tools/qualification/knowledge.py" "$p" "${p}cases.json" --fixture
done
```

For a real selection freeze the source in an earlier commit, bind the exact report to
the protected knowledge workflow and replace the bootstrap restriction with active
selection verification. Require separate research, independent review and release
authority. Keep prior reports and reader pins available for historical replay.
