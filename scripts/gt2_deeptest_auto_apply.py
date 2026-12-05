#!/usr/bin/env python3
"""Unattended Deep Testing applicant (watchdog style).

Runs the maintained client (https://github.com/mikoker/deeptest) as a CLI:
token refresh -> status -> apply. Prints ONLY when the outcome is news, so it
can be wired to any scheduler that treats empty output as "nothing to report"
(cron + notification, systemd timer, Task Scheduler, ...).

Known "waiting" answers stay silent:
    -1004  quota full        -> keep retrying
    -1006  under review      -> application already submitted

Everything else (approval, unlock code, auth failures) prints.

Setup:
    git clone https://github.com/mikoker/deeptest
    python -m venv .venv && .venv/bin/pip install -e .
    .venv/bin/deeptesting-token login --email '<your heytap email>'
    .venv/bin/deeptesting-token verify <code from your inbox>

Then adapt BASE/BIN/DEV below (placeholders).
"""
import json, subprocess, sys, datetime, pathlib

BASE = pathlib.Path(__file__).resolve().parent / "deeptest"   # the cloned client
BIN = BASE / ".venv/bin"
LOG = pathlib.Path(__file__).resolve().parent / "apply-log.jsonl"

DEV = ["--host", "lk.realmemobile.com",
       "--udid", "<imei-slot-0>",
       "--chip-id", "<serialID>",
       "--model", "RMX3310",
       "--ota-version", "RMX3310_11.C.05_1050_202211211930",
       "--brand", "realme",
       "--os-version", "13"]

SILENT = {-1004: "quota full", -1006: "under review"}


def run(cmd):
    p = subprocess.run(cmd, cwd=BASE, capture_output=True, text=True, timeout=120)
    return p.returncode, p.stdout.strip(), p.stderr.strip()


def log(entry):
    entry["ts"] = datetime.datetime.now(datetime.UTC).isoformat()
    with LOG.open("a") as f:
        f.write(json.dumps(entry, ensure_ascii=False) + "\n")


def parse(out):
    try:
        return json.loads(out[out.index("{"):])
    except Exception:
        return None


def main():
    rc, out, err = run([str(BIN / "deeptesting-token"), "primary-refresh"])
    if rc != 0:
        log({"step": "refresh", "rc": rc, "out": out, "err": err})
        print("token refresh failed — re-login needed:")
        print("  deeptesting-token login --email '<your heytap email>'")
        print(out, err)
        return

    rc, out, err = run([str(BIN / "deeptesting"), "get-apply-status"] + DEV)
    st = parse(out)
    log({"step": "status", "rc": rc, "resp": st})
    if st is None:
        print("get-apply-status unparseable:", out, err)
        return

    code = st.get("code")
    if code != -1019:                      # -1019: no application record yet
        if code in SILENT:
            return
        print("DEEPTESTING STATUS CHANGED:", json.dumps(st, ensure_ascii=False))
        return

    rc, out, err = run([str(BIN / "deeptesting"), "apply-unlock"] + DEV)
    res = parse(out)
    log({"step": "apply", "rc": rc, "resp": res})
    if res is None:
        print("apply-unlock unparseable:", out, err)
        return
    if res.get("code") in SILENT:
        return
    print("DEEPTESTING APPLY RESULT:", json.dumps(res, ensure_ascii=False))


if __name__ == "__main__":
    main()
