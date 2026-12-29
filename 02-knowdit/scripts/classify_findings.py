#!/usr/bin/env python3
"""Classe les findings historiques de la KG (knowdit.db.audit_finding) en MONEY (1) ou NON-MONEY (0).

Sortie: finding_money_class.json {id: 0|1}
"""
import json, sqlite3, sys, urllib.request
from concurrent.futures import ThreadPoolExecutor

DB = "/home/f/bb-work/knowdit/knowdit.db"
OUT = "/home/f/bb-work/knowdit/finding_money_class.json"
URL = "http://127.0.0.1:8799/v1/chat/completions"
MODEL = "deepseek-v4-flash"
BATCH = 50

PROMPT = """Trie des findings d'audit. Pour chacun (étiqueté [id]), dis s'il est de classe MONEY :
MONEY (m=1) = un attaquant NON PRIVILEGIE (sans rôle) peut en tirer un gain NET en argent/tokens :
voler/drainer des fonds, retirer plus que dû, gonfler des shares/parts rachetables en $, minter des
tokens sans dépôt, contourner un paiement, etc. (capital illimité, flash loans OK). OU un bug qui
permet d'OBTENIR un rôle privilégié (access-control bypass, init non protégé, upgrade takeover,
signature replay, arbitrary call) et ainsi accéder aux fonds.
NON-MONEY (m=0) = tout le reste : DoS, griefing, liveness, events, paramètres admin, typo, frais
perdues sans gain attaquant, slippage utilisateur, dust, état hypothétique, bug exigeant déjà un rôle.

Réponds UNIQUEMENT en JSON: {"results":[{"id": <int>, "m": 1 ou 0}]} (une entrée par finding). Sois très concis, pas d'explication.

FINDINGS:
"""


def call(prompt):
    body = json.dumps({"model": MODEL, "messages": [{"role": "user", "content": prompt}],
                       "max_tokens": 32768, "temperature": 0}).encode()
    req = urllib.request.Request(URL, data=body, headers={"Content-Type": "application/json", "Authorization": "Bearer proxy"})
    with urllib.request.urlopen(req, timeout=900) as r:
        j = json.loads(r.read().decode())
    return j["choices"][0]["message"]["content"]


def main():
    c = sqlite3.connect(DB)
    rows = c.execute("select id, severity, title, root_cause from audit_finding order by id").fetchall()
    batches = [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]
    print("findings", len(rows), "batches", len(batches), flush=True)

    def do(b):
        lines = [f"[{r[0]}] ({r[1]}) {r[2]} — {(r[3] or '')[:450]}" for r in b]
        prompt = PROMPT + "\n".join(lines)
        for att in range(2):
            try:
                txt = call(prompt)
                i = txt.find("{"); j = txt.rfind("}")
                d = json.loads(txt[i:j + 1])
                m = {int(x["id"]): int(x["m"]) for x in d.get("results", [])}
                if m: return m
            except Exception as e:
                print("retry", str(e)[:80], flush=True)
        return {}

    import time
    out = {}
    try:
        out = {int(k): int(v) for k, v in json.load(open(OUT)).items()}
    except Exception:
        pass
    rows = [r for r in rows if r[0] not in out]
    B2 = 10
    batches = [rows[i:i + B2] for i in range(0, len(rows), B2)]
    print("remaining", len(rows), "batches", len(batches), flush=True)
    with ThreadPoolExecutor(max_workers=6) as ex:
        futs = [ex.submit(do, b) for b in batches]
        for f in futs:
            r = f.result()
            out.update(r)
            json.dump(out, open(OUT, "w"))
            print("saved", len(out), flush=True)
    from collections import Counter
    print("classes:", Counter(out.values()), "total", len(out))
    missing = [r[0] for r in rows if r[0] not in out]
    print("missing:", len(missing))
    if missing:
        json.dump(missing, open(OUT + ".missing", "w"))


if __name__ == "__main__":
    main()
