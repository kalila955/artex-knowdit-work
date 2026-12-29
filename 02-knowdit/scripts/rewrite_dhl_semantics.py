#!/usr/bin/env python3
"""Reecrit name/definition/description des semantiques importees de DeFiHackLabs dans knowdit_money.db
pour qu'elles soient matchables par le mapper (nom de pattern generique, definition claire)."""
import json, sqlite3, urllib.request
from concurrent.futures import ThreadPoolExecutor

DB = "/home/f/bb-work/knowdit/knowdit_money.db"
URL = "http://127.0.0.1:8799/v1/chat/completions"
MODEL = "deepseek-v4-flash"
BATCH = 15

PROMPT = """Pour chaque hack DeFi ci-dessous (id, root cause, description), ecris en ANGLAIS :
- name: nom court et GENERIQUE du pattern de vulnerabilite (<=90 chars, pas de nom de protocole) ex: "Missing access control on swap callback", "Stale oracle price used for liquidation", "Signature replay across chains".
- definition: 1-2 phrases definissant la classe de bug.
- description: comment l'attaque fonctionne (2-4 phrases, mecanisme generique).
Reponds UNIQUEMENT en JSON: {"results":[{"id":<int>,"name":"...","definition":"...","description":"..."}]}

HACKS:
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
    rows = c.execute("""select s.id, s.name, f.root_cause, f.description
                        from semantic_node s
                        join semantic_finding_link l on l.semantic_node_id = s.id
                        join audit_finding f on f.id = l.audit_finding_id
                        where l.evidence like '%DeFiHackLabs%'
                        order by s.id""").fetchall()
    print("DHL semantics:", len(rows), flush=True)
    batches = [rows[i:i + BATCH] for i in range(0, len(rows), BATCH)]

    def do(b):
        lines = [f"[{r[0]}] NAME: {r[1]} || ROOT: {(r[2] or '')[:300]} || DESC: {(r[3] or '')[:400]}" for r in b]
        p = PROMPT + "\n".join(lines)
        for att in range(3):
            try:
                t = call(p)
                i = t.find("{"); j = t.rfind("}")
                d = json.loads(t[i:j + 1])
                res = {int(x["id"]): x for x in d.get("results", []) if "id" in x}
                if res: return res
            except Exception as e:
                print("retry", str(e)[:70], flush=True)
        return {}

    out = {}
    with ThreadPoolExecutor(max_workers=4) as ex:
        futs = [ex.submit(do, b) for b in batches]
        for f in futs:
            out.update(f.result())
            print("done batch, total", len(out), flush=True)
    n = 0
    for sid, r in out.items():
        if r.get("name"):
            c.execute("update semantic_node set name=?, definition=?, description=? where id=?",
                      (str(r.get("name"))[:300], str(r.get("definition"))[:1000], str(r.get("description"))[:4000], sid))
            n += 1
    c.commit()
    print("updated", n, "of", len(rows))


if __name__ == "__main__":
    main()
