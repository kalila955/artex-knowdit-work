#!/usr/bin/env python3
"""Injecte la mission 'ARGENT LIVE PRENABLE' dans le ProjectProfile (project_metadata.profile),
que le mapper lit (domain_summary + out_of_scope_notes). Exit 1 si aucun profil (-> en generer un).

Usage: set_mission_profile.py <slug> [--check]
"""
import json, os, sqlite3, sys

ROOT = "/home/f/bb-work/knowdit"
MISSION = (
    "\n\n[AUDIT MISSION — AUTHORITATIVE, supersedes any default framing] Report ONLY paths that end with a "
    "NET PROFIT in $ for an UNPRIVILEGED attacker on the live state at the fork block. Capital is unlimited "
    "(flash loans, own funds, multi-tx allowed). A bug that lets an unprivileged actor OBTAIN a privileged "
    "role/authority (access-control bypass, unprotected init, upgrade takeover, signature replay, arbitrary "
    "call, unauthenticated callback) is IN SCOPE if it can lead to funds. OUT OF SCOPE: privileged-only "
    "issues with no public bypass, DoS/griefing/liveness, user slippage/user-loss-only, missing events, "
    "admin params, typos, dust (<10x gas), hypothetical states."
)


def main():
    slug = sys.argv[1]
    check = "--check" in sys.argv
    db = os.path.join(ROOT, "targets", slug, "knowdit.sqlite3")
    if not os.path.exists(db):
        sys.exit(1)
    c = sqlite3.connect(db)
    r = c.execute("select value from project_metadata where key='profile'").fetchone()
    if not r:
        sys.exit(1)
    if check:
        sys.exit(0)
    d = json.loads(r[0])
    if "AUDIT MISSION" not in (d.get("domain_summary") or ""):
        d["domain_summary"] = (d.get("domain_summary") or "") + MISSION
    oos = d.get("out_of_scope_notes") or ""
    if "OBJECTIVE" not in oos:
        d["out_of_scope_notes"] = (
            "OBJECTIVE (authoritative): only live takeable-money paths for an unprivileged attacker; "
            "everything that cannot end in net $ for the attacker is out of scope. " + oos
        )
    c.execute("update project_metadata set value=? where key='profile'", (json.dumps(d),))
    c.commit()
    print(f"[mission] profile patched for {slug}")


if __name__ == "__main__":
    main()
