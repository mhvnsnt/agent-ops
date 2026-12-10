#!/usr/bin/env python3
"""dup-clone-audit.py — READ-ONLY duplicate-clone audit (friction 2026-12-09, B).
Deletes/fetches/writes nothing. Groups git repos under given roots by
normalized origin URL, splits .git/objects vs checkout bytes, flags
DIRTY/UNPUSHED/ALTERNATES. Same --git-common-dir = shared worktrees (not waste).
Usage: dup-clone-audit.py ROOT [ROOT...] [--max-depth N]
"""
import json, os, re, subprocess, sys
from pathlib import Path

def git(repo, *args):
    env = {**os.environ, "GIT_OPTIONAL_LOCKS": "0"}
    r = subprocess.run(["git", "-C", str(repo), *args],
                       capture_output=True, text=True, env=env, timeout=60)
    return r.stdout.strip() if r.returncode == 0 else None

def norm(url):
    if not url: return None
    url = re.sub(r"://[^@/]+@", "://", url)              # strip credentials
    url = re.sub(r"^git@([^:]+):", r"https://\1/", url)
    return url.removesuffix(".git").rstrip("/").lower()

def tree_bytes(p, seen):
    total = 0
    for root, dirs, files in os.walk(p):
        for f in files:
            try: st = os.lstat(os.path.join(root, f))
            except OSError: continue
            key = (st.st_dev, st.st_ino)
            if st.st_nlink > 1 and key in seen: continue  # hardlink dedupe
            seen.add(key); total += st.st_blocks * 512
    return total

def audit(repo, seen):
    common = git(repo, "rev-parse", "--git-common-dir")
    if common is None: return None
    common = str((repo / common).resolve()) if not os.path.isabs(common) else common
    gitdir = repo / ".git"
    objects = Path(common) / "objects"
    status = git(repo, "status", "--porcelain") or ""
    unpushed = git(repo, "rev-list", "--branches", "--not", "--remotes", "--count")
    return {
        "path": str(repo), "remote": norm(git(repo, "remote", "get-url", "origin")),
        "common_dir": common, "branch": git(repo, "branch", "--show-current"),
        "dirty_files": len([l for l in status.splitlines() if l]),
        "unpushed_commits": int(unpushed) if (unpushed or "").isdigit() else None,
        "alternates": (objects / "info" / "alternates").exists(),
        "objects_bytes": tree_bytes(objects, seen) if objects.exists() else 0,
        "total_bytes": tree_bytes(repo, seen),
    }

def main():
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    max_depth = 3
    for a in sys.argv[1:]:
        if a.startswith("--max-depth="): max_depth = int(a.split("=")[1])
    if not args: print(__doc__); return 2
    repos, seen = [], set()
    for root in args:
        root = Path(root).expanduser()
        for dirpath, dirs, _ in os.walk(root):
            depth = len(Path(dirpath).relative_to(root).parts)
            if ".git" in dirs or (Path(dirpath) / ".git").is_file():
                if dirpath != str(root) or (root / ".git").exists():
                    r = audit(Path(dirpath), seen)
                    if r: repos.append(r)
                dirs[:] = [d for d in dirs if d != ".git"]
                if depth >= 1: dirs[:] = []   # don't descend into a repo
                continue
            if depth >= max_depth: dirs[:] = []
    groups = {}
    for r in repos: groups.setdefault(r["remote"] or "(no remote)", []).append(r)
    out = []
    for remote, rs in sorted(groups.items()):
        commons = {r["common_dir"] for r in rs}
        stores = {r["common_dir"]: r["objects_bytes"] for r in rs}
        dup_objects = sum(stores.values()) - max(stores.values(), default=0) \
            if len(commons) > 1 else 0
        out.append({"remote": remote, "repos": rs,
                    "duplicate_object_stores": len(commons) - 1 if commons else 0,
                    "objects_reclaimable_upper_bound": dup_objects})
    print(json.dumps(out, indent=1))
    return 0

if __name__ == "__main__":
    sys.exit(main())
