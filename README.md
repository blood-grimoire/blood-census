<p align="center"><img src="assets/logo.png" alt="Blood Census" width="280"></p>

# Blood Census

**Status:** ✅ CAST — built and verified 2026-12-25
**Stance:** Open — Local. **Capabilities:** the first-party `pkg/http` package's declared set (`Clock`, `Fs`, `Net`, `Process`, `Random`, `Scheduler`) plus this spell's own `Fs` read of the policy file, the `Clock`, and `Stdio`.
**Writing:** the Ledger writing, cast on the Communion chain. Census speaks to COM-03, COM-06, COM-07, and COM-11. No COM gate is marked passed by this chapter; the battery stands 0/12.

A read-only XRPL account observer. The spell speaks exactly one method, `account_info`, and returns the account in a normalized shape with provenance: integer drops arithmetic, `lsf` flag names, and a witness line naming the node, the ledger, and the retrieval time. **The spell never signs. The spell never submits.** No code path in this spell builds a transaction.

## Protocol

```
$ blood_census fixtures/policy-testnet.txt r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML
CENSUS account=r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML balance_drops=98999990 balance_xrp=98.999990 sequence=792138 flags=0 flag_names=none
WITNESS node=http://s.altnet.rippletest.net:51234/ ledger_index=792793 retrieved_unix=1798236381 validated=true

$ blood_census fixtures/policy-testnet.txt r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEM0
CENSUS_ERROR account_shape account=r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEM0
```

The account meets a shape check before the wire: length, a leading `r`, the XRPL base58 alphabet. The check is shape only — this spell does **not** verify the address checksum, and [SPELL.md](SPELL.md) says so in the open. The full verdict set, the flag table, and the failure modes stand in SPELL.md.

## Proof tier

The headline proof is a **live read**. The recorded fixture in `fixtures/` (a real `account_info` response captured 2026-12-25 at ledger 792431) is the lab case and a regression anchor, labeled as a fixture wherever it appears. The fixture is not the headline proof, and this chapter does not dress it as one.

## Caller

`census.py` is the independent cross-check. It ports the render to Python, runs the Blood binary against Blood Mock serving the recorded fixture, then against the live testnet node with a curl control, then against a checksum-valid address that does not exist.

- `python3 census.py check` — every line must read AGREE

## Patch 0.1.1 (2026-12-25) — the witness ledger name

Batch B's cross-checks found that a node's ledger reference travels under either of two names, and the name depends on the node's build: `ledger_index` on the validated answer this spell requests, `ledger_current_index` on builds that name the current ledger instead. Five Batch B spells took the fallback fix after live runs exposed witnesses reading 0. Census, cast earlier, read `ledger_index` alone — against a node answering under the other name, its witness would have printed 0 the same way.

The patch adds `ledger_current_index` to the decode struct and resolves the witness in the Batch B fallback shape (Blood Mirror, Blood Oracle): current first, then the plain index, then zero. Two unit tests cover the new name. The cross-check gains two cases: the Mock serving the same recorded response with the reference under the other name, and a live witness check that holds the spell's witness ledger index against a `server_info` control fetched from the same node — non-zero, and within a few ledgers of the node's own validated sequence. The spell's one method is unchanged: Census still speaks only `account_info`. The `server_info` call belongs to the cross-check, not to the spell.

## Receipts (2026-12-25, patch 0.1.1)

- `blood check` ok · `blood lint` 0 findings · `blood test` **8/8** (both response shapes decode through `@derive(std.Json)`, integer drops rendering, lsf flag names, the shape check, the full census block, and the two `ledger_current_index` patch tests)
- Binary: `blood_census`, 1,849,152 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture and the spell rendered its block, ledger 792431, witness line complete; the Mock also served the `ledger_current_index` variant and the witness named the same ledger
- Live run: the spell read the account from the public testnet node (ledger 795468 at the patch run) and matched the curl control on account, balance, sequence, and flags; the witness ledger index stood non-zero against the `server_info` control; a checksum-valid unknown account earned the node's own `actNotFound`, rendered verbatim; the denying policy earned `DENY rule=cleartext_http` with no wire contact
- Cross-check: `census.py check` — **AGREE** on all seven cases

### Receipts at the cast (2026-12-25, 0.1.0)

- `blood check` ok · `blood lint` 0 findings · `blood test` **6/6**
- Binary: `blood_census`, 1,847,296 bytes, native ELF
- Live run: ledger 792793 at the run, matched the curl control; cross-check **AGREE** on all five cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
