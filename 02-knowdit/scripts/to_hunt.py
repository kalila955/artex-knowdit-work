#!/usr/bin/env python3
"""Pont TRIAGE -> PREUVE : transforme un finding Knowdit trié (LIVE/UNSURE) en hypothèse prove.py.

Usage:
  python3 to_hunt.py --slug lido-lend --id T1
  -> écrit /home/f/bb-work/pipeline/runs/<cid>/hunt_knowdit.json
  -> affiche la commande prove.py à lancer.

Le finding KILL est refusé (pas de preuve à dépenser). Le paquet pipeline du même cid
(pipeline/packages/<cid>) contient déjà les sources Sourcify → prove.py peut tourner tel quel.
"""
import argparse
import json
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
TRIAGE = os.path.join(HERE, "triage")
RUNS = "/home/f/bb-work/pipeline/runs"
REF_RE = re.compile(r"((?:src|contracts|lib|test|script)/[\w./-]+\.sol):(\d+)")


def refs_from(text, limit=14):
    out = []
    for p, l in REF_RE.findall(text or ""):
        s = f"{p}:{l}"
        if s not in out:
            out.append(s)
    return out[:limit]


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slug", required=True)
    ap.add_argument("--id", required=True, help="id triage (T1, T2, ...)")
    ap.add_argument("--out", default="")
    ap.add_argument("--conf", type=float, default=0.0)
    a = ap.parse_args()
    tpath = os.path.join(TRIAGE, f"{a.slug}.json")
    if not os.path.exists(tpath):
        sys.exit(f"pas de triage pour {a.slug} ({tpath})")
    t = json.load(open(tpath))
    f = next((x for x in t.get("findings", []) if x.get("id") == a.id), None)
    if not f:
        sys.exit(f"finding {a.id} inconnu dans {tpath}")
    if f.get("verdict") == "KILL":
        sys.exit(f"{a.slug} {a.id} = KILL (tué au triage) — pas d'hypothèse à prouver")
    vf = json.load(open(f["file"]))
    spec = vf.get("specification_json") or {}
    if isinstance(spec, str):
        try:
            spec = json.loads(spec)
        except Exception:
            spec = {"summary": spec[:500]}
    seq = []
    for s in (spec.get("sequence") or []):
        if isinstance(s, dict):
            seq.append(f"{s.get('contract', '?')}.{s.get('function', '?')}: {str(s.get('intention') or '')[:300]}")
    text = " ".join([str(f.get("summary") or ""), str(f.get("fait") or ""), str(f.get("raison") or ""),
                     str(vf.get("severity_reason") or ""), str(vf.get("verdict_reason") or "")])
    conf = a.conf or (0.75 if f.get("verdict") == "LIVE" else 0.55)
    hyp = {
        "id": f"{a.slug}-{a.id}",
        "titre": str(spec.get("summary") or f.get("summary") or "")[:240],
        "invariant_viole": f"{a.slug}-{a.id}",
        "acteur": "Acteur non privilégié (aucun rôle admin/owner/keeper) ; capital via chemin réel (swap/flash loan) si besoin",
        "preconditions": str((spec.get("pre_attack") or {}).get("description") or "")[:1800],
        "sequence": seq,
        "refs": refs_from(text),
        "impact": str((spec.get("post_attack") or {}).get("description") or "")[:1800],
        "test_minimal": str(spec.get("summary") or f.get("summary") or "")[:1500],
        "confiance": conf,
        "pourquoi_faux_positif": "",
        "source": "knowdit-triage",
        "triage": {"verdict": f.get("verdict"), "fait": f.get("fait", ""), "raison": f.get("raison", ""),
                   "gain_estime_usd": f.get("gain_estime_usd", "")},
        "_flags": [],
    }
    cid = t["cid"]
    out = a.out or os.path.join(RUNS, cid, "hunt_knowdit.json")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    doc = {"hypotheses": []}
    if os.path.exists(out):
        try:
            doc = json.load(open(out))
        except Exception:
            pass
    hyps = [h for h in doc.get("hypotheses", []) if h.get("id") != hyp["id"]]
    hyps.append(hyp)
    doc["hypotheses"] = hyps
    json.dump(doc, open(out, "w"), indent=1, ensure_ascii=False)
    print("écrit", out, f"({len(hyps)} hypothèse(s))")
    print(f"lancer: cd /home/f/bb-work/pipeline && python3 scripts/prove.py --case {cid} "
          f"--hunt {out} --hyp {hyp['id']}")


if __name__ == "__main__":
    main()
