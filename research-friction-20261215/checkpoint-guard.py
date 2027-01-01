#!/usr/bin/env python3
"""Monotonic checkpoint guard: refuse silent regression of live state files.

State (high-water mark + content-addressed backups) lives OUTSIDE the
tracked tree by default: <file-dir>/.checkpoint-guard/<name>/ unless
--state-dir is given. Metrics: numeric top-level keys named by --metric
(default attempts) plus len() of list keys named by --count (default notes).
Exit: 0 ok/recorded, 2 regression detected, 3 unparseable/missing.
"""
import argparse, hashlib, json, os, shutil, sys, time

def metrics(data, nums, counts):
    m = {}
    for k in nums:
        if isinstance(data.get(k), (int, float)): m[k] = data[k]
    for k in counts:
        if isinstance(data.get(k), list): m[k + "_count"] = len(data[k])
    return m

def atomic_write(path, blob):
    tmp = path + ".tmp"
    with open(tmp, "wb") as f:
        f.write(blob); f.flush(); os.fsync(f.fileno())
    os.replace(tmp, path)
    dfd = os.open(os.path.dirname(os.path.abspath(path)), os.O_DIRECTORY)
    try: os.fsync(dfd)
    finally: os.close(dfd)

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("mode", choices=["check", "record"])
    ap.add_argument("file")
    ap.add_argument("--state-dir")
    ap.add_argument("--metric", action="append", default=["attempts"])
    ap.add_argument("--count", action="append", default=["notes"])
    a = ap.parse_args()
    state = a.state_dir or os.path.join(os.path.dirname(os.path.abspath(a.file)),
                                        ".checkpoint-guard",
                                        os.path.basename(a.file))
    os.makedirs(os.path.join(state, "backups"), exist_ok=True)
    try:
        blob = open(a.file, "rb").read(); data = json.loads(blob)
    except Exception as e:
        print(f"UNPARSEABLE {a.file}: {e}"); return 3
    cur = metrics(data, a.metric, a.count)
    sha = hashlib.sha256(blob).hexdigest()
    hwm_path = os.path.join(state, "hwm.json")
    hwm = json.load(open(hwm_path)) if os.path.exists(hwm_path) else {}
    regressed = {k: (hwm["metrics"][k], cur.get(k)) for k in hwm.get("metrics", {})
                 if cur.get(k) is None or cur[k] < hwm["metrics"][k]}
    if regressed:
        q = os.path.join(state, "backups", f"regressed-{int(time.time())}-{sha[:12]}.json")
        shutil.copyfile(a.file, q)
        print(f"REGRESSION {a.file}: {regressed} (hwm sha {hwm.get('sha256','?')[:12]}, "
              f"now {sha[:12]}); quarantined copy: {q}; restore from "
              f"{state}/backups/{hwm.get('sha256','')}.json if present")
        return 2
    if a.mode == "record":
        dest = os.path.join(state, "backups", sha + ".json")
        if not os.path.exists(dest): atomic_write(dest, blob)
        atomic_write(hwm_path, json.dumps(
            {"metrics": cur, "sha256": sha, "ts": int(time.time())}).encode())
        print(f"RECORDED {a.file} metrics={cur} sha={sha[:12]}")
    else:
        print(f"OK {a.file} metrics={cur} sha={sha[:12]} hwm={hwm.get('metrics')}")
    return 0

if __name__ == "__main__":
    sys.exit(main())
