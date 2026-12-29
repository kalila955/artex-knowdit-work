#!/usr/bin/env python3
"""Garde seulement certaines specs (par id) dans la DB projet, apres backup.

IMPORTANT : ne supprime JAMAIS une spec qui porte un valid_finding.
Le triage (spec_triage) classe parfois en 'dup'/'other'/'grief' des specs qui
ont deja produit un ValidFinding en autoloop : les supprimer effacait le finding.
Ces specs sont donc gardees de force et archivees dans rescued_valid_findings_*.json.

Usage: spec_prune.py <slug> <id,id,...>
"""
import json
import os
import shutil
import sqlite3
import sys
import time

ROOT = "/home/f/bb-work/knowdit"


def main():
    slug = sys.argv[1]
    keep = sorted(int(x) for x in sys.argv[2].split(",") if x.strip())
    db = os.path.join(ROOT, "targets", slug, "knowdit.sqlite3")
    bak = db + ".bak_triage_" + time.strftime("%Y%m%d_%H%M%S")
    shutil.copy2(db, bak)
    c = sqlite3.connect(db)
    before = c.execute("select count(*) from specification").fetchone()[0]

    # --- protection : toute spec portant un valid_finding est gardee ---
    protected = sorted(
        {
            r[0]
            for r in c.execute(
                "select distinct r.spec_id from reflection r "
                "join valid_finding v on v.reflection_id = r.id"
            )
        }
    )
    extra = [s for s in protected if s not in keep]
    if extra:
        print(f"PROTECT: {len(extra)} spec(s) avec valid_finding gardee(s) de force: {extra}")
        marks = ",".join("?" for _ in extra)
        rows = c.execute(
            "select r.id, r.run_id, r.spec_id, r.result, v.severity, v.severity_reason "
            f"from reflection r join valid_finding v on v.reflection_id = r.id "
            f"where r.spec_id in ({marks})",
            extra,
        ).fetchall()
        arch = os.path.join(
            ROOT, f"rescued_valid_findings_{slug}_{time.strftime('%Y%m%d_%H%M%S')}.json"
        )
        with open(arch, "w") as f:
            json.dump(
                [
                    dict(
                        zip(
                            ["reflection_id", "run_id", "spec_id", "result", "severity", "severity_reason"],
                            r,
                        )
                    )
                    for r in rows
                ],
                f,
                indent=1,
            )
        print(f"  archive: {arch} ({len(rows)} finding(s))")
        keep = sorted(set(keep) | set(extra))

    q = ",".join(str(i) for i in keep)
    rowids = [r[0] for r in c.execute("select id from specification")]
    deleted = [i for i in rowids if i not in keep]
    if deleted:
        dq = ",".join(str(i) for i in deleted)
        # nettoyage des tables dependantes (reflections, code_gen, valid_finding, reviews...)
        for sql in (
            f"delete from valid_finding where reflection_id in (select id from reflection where spec_id in ({dq}))",
            f"delete from finding_review where reflection_id in (select id from reflection where spec_id in ({dq}))",
            f"delete from reflection where spec_id in ({dq})",
            f"delete from harness_run where code_id in (select id from code_gen where spec_id in ({dq}))",
            f"delete from code_gen where spec_id in ({dq})",
            f"delete from specification_regen where spec_id in ({dq})",
            f"delete from code_gen_regen where spec_id in ({dq})",
        ):
            try:
                c.execute(sql)
            except Exception:
                pass
    c.execute(f"delete from specification where id not in ({q})")
    c.commit()
    after = c.execute("select count(*) from specification").fetchone()[0]
    print(f"{slug}: specs {before} -> {after} (keep {keep}); backup {bak}")


if __name__ == "__main__":
    main()
