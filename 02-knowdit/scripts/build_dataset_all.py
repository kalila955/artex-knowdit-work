#!/usr/bin/env python3
"""Build a C4-style out_train dataset for knowdit from ALL code-423n4 repos (2021-2026, Solidity only), resumable."""
import json, os, re, subprocess, sys, urllib.request, html, time, shutil

REPOS = json.load(open("/tmp/c4_repos.json"))
OUT = "/home/f/bb-work/knowdit/out_train"
DL = "/home/f/bb-work/knowdit/dl"
os.makedirs(OUT, exist_ok=True); os.makedirs(DL, exist_ok=True)
for sub in ("audits", "contracts", "reports"):
    os.makedirs(os.path.join(OUT, sub), exist_ok=True)

SKIP_DIRS = {".git", "node_modules", "lib", "out", "cache", "artifacts", "build", "coverage", ".github", "script", "scripts"}
UA = {"User-Agent": "Mozilla/5.0 knowdit-dataset-builder"}
MAN = os.path.join(OUT, "manifest.json")

def strip_html(s):
    s = re.sub(r"(?is)<script.*?</script>|<style.*?</style>", " ", s)
    s = re.sub(r"(?is)<br\s*/?>", "\n", s)
    s = re.sub(r"(?is)</(p|li|h[1-6]|tr|div|pre|code)>", "\n", s)
    s = re.sub(r"(?is)<[^>]+>", " ", s)
    s = html.unescape(s)
    s = re.sub(r"[ \t]+", " ", s)
    s = re.sub(r"\n\s*\n+", "\n\n", s)
    return s.strip()

def fetch_report(slug):
    url = f"https://code4rena.com/reports/{slug}"
    try:
        req = urllib.request.Request(url, headers=UA)
        with urllib.request.urlopen(req, timeout=45) as r:
            page = r.read().decode("utf-8", "replace")
    except Exception as e:
        return None, f"fetch_err {e}"
    m = re.search(r"(?is)<main[^>]*>(.*)</main>", page)
    body = m.group(1) if m else page
    txt = strip_html(body)
    if len(txt) < 500:
        return None, "too_short"
    return txt, None

def main():
    manifest = []
    if os.path.exists(MAN):
        try: manifest = json.load(open(MAN))
        except Exception: manifest = []
    done = {m["repo"] for m in manifest}
    next_id = max((m["cid"] for m in manifest), default=5000) + 1
    cand = [n for n in REPOS if n[:4].isdigit() and len(n) > 7 and n[4] == "-"
            and not n.endswith("-findings") and "mitigation" not in n and "validation" not in n]
    cand.sort()
    todo = [n for n in cand if n not in done]
    print("total candidates", len(cand), "already done", len(done), "todo", len(todo), flush=True)
    for name in todo:
        d = os.path.join(DL, name)
        if not os.path.isdir(os.path.join(d, ".git")):
            if os.path.exists(d): shutil.rmtree(d)
            try:
                r = subprocess.run(["git", "clone", "--depth", "1", "-q",
                                    f"https://github.com/code-423n4/{name}.git", d],
                                   capture_output=True, text=True, timeout=900)
            except Exception as e:
                print("clone exc", name, e, flush=True); continue
            if r.returncode != 0:
                print("clone fail", name, r.stderr[-200:], flush=True); continue
        sol_files = []
        for dp, dns, fns in os.walk(d):
            dns[:] = [x for x in dns if x not in SKIP_DIRS]
            for f in fns:
                if f.endswith(".sol"):
                    sol_files.append(os.path.relpath(os.path.join(dp, f), d))
        if not sol_files:
            print("skip no-sol", name, flush=True); shutil.rmtree(d, ignore_errors=True); continue
        cid = next_id; next_id += 1
        cdir = os.path.join(OUT, "contracts", str(cid))
        for rel in sol_files:
            dst = os.path.join(cdir, rel)
            os.makedirs(os.path.dirname(dst), exist_ok=True)
            try: shutil.copyfile(os.path.join(d, rel), dst)
            except Exception: pass
        report, err = fetch_report(name)
        if report is None:
            print("no report", name, err, flush=True)
            shutil.rmtree(cdir, ignore_errors=True); continue
        with open(os.path.join(OUT, "reports", f"{cid}.md"), "w") as f: f.write(report)
        json.dump({"contestId": cid, "title": name, "slug": name, "startTime": None, "endTime": None,
                   "details": f"Code4rena contest {name}."},
                  open(os.path.join(OUT, "audits", f"{cid}.json"), "w"))
        manifest.append({"cid": cid, "repo": name, "sol": len(sol_files), "report_chars": len(report)})
        json.dump(manifest, open(MAN, "w"), indent=1)
        shutil.rmtree(d, ignore_errors=True)     # free disk
        print("OK", cid, name, "sol", len(sol_files), "report", len(report), flush=True)
    print("DONE total", len(manifest), flush=True)

if __name__ == "__main__":
    main()
