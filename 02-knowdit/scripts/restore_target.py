#!/usr/bin/env python3
"""Restore a Sourcify-flattened package (pipeline/packages/live-*) into a compilable Foundry project.

Usage: restore_target.py <package_dir> <out_dir> [--slug NAME]
"""
import json, os, shutil, sys, subprocess

def main():
    pkg = sys.argv[1]
    out = sys.argv[2]
    srcroot = os.path.join(pkg, "src")
    addrs = [a for a in os.listdir(srcroot) if os.path.isdir(os.path.join(srcroot, a))]
    if os.path.exists(out):
        shutil.rmtree(out)
    os.makedirs(out)
    misses = 0
    allfiles = []
    remap_all = []
    for a in addrs:
        sj = os.path.join(srcroot, a, "_sourcify.json")
        if not os.path.exists(sj):
            continue
        d = json.load(open(sj))
        files = d.get("files", [])
        for p in files:
            flat = p.replace("@", "_").replace("/", "_")
            s = os.path.join(srcroot, a, flat)
            if not os.path.exists(s):
                misses += 1
                continue
            dst = os.path.join(out, p)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            shutil.copy(s, dst)
            allfiles.append(p)
        remap_all += d["compilation"]["compilerSettings"].get("remappings", [])
    open(os.path.join(out, "remappings.txt"), "w").write("\n".join(sorted(set(remap_all))))
    tops = sorted({p.split("/")[0] for p in allfiles})
    # pick main src dir: prefer contracts/src/project; else top with most .sol excluding deps
    deps = {"node_modules", "lib", "@openzeppelin", "@prb", "@uniswap", "@chainlink"}
    cand = [t for t in tops if t not in deps]
    from collections import Counter
    cnt = Counter(p.split("/")[0] for p in allfiles if p.split("/")[0] in cand)
    if "contracts" in tops:
        src = "contracts"
    elif "src" in tops:
        src = "src"
    elif "project" in tops:
        src = "project"
    elif cnt:
        src = cnt.most_common(1)[0][0]
    else:
        src = tops[0] if tops else "src"
    libs = [t for t in ("node_modules", "lib") if t in tops]
    toml = f"""[profile.default]
src = '{src}'
test = 'test'
out = 'out'
libs = {json.dumps(libs)}
evm_version = 'cancun'
optimizer = true
optimizer_runs = 500
"""
    open(os.path.join(out, "foundry.toml"), "w").write(toml)
    os.makedirs(os.path.join(out, "test"), exist_ok=True)
    # forge-std lib symlink for tests
    if os.path.isdir(os.path.join(out, "lib")):
        dst = os.path.join(out, "lib", "forge-std")
        if not os.path.exists(dst):
            os.symlink("/home/f/bb-work/harness/lib/forge-std", dst)
    print(f"{out}: files={len(allfiles)} misses={misses} tops={tops} src={src} libs={libs}")

if __name__ == "__main__":
    main()
