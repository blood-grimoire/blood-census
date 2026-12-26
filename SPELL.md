# Blood Census — the spell

**Status:** Cast

## Purpose

The spell reads one account's information from a public XRPL node and returns it in a normalized shape with provenance. The spell speaks exactly one method: `account_info`. The method changes nothing on any ledger. The spell is the first Ledger-writing spell to cast, and it stands on the Communion chain: Blood Gate's policy judges the node, the policy configures the transport, and `pkg/http` carries the read that rides POST.

## The law of this spell

Census never signs. Census never submits. The spell holds no keys. The spell's one request is a read, and a read is all the spell can express: no code path in this spell builds a transaction, a signature, or a submission.

## Stance

- **Stance:** Open — Local.
- **Declared capabilities:** the first-party `pkg/http` package declares Clock, Fs, Net, Process, Random, and Scheduler. This spell's own source adds an Fs read of the policy file, the Clock for the witness line, and Stdio. The declared set is wide because the package's set is wide. The fact is reported, not hidden.
- **Enforced restriction:** three mechanisms bind this spell, and each is named. The Gate judgement runs before the request is built, and a DENY ends the run with no wire contact. The parsed policy becomes the `ClientFetchConfig`, so judge and client read the same document in the same run. The response limit is enforced by `pkg/http` while the body arrives.
- **Stated plainly:** the spell reads only the policy file named in its first argument and queries only the node named in its third argument (or the default testnet node). Those are disciplines of this spell's code. The capability grant itself is the wide one above, and no narrower grant is claimed.

## Protocol

Usage: `blood_census <policy-file> <account> [node-url]`. The node defaults to `http://s.altnet.rippletest.net:51234/`, a public XRPL testnet node in its plain-HTTP form.

On success, two lines:

```
CENSUS account=<a> balance_drops=<d> balance_xrp=<x> sequence=<s> flags=<f> flag_names=<names>
WITNESS node=<u> ledger_index=<n> retrieved_unix=<t> validated=<b>
```

Exit 0.

- `DENY rule=<rule> url=<u>` — the Blood Gate verdict, verbatim. Exit 1. No request was built.
- `CENSUS_ERROR error=<e> node=<u>` — the node's own error word (`actNotFound`, `actMalformed`, and their kin), or one of this spell's words: `transport`, `bad_response`, `bad_shape`, `bad_balance`. Exit 1.
- `CENSUS_ERROR account_shape account=<a>`. Exit 2. The account failed the shape check, and no policy was judged and no wire was touched.
- `POLICY_ERROR line=<n>`, `POLICY_ERROR file=<path>`. Exit 2, exactly as Blood Gate reports it.
- `CENSUS_ERROR usage`. Exit 2.

## The account shape check

The account meets a shape check before the wire. The check asks three things: the length sits in 25 to 35 characters, the first character is `r`, and every character stands in the XRPL base58 alphabet. The check is a shape check only. This spell does not verify the address checksum, and this chapter says so in the open: a checksum-invalid address passes the shape check and earns the node's own `actMalformed` answer, which the spell renders faithfully. The shape check is also what makes the request body's interpolation safe: an account that passes it holds no quote, no backslash, and no control character.

## The rendering

- The balance renders from integer drops only. Whole XRP is drops divided by 1,000,000. The fraction is the remainder padded to six digits. No float ever touches the number.
- Flag names follow the ledger's `lsf` bits: passwordSpent, requireDestTag, requireAuth, disallowXRP, disableMaster, noFreeze, globalFreeze, defaultRipple, depositAuth, allowTrustLineClawback. No set bits render as `none`.
- The witness line names the node, the ledger index the node answered from, the retrieval time from this machine's clock as Unix seconds, and the node's validated flag. Provenance is part of the output, not an afterthought.
- The ledger reference arrives under either of two names, and the name depends on the node's build: `ledger_index`, or `ledger_current_index`. The spell accepts either, in the Batch B fallback shape: current first, then the plain index, then zero. Before patch 0.1.1 the spell read `ledger_index` alone, and against a node answering under the other name the witness printed 0. The patch, its reason, and its receipts stand in README.md.
- The response decodes through `@derive(std.Json)` structs whose field names keep XRPL's PascalCase (`Account`, `Balance`, `Flags`, `Sequence`). Absent members decode as `Option` fields. Unknown members are ignored.

## Limits

One account, one node, one read per run. The response limit is 262144 bytes at the wire. The request timeout is 20 seconds. Plain HTTP only: `pkg/tls` stays unaudited and unused.

## Failure modes

- A denied node earns no wire contact.
- A malformed account earns no wire contact and no policy judgement.
- A node error renders in the node's own word. The spell never invents a friendlier one.
- An undecodable reply earns `bad_response`. The spell never renders a partial census as if it were whole.

## Proof tier

The headline proof is a **live read**: the cross-check compares this spell's live testnet census against an independent curl control fetched in the same run. The recorded fixture (a real `account_info` response captured 2026-12-25, ledger 792431) stands in the repo as the lab case, labeled as a fixture wherever it appears. The fixture is a fallback and a regression anchor. The fixture is not the headline proof, and this chapter does not dress it as one.

## Communion battery

This spell speaks to COM-03 (destination policy), COM-06 (resource limits), COM-07 (response validation), and COM-11 (execution evidence). This chapter marks no COM gate passed. The battery stands 0/12 until a dedicated qualification run.
