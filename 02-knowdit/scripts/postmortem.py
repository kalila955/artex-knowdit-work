#!/usr/bin/env python3
"""Post-mortem d'une passe knowdit pour une cible : que s'est-il passe, pourquoi (pas) de finding.

Usage: python3 postmortem.py <slug> [--full]
"""
import json, os, sqlite3, sys

ROOT = "/home/f/bb-work/knowdit"


def cols(c, t):
    return [r[1] for r in c.execute(f"pragma table_info({t})")]


def count(c, t):
    try:
        return c.execute(f"select count(*) from {t}").fetchone()[0]
    except Exception:
        return -1


def main():
    slug = sys.argv[1]
    full = "--full" in sys.argv
    db = os.path.join(ROOT, "targets", slug, "knowdit.sqlite3")
    if not os.path.exists(db):
        sys.exit(f"no db {db}")
    c = sqlite3.connect(db)
    q = lambda s, *a: c.execute(s, a).fetchall()
    print(f"### POST-MORTEM {slug}")
    print("tables:", {t: count(c, t) for t in ("project_semantic", "semantic_matched", "historical_semantic",
                                               "specification", "code_gen", "harness_run", "reflection", "valid_finding")})
    # extracted semantics
    for row in q("select name from project_semantic limit 30"):
        print("  sem:", row[0][:120])
    # matches strength
    try:
        print("matches by strength:", q("select strength, count(*) from semantic_matched group by strength"))
    except Exception:
        pass
    # specs
    try:
        specs = q("select id, substr(specification,1,180) from specification")
        print(f"specs: {len(specs)}")
        for r in specs[:30]:
            print("  spec", r[0], ":", (r[1] or "").replace("\n", " ")[:160])
    except Exception as e:
        print("spec err", e)
    # code_gen status
    try:
        for r in q("select id, spec_id, status, substr(final_reason,1,160) from code_gen"):
            print("  codegen", r[0], "spec", r[1], r[2], "|", (r[3] or "").replace("\n", " ")[:150])
    except Exception as e:
        print("cg err", e)
    # harness runs
    try:
        runs = q("select id, code_id, kind, exit_code, violated, duration_ms from harness_run")
        print("runs:", len(runs), "violated:", sum(1 for r in runs if r[4]))
        for r in runs:
            if r[4] or (full):
                print("  run", r)
        if not any(r[4] for r in runs):
            # show stderr snippets for failed runs
            for r in q("select id, substr(stderr,1,200) from harness_run where exit_code != 0 limit 5"):
                print("  run-err", r[0], (r[1] or "").replace("\n", " ")[:180])
    except Exception as e:
        print("run err", e)
    # reflections
    try:
        for r in q("select id, run_id, spec_id, result, substr(reason,1,200) from reflection"):
            print("  refl", r[0], "run", r[1], "spec", r[2], r[3], "|", (r[4] or "").replace("\n", " ")[:180])
    except Exception as e:
        print("refl err", e)
    # valid findings
    try:
        for r in q("select id, reflection_id, severity, substr(severity_reason,1,200) from valid_finding"):
            print("  VALID_FINDING", r)
    except Exception as e:
        print("vf err", e)


if __name__ == "__main__":
    main()
