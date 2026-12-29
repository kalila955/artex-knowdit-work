#!/usr/bin/env python3
"""Triage des specs knowdit : classe chaque hypothese selon l'objectif ARGENT LIVE PRENABLE.

Usage: spec_triage.py <slug> [--limit-chars N]
Sort: triage_<slug>.json + affichage compact.
"""
import json, os, sqlite3, sys, urllib.request

ROOT = "/home/f/bb-work/knowdit"
URL = "http://127.0.0.1:8799/v1/chat/completions"
MODEL = "deepseek-v4-flash"

PROMPT = """Tu tries des hypotheses de bugs (specs) pour un objectif UNIQUE : ARGENT LIVE PRENABLE.
Pour chaque spec, classe-la dans UNE categorie :
- "money" : un attaquant NON PRIVILEGIE peut finir avec un PROFIT NET en $ (capital illimite: flash loans OK). A GARDER.
- "privesc" : un attaquant NON PRIVILEGIE peut OBTENIR un role/une autorite privilégiée par un bug (access-control bypass, init/reinit non protege, upgrade takeover, signature replay, arbitrary call, callback non authentifie, role grant/renounce confusion). A GARDER aussi (peut mener a l'argent).
- "priv" : necessite DEJA un role privilégie (owner/admin/epochUpdater/relayer...) sans contournement public. A JETER.
- "grief" : DoS, griefing, perte pour l'utilisateur, slippage, sans profit pour l'attaquant. A JETER.
- "dup" : meme mecanisme qu'une spec precedente de la liste (indique l'id du original dans why). A JETER.
- "other" : le reste (y compris un mecanisme qui ne vit que dans un contrat auxiliaire/mock et pas dans un contrat reel du projet). A JETER.

Reponds UNIQUEMENT en JSON strict:
{"results":[{"id": <int>, "cls": "money|privesc|priv|grief|dup|other", "conf": 0.0, "why": "court"}]}

SPECS:
"""


def call_llm(prompt, timeout=900):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": 32768, "temperature": 0}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json",
                                                          "Authorization": "Bearer proxy"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        j = json.loads(r.read().decode())
    return j["choices"][0]["message"]["content"]


def main():
    slug = sys.argv[1]
    db = os.path.join(ROOT, "targets", slug, "knowdit.sqlite3")
    c = sqlite3.connect(db)
    rows = c.execute("select id, specification from specification order by id").fetchall()
    lines = []
    for sid, spec in rows:
        try:
            s = json.loads(spec)
        except Exception:
            s = {"summary": spec[:300]}
        setup = (s.get('setup') or {}).get('description', '') if isinstance(s.get('setup'), dict) else ''
        aux = list((s.get('auxiliary_contracts') or {}).keys())
        lines.append(f"[id={sid}] SUMMARY: {s.get('summary', '')[:450]} || SETUP: {setup[:250]} || AUX: {aux}")
    try:
        proj_contracts = [r[0] for r in c.execute("select name from contract")]
    except Exception:
        proj_contracts = []
    head = ("CONTRATS REELS DU PROJET (seuls ceux-ci comptent): " + ", ".join(proj_contracts[:120]) + "\n"
            "Regle: si le mecanisme de l'exploit repose sur un contrat listé dans AUX (auxiliaire/mock) ou absent de la liste ci-dessus, classe 'other'.\n\n")
    res = {}
    CH = 10
    for k in range(0, len(lines), CH):
        chunk = lines[k:k + CH]
        prompt = head + PROMPT + "\n".join(chunk)
        for att in range(4):
            try:
                content = call_llm(prompt)
                if not content:
                    continue
                i = content.find("{")
                j = content.rfind("}")
                if i < 0 or j < 0:
                    continue
                data = json.loads(content[i:j + 1])
                got = {int(r["id"]): r for r in data.get("results", []) if "id" in r}
                if got:
                    res.update(got)
                    break
            except Exception:
                pass
    out = os.path.join(ROOT, f"triage_specs_{slug}.json")
    json.dump({"slug": slug, "results": res}, open(out, "w"), indent=1, ensure_ascii=False)
    from collections import Counter
    print("classes:", Counter(r.get("cls") for r in res.values()))
    keep = sorted(sid for sid in res if res[sid].get("cls") in ("money", "privesc"))
    json.dump({"slug": slug, "results": res, "keep": keep}, open(out, "w"), indent=1, ensure_ascii=False)
    print("KEEP (money|privesc):", keep)
    for sid, _ in rows:
        r = res.get(sid, {})
        print(f"  {sid:3d} {r.get('cls','?'):6s} c={r.get('conf','?')} : {str(r.get('why',''))[:110]}")


if __name__ == "__main__":
    main()
