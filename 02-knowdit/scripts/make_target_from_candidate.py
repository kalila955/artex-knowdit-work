#!/usr/bin/env python3
"""Build a knowdit target folder from a live_candidates.json entry using Sourcify v2.

Usage: make_target_from_candidate.py <slug> [chain]
"""
import json, os, sys, urllib.request, shutil
from collections import Counter

ROOT = "/home/f/bb-work/knowdit"
CANDS = "/home/f/bb-work/pipeline/data/live_candidates.json"
CHAIN_ID = {"mainnet": 1, "arbitrum": 42161, "polygon": 137, "base": 8453, "optimism": 10, "bsc": 56, "avalanche": 43114}
FORGE_STD = "/home/f/bb-work/harness/lib/forge-std"


def fetch(cid, addr):
    url = f"https://sourcify.dev/server/v2/contract/{cid}/{addr}?fields=all"
    req = urllib.request.Request(url, headers={"User-Agent": "Mozilla/5.0"})
    with urllib.request.urlopen(req, timeout=60) as r:
        return json.loads(r.read().decode())


def main():
    slug = sys.argv[1]
    only_chain = sys.argv[2] if len(sys.argv) > 2 else None
    cand = next((c for c in json.load(open(CANDS))["candidates"] if c["slug"] == slug), None)
    if not cand:
        sys.exit(f"candidate {slug} not found")
    root = os.path.join(ROOT, "targets", slug)
    if os.path.exists(root):
        sys.exit(f"target already exists: {root}")
    os.makedirs(root)
    remaps = set()
    n_files = 0
    used = []
    for chain, addrs in cand["verified"].items():
        if only_chain and chain != only_chain:
            continue
        cid = CHAIN_ID.get(chain)
        if not cid:
            continue
        for a in addrs:
            try:
                d = fetch(cid, a)
            except Exception as e:
                print("skip", chain, a, str(e)[:60]); continue
            srcs = d.get("sources") or {}
            if not srcs:
                continue
            used.append((chain, a, len(srcs)))
            for path, v in srcs.items():
                dst = os.path.join(root, path)
                os.makedirs(os.path.dirname(dst), exist_ok=True)
                with open(dst, "w") as f:
                    f.write(v.get("content", ""))
                n_files += 1
            cs = (d.get("compilation") or {}).get("compilerSettings") or {}
            for r in (cs.get("remappings") or []):
                remaps.add(r)
    if n_files == 0:
        sys.exit("no sources fetched")
    # src dir detection
    tops = {}
    for dp, _, fns in os.walk(root):
        rel = os.path.relpath(dp, root)
        top = rel.split(os.sep)[0]
        for fn in fns:
            if fn.endswith(".sol"):
                tops[top] = tops.get(top, 0) + 1
    for pref in ("contracts", "src", "project", "core", "solidity"):
        if pref in tops and pref not in ("lib", "node_modules"):
            src = pref; break
    else:
        src = max(((k, v) for k, v in tops.items() if k not in ("lib", "node_modules")), key=lambda x: x[1])[0]
    # forge-std lib
    os.makedirs(os.path.join(root, "lib"), exist_ok=True)
    fs = os.path.join(root, "lib", "forge-std")
    if not os.path.exists(fs) and os.path.isdir(FORGE_STD):
        os.symlink(FORGE_STD, fs)
    open(os.path.join(root, "remappings.txt"), "w").write("\n".join(sorted(remaps)) + "\n")
    open(os.path.join(root, "foundry.toml"), "w").write(
        f"[profile.default]\nsrc = '{src}'\ntest = 'test'\nout = 'out'\nlibs = [\"lib\"]\nevm_version = 'cancun'\noptimizer = true\noptimizer_runs = 500\n"
    )
    os.makedirs(os.path.join(root, "test"), exist_ok=True)
    print(f"target {slug}: files={n_files} addrs={len(used)} src={src} tops={tops}")


if __name__ == "__main__":
    main()
