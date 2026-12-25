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

## Receipts (2026-12-25)

- `blood check` ok · `blood lint` 0 findings · `blood test` **6/6** (both response shapes decode through `@derive(std.Json)`, integer drops rendering, lsf flag names, the shape check, the full census block)
- Binary: `blood_census`, 1,847,296 bytes, native ELF
- Lab run: Blood Mock served the recorded fixture and the spell rendered its block, ledger 792431, witness line complete
- Live run: the spell read the account from the public testnet node (ledger 792793 at the run) and matched the curl control on account, balance, sequence, and flags; a checksum-valid unknown account earned the node's own `actNotFound`, rendered verbatim; the denying policy earned `DENY rule=cleartext_http` with no wire contact
- Cross-check: `census.py check` — **AGREE** on all five cases

## The law

Blood is an early pre-alpha language. Nothing in this org touches keys, payments, or production systems. Every spell declares its reach in its own source, and the compiler enforces the declaration. A manifest describes intent. Only the compiler, the execution environment, and independent tests enforce it.

*Agents bound by Blood.*
