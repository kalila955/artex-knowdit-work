#!/usr/bin/env python3
"""Importe les hacks DHL 2025-2026 (usd>0) dans knowdit_money.db comme audit_finding + semantic_node + liens."""
import json, sqlite3

DB = "/home/f/bb-work/knowdit/knowdit_money.db"
SRC = "/tmp/dhl_usd.json"

CAT2FC = {
    "access-control/permissionless": 3,
    "approval/allowance": 10,
    "oracle/price-manip": 11,
    "token-pair/burn-tax": 17,
    "governance": 3,
    "reentrancy/accounting": 35,
    "signature/replay/init": 26,
    "rounding/precision": 19,
    "other": 11,
}


def main():
    rows = json.load(open(SRC))
    hacks = [r for r in rows if (r.get("usd") or 0) > 0]
    print("hacks to import:", len(hacks))
    c = sqlite3.connect(DB)
    sid = c.execute("select max(id) from semantic_node").fetchone()[0] + 1
    fid = c.execute("select max(id) from audit_finding").fetchone()[0] + 1
    n = 0
    for r in hacks:
        reasons = r.get("reasons") or []
        rc = reasons[0] if reasons else (r.get("lost") or "")
        desc = " | ".join(reasons[:6]) if reasons else (r.get("lost") or "")
        title = f"[HACK {r.get('month')}] {r.get('file','').replace('_exp.sol','')} ({r.get('cat')}) — {r.get('lost','')}"
        c.execute("insert into audit_finding(id,title,severity,root_cause,description,patterns,exploits) values(?,?,?,?,?,?,?)",
                  (fid, title[:500], "High", rc[:1000], desc[:4000], r.get("cat") or "other",
                   f"lost={r.get('lost')}; tx={r.get('tx')}; vuln={r.get('vuln')}; chain={r.get('vchain')}"))
        name = f"{r.get('cat')} — {r.get('file','').replace('_exp.sol','')} ({r.get('month')})"
        definition = (rc or title)[:400]
        c.execute("insert into semantic_node(id,name,definition,description,category) values(?,?,?,?,?)",
                  (sid, name[:300], definition, desc[:4000], "Others"))
        c.execute("insert into semantic_finding_link(semantic_node_id,audit_finding_id,strength,evidence) values(?,?,?,?)",
                  (sid, fid, "High", "imported from DeFiHackLabs 2025-2026 exploit PoC"))
        fc = CAT2FC.get(r.get("cat"), 11)
        try:
            c.execute("insert into audit_finding_category(audit_finding_id,finding_category_id) values(?,?)", (fid, fc))
        except Exception:
            pass
        sid += 1; fid += 1; n += 1
    c.commit()
    print("inserted", n)
    print("audit_finding", c.execute("select count(*) from audit_finding").fetchone()[0],
          "semantic_node", c.execute("select count(*) from semantic_node").fetchone()[0],
          "links", c.execute("select count(*) from semantic_finding_link").fetchone()[0])


if __name__ == "__main__":
    main()
