#!/usr/bin/env python3
"""Construit knowdit_money.db = copie de knowdit.db restreinte aux findings classes MONEY."""
import json, os, shutil, sqlite3

ROOT = "/home/f/bb-work/knowdit"
SRC = os.path.join(ROOT, "knowdit.db")
DST = os.path.join(ROOT, "knowdit_money.db")
CLS = os.path.join(ROOT, "finding_money_class.json")


def main():
    cls = json.load(open(CLS))
    money = sorted(int(k) for k, v in cls.items() if int(v) == 1)
    print("money findings:", len(money), "/", len(cls))
    if os.path.exists(DST):
        os.remove(DST)
    shutil.copy2(SRC, DST)
    c = sqlite3.connect(DST)
    c.execute("pragma foreign_keys=off")
    q = ",".join(map(str, money))

    def ex(sql):
        cur = c.execute(sql)
        return cur.rowcount

    print("del audit_finding", ex(f"delete from audit_finding where id not in ({q})"))
    print("del semantic_finding_link", ex(f"delete from semantic_finding_link where audit_finding_id not in ({q})"))
    kept_sem = "select distinct semantic_node_id from semantic_finding_link"
    print("del semantic_node", ex(f"delete from semantic_node where id not in ({kept_sem})"))
    print("del semantic_function", ex(f"delete from semantic_function where semantic_node_id not in ({kept_sem})"))
    print("del audit_finding_category", ex(f"delete from audit_finding_category where audit_finding_id not in ({q})"))
    print("del finding_link_status", ex(f"delete from finding_link_status where audit_finding_id not in ({q})"))
    print("del finding_merge", ex(f"delete from finding_merge where from_finding_id not in ({q}) or to_finding_id not in ({q})"))
    kept_sem2 = "select id from semantic_node"
    print("del semantic_merge", ex(f"delete from semantic_merge where from_semantic_id not in ({kept_sem2}) or to_semantic_id not in ({kept_sem2})"))
    print("del project_finding", ex(f"delete from project_finding where audit_finding_id not in ({q})"))
    print("del project_semantic", ex(f"delete from project_semantic where semantic_node_id not in ({kept_sem2})"))
    c.commit()
    print("remaining: findings", c.execute("select count(*) from audit_finding").fetchone()[0],
          "links", c.execute("select count(*) from semantic_finding_link").fetchone()[0],
          "semantic_node", c.execute("select count(*) from semantic_node").fetchone()[0])
    print("integrity:", c.execute("pragma integrity_check").fetchone())


if __name__ == "__main__":
    main()
