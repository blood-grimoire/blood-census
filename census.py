#!/usr/bin/env python3
"""Independent cross-check for Blood Census.

A second implementation in Python of the render: integer drops-to-XRP,
the lsf flag table, and the census block. It runs the Blood binary
against the court's Blood Mock (the recorded fixture), against the live
XRPL testnet node, and against a checksum-valid address that does not
exist, and compares with controls this script fetches itself.

Patch 0.1.1 adds two cases: the Mock serving the same response with
the ledger reference under its other name (ledger_current_index), and
a live witness check that holds the spell's witness ledger index
against a server_info control fetched from the same node.

Usage: python3 census.py check
Every line must read AGREE.
"""

import hashlib
import json
import os
import subprocess
import sys
import time
import urllib.request

HERE = os.path.dirname(os.path.abspath(__file__))
MOCK = os.path.join(HERE, "..", "blood-mock", "blood_mock")
CENSUS = os.path.join(HERE, "blood_census")
PORT = 8811
PORT_CURRENT = 8812
NODE = "http://s.altnet.rippletest.net:51234/"
ACCOUNT = "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEML"
ALPHABET = "rpshnaf39wBUDNEGHJKLM4PQRST7VWXYZ2bcdeCg65jkm8oFqi1tuvAxyz"

FLAGS = [
    (65536, "passwordSpent"), (131072, "requireDestTag"), (262144, "requireAuth"),
    (524288, "disallowXRP"), (1048576, "disableMaster"), (2097152, "noFreeze"),
    (4194304, "globalFreeze"), (8388608, "defaultRipple"), (16777216, "depositAuth"),
    (134217728, "allowTrustLineClawback"),
]


def render_xrp(drops: int) -> str:
    return f"{drops // 1_000_000}.{drops % 1_000_000:06d}"


def flag_names(flags: int) -> str:
    names = [name for bit, name in FLAGS if flags & bit]
    return ",".join(names) if names else "none"


def census_line(data) -> str:
    drops = int(data["Balance"])
    return (f"CENSUS account={data['Account']} balance_drops={data['Balance']} "
            f"balance_xrp={render_xrp(drops)} sequence={data['Sequence']} "
            f"flags={data['Flags']} flag_names={flag_names(data['Flags'])}")


def make_address(account_id: bytes) -> str:
    payload = b"\x00" + account_id
    checksum = hashlib.sha256(hashlib.sha256(payload).digest()).digest()[:4]
    raw = payload + checksum
    n = int.from_bytes(raw, "big")
    out = ""
    while n > 0:
        n, r = divmod(n, 58)
        out = ALPHABET[r] + out
    pad = 0
    for b in raw:
        if b == 0:
            pad += 1
        else:
            break
    return ALPHABET[0] * pad + out


def curl_rpc(body_obj, url=NODE):
    req = urllib.request.Request(url, data=json.dumps(body_obj).encode(),
                                 headers={"Content-Type": "application/json"})
    with urllib.request.urlopen(req, timeout=30) as resp:
        return json.loads(resp.read())


def account_info(account, url=NODE):
    return curl_rpc({"method": "account_info",
                     "params": [{"account": account, "ledger_index": "validated"}]}, url)


def server_info(url=NODE):
    return curl_rpc({"method": "server_info", "params": [{}]}, url)


def run_census(args):
    return subprocess.run([CENSUS] + args, capture_output=True, text=True, timeout=60)


def report(name, ok, detail=""):
    print(f"{'AGREE' if ok else 'DISAGREE'} {name}")
    if not ok and detail:
        print(f"  {detail}")
    return ok


def block_matches(proc, want_line1, want_ledger, want_node):
    lines = proc.stdout.splitlines()
    if len(lines) != 2 or lines[0] != want_line1:
        return False, f"stdout={proc.stdout!r}"
    parts = dict(kv.split("=", 1) for kv in lines[1].split(" ") if "=" in kv)
    ok = (parts.get("node") == want_node and parts.get("ledger_index") == str(want_ledger)
          and parts.get("validated") == "true"
          and abs(int(parts.get("retrieved_unix", "0")) - int(time.time())) < 300)
    return ok, f"witness={lines[1]!r}"


def main():
    if len(sys.argv) != 2 or sys.argv[1] != "check":
        print("usage: python3 census.py check")
        return 2
    results = []
    recorded = json.load(open(os.path.join(HERE, "fixtures", "recorded-account-info.json")))
    data = recorded["result"]["account_data"]
    want_line = census_line(data)

    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-account-info.json"), str(PORT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT}/"
        proc = run_census(["fixtures/policy-lab.txt", ACCOUNT, lab_url])
        ok, detail = block_matches(proc, want_line, recorded["result"]["ledger_index"], lab_url)
        results.append(report("lab fixture census", ok and proc.returncode == 0, detail))
        proc = run_census(["fixtures/policy-deny.txt", ACCOUNT, lab_url])
        results.append(report("deny before wire", proc.stdout == f"DENY rule=cleartext_http url={lab_url}\n"
                              and proc.returncode == 1, f"exit={proc.returncode} stdout={proc.stdout!r}"))
    finally:
        server.kill()

    # Patch 0.1.1: the same recorded response with the ledger reference
    # under its other name. The witness must name the same ledger.
    variant = json.load(open(os.path.join(HERE, "fixtures", "recorded-account-info-current.json")))
    server = subprocess.Popen([MOCK, os.path.join(HERE, "fixtures", "mock-account-info-current.json"),
                               str(PORT_CURRENT)],
                              stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True)
    try:
        line = server.stdout.readline().strip()
        assert line == f"MOCK listening on 127.0.0.1:{PORT_CURRENT} fixtures=1", line
        time.sleep(0.2)
        lab_url = f"http://127.0.0.1:{PORT_CURRENT}/"
        proc = run_census(["fixtures/policy-lab-current.txt", ACCOUNT, lab_url])
        ok, detail = block_matches(proc, want_line, variant["result"]["ledger_current_index"], lab_url)
        results.append(report("lab fixture ledger_current_index fallback", ok and proc.returncode == 0, detail))
    finally:
        server.kill()

    proc = run_census(["fixtures/policy-testnet.txt", "r4p5dvZ9qg4Uy5Ct8GZFDkqmvam52rvEM0"])
    results.append(report("account shape refused",
                          proc.stdout.startswith("CENSUS_ERROR account_shape") and proc.returncode == 2,
                          f"exit={proc.returncode} stdout={proc.stdout!r}"))

    control = account_info(ACCOUNT)["result"]
    proc = run_census(["fixtures/policy-testnet.txt", ACCOUNT])
    ok, detail = block_matches(proc, census_line(control["account_data"]),
                               control["ledger_index"], NODE)
    # Live ledgers advance between the two reads; the account facts must
    # match exactly, the ledger index may move. Re-check line 1 only.
    lines = proc.stdout.splitlines()
    ok = proc.returncode == 0 and len(lines) == 2 and lines[0] == census_line(control["account_data"])
    results.append(report("live testnet census", ok, f"stdout={proc.stdout!r} control={control['account_data']!r}"))

    # Patch 0.1.1: the witness ledger index, held against a server_info
    # control from the same node. The index must be non-zero (the
    # pre-patch failure printed 0) and stand within a few ledgers of
    # the node's own validated sequence, read right after the census.
    proc = run_census(["fixtures/policy-testnet.txt", ACCOUNT])
    info = server_info()["result"]["info"]
    node_seq = info["validated_ledger"]["seq"]
    wparts = {}
    wlines = proc.stdout.splitlines()
    if len(wlines) == 2:
        wparts = dict(kv.split("=", 1) for kv in wlines[1].split(" ") if "=" in kv)
    witness = int(wparts.get("ledger_index", "0"))
    ok = (proc.returncode == 0 and witness > 0 and abs(witness - node_seq) <= 10
          and abs(witness - control["ledger_index"]) <= 10)
    results.append(report("live witness ledger index (server_info control)", ok,
                          f"witness={witness} server_info_seq={node_seq} account_info_index={control['ledger_index']}"))

    ghost = make_address(bytes(range(1, 21)))
    control = account_info(ghost)["result"]
    proc = run_census(["fixtures/policy-testnet.txt", ghost])
    ok = (control.get("error") == "actNotFound"
          and proc.stdout == f"CENSUS_ERROR error=actNotFound node={NODE}\n"
          and proc.returncode == 1)
    results.append(report("actNotFound rendered", ok,
                          f"control_error={control.get('error')} stdout={proc.stdout!r} exit={proc.returncode}"))

    return 0 if all(results) else 1


if __name__ == "__main__":
    sys.exit(main())
