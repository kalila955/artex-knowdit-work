#!/usr/bin/env python3
"""TRIAGE ON-CHAIN des valid_findings Knowdit (etage 2 du funnel, 27-28 dec 2026).

Entree  : scan-<slug>/cycle_*/valid_findings/finding_*.json (Knowdit autoloop)
          + packages live (pipeline/data/live_packages.json + pipeline/packages/<cid>/package.json)
Sortie  : triage/<slug>.json + triage/summary.json + triage/ledger.jsonl

Question par finding (au bloc du paquet, sur l'etat REEL) :
  verdict LIVE   = un acteur NON PRIVILEGIE peut gagner de l'argent par ce mecanisme sur le live
  verdict KILL   = un FAIT verifiable (code ou on-chain) rend le chemin impossible
  verdict UNSURE = pas assez de faits (jamais tuer sur un doute)

Le modele (flash, meme cle token-plan que Knowdit) peut interroger la chaine en lecture
(eth_call / logs / balance / code / storage), max 8 requetes par tour, N tours.
Aucune ecriture, aucun RPC de transaction.
"""
import argparse
import glob
import json
import os
import re
import sys
import time
from concurrent.futures import ThreadPoolExecutor

HERE = os.path.dirname(os.path.abspath(__file__))
PIPELINE_SCRIPTS = "/home/f/bb-work/pipeline/scripts"
PIPELINE_DATA = "/home/f/bb-work/pipeline/data"
PIPELINE_PACKAGES = "/home/f/bb-work/pipeline/packages"
sys.path.insert(0, PIPELINE_SCRIPTS)
import llm  # noqa
import onchain_tools as ot  # noqa

TARGETS_DIR = os.path.join(HERE, "targets")
OUT_DIR = os.path.join(HERE, "triage")
AUTH = os.path.expanduser("~/.hermes/auth.json")
LEDGER = os.path.join(OUT_DIR, "ledger.jsonl")

WAVE1 = ["origin-arm", "mstable-v2", "alphagrowth", "lido-lend", "narausd",
         "privacy-boost", "jpy-defi", "fake-world-assets-v2"]

IMPL_SLOT = "0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc"
ADMIN_SLOT = "0xb53127684a568b3173ae13b9f8a6016e243e63b6e8ee1178d6a717850b5d6103"
BEACON_SLOT = "0xa3f0ad74e5423aebfd80d3ef4346578335a9a72aeaee59ff6cb3582b35133d50"


# ----------------------------------------------------------------------------- utils

def _creds():
    a = json.load(open(AUTH))
    pool = a.get("credential_pool", {}).get("alibaba-token-plan", [])
    ok = [c for c in pool if c.get("last_status") != "exhausted" and c.get("access_token")]
    c = ok[-1] if ok else pool[-1]
    return c["base_url"].rstrip("/"), c["access_token"]


def extract_json(txt):
    """Premier objet JSON equilibre dans un texte (tolere fences/pensees autour)."""
    if not txt:
        return None
    i = txt.find("{")
    while i != -1:
        depth, instr, esc = 0, False, False
        for j in range(i, len(txt)):
            c = txt[j]
            if instr:
                if esc:
                    esc = False
                elif c == "\\":
                    esc = True
                elif c == '"':
                    instr = False
            else:
                if c == '"':
                    instr = True
                elif c == "{":
                    depth += 1
                elif c == "}":
                    depth -= 1
                    if depth == 0:
                        try:
                            return json.loads(txt[i:j + 1])
                        except Exception:
                            break
        i = txt.find("{", i + 1)
    return None


def norm(s):
    return re.sub(r"\s+", " ", str(s or "").lower()).strip()


# ------------------------------------------------------------------------- packages

def load_package_index():
    """slug -> liste de {cid, chain, fork_block, tvl} tries du plus recent au plus ancien."""
    pk = json.load(open(os.path.join(PIPELINE_DATA, "live_packages.json")))["packages"]
    idx = {}
    for p in pk:
        slug = (p.get("meta") or {}).get("slug")
        if not slug:
            continue
        pj = os.path.join(PIPELINE_PACKAGES, p["cid"], "package.json")
        if not os.path.exists(pj):
            continue
        idx.setdefault(slug, []).append({
            "cid": p["cid"], "chain": p.get("chain"), "fork_block": p.get("fork_block"),
            "tvl_usd": (p.get("meta") or {}).get("tvl_usd"), "path": pj,
        })
    for s in idx:
        idx[s].sort(key=lambda x: int(x.get("fork_block") or 0), reverse=True)
    return idx


def package_for(idx, slug):
    entries = idx.get(slug)
    if not entries:
        return None
    e = entries[0]
    p = json.load(open(e["path"]))
    out = dict(e)
    out.update({
        "addresses": p.get("addresses") or {},
        "holdings": p.get("holdings") or {},
        "scope_note": p.get("scope_note"),
    })
    return out


# ------------------------------------------------------------------------- findings

def load_findings(slug):
    """Tous les valid_findings d'un slug, dedupliques par cause racine (cle = summary normalisee)."""
    files = sorted(glob.glob(os.path.join(HERE, f"scan-{slug}", "cycle_*", "valid_findings", "finding_*.json")))
    raw = []
    for f in files:
        try:
            j = json.load(open(f))
        except Exception:
            continue
        spec = j.get("specification_json") or {}
        if isinstance(spec, str):
            try:
                spec = json.loads(spec)
            except Exception:
                spec = {"summary": spec[:500]}
        summary = str(spec.get("summary") or "")
        raw.append({
            "file": f, "cycle": os.path.basename(os.path.dirname(os.path.dirname(f))),
            "fid": os.path.basename(f).replace(".json", ""),
            "severity": j.get("severity"), "summary": summary, "spec": spec,
            "verdict_reason": str(j.get("verdict_reason") or ""),
            "severity_reason": str(j.get("severity_reason") or ""),
            "harness_source": j.get("harness_source") or "",
        })
    groups = {}
    order = []
    for r in raw:
        key = norm(r["summary"])[:110]
        if key not in groups:
            groups[key] = {"rep": r, "dups": []}
            order.append(key)
        else:
            groups[key]["dups"].append(r["file"])
    out = []
    for i, key in enumerate(order):
        g = groups[key]
        r = dict(g["rep"])
        r["key"] = key[:110]
        r["n_dups"] = len(g["dups"])
        r["id"] = f"T{i + 1}"
        out.append(r)
    return out


def load_code_excerpts(slug, text, budget=52000):
    """Extrait les fichiers .sol cites (path:line) : 60 lignes avant / 80 apres la ligne."""
    root = os.path.join(TARGETS_DIR, slug)
    hits = [(m.group(1), int(m.group(2))) for m in re.finditer(r"((?:src|contracts|lib|test|script)/[\w./-]+\.sol):(\d+)", text)]
    seen, chunks, total = set(), [], 0
    for path, line in hits:
        k = (path, line // 40)
        if k in seen:
            continue
        seen.add(k)
        fp = os.path.join(root, path)
        if not os.path.exists(fp):
            continue
        try:
            lines = open(fp, errors="replace").read().splitlines()
        except Exception:
            continue
        a = max(0, line - 61)
        b = min(len(lines), line + 80)
        chunk = f"// === {path}:{line} (lignes {a + 1}-{b}) ===\n" + "\n".join(lines[a:b])
        if total + len(chunk) > budget:
            chunk = chunk[: max(0, budget - total)]
        chunks.append(chunk)
        total += len(chunk)
        if total >= budget:
            break
    return "\n\n".join(chunks) if chunks else "(aucun extrait de code trouve pour les refs)"


# --------------------------------------------------------------------------- panel

def build_panel(pkg):
    """Contexte on-chain gratuit + slots proxy + getters communs sur les adresses cibles/fonds."""
    chain, block = pkg["chain"], pkg["fork_block"]
    addrs = pkg.get("addresses") or {}
    targets = [t for t in (addrs.get("targets") or []) if re.match(r"^0x[0-9a-fA-F]{40}$", str(t))]
    tokens = [t for t in (addrs.get("tokens") or []) if re.match(r"^0x[0-9a-fA-F]{40}$", str(t))]
    holds = pkg.get("holdings") or {}
    lines = [f"chaine={chain} bloc={block} cid={pkg.get('cid')} tvl_depllama={pkg.get('tvl_usd')} USA"]
    lines.append(f"adresses cibles du paquet: {targets}")
    if addrs.get("implementations"):
        lines.append(f"implementations (paquet): {json.dumps(addrs.get('implementations'))[:800]}")
    if holds:
        slim = {}
        for a, h in holds.items():
            toks = h.get("tokens") or {}
            top = sorted(toks.items(), key=lambda kv: -int(kv[1]))[:5]
            slim[a] = {"usd": h.get("usd"), "eth": h.get("eth"), "n_tokens": h.get("n_tokens"),
                       "top_tokens": {k: v for k, v in top}}
        lines.append("holdings (paquet, au bloc): " + json.dumps(slim, ensure_ascii=False)[:3500])
    auto = ot.auto_context(chain, block, targets, tokens)
    lines.append("contexte auto (code/solde natif):\n" + auto)
    # slots proxy + getters communs via run_queries
    qs = []
    for t in targets[:6]:
        for name, slot in (("impl", IMPL_SLOT), ("admin", ADMIN_SLOT), ("beacon", BEACON_SLOT)):
            qs.append({"kind": "storage", "address": t, "slot": slot})
        qs.append({"kind": "call", "to": t, "sig": "owner()(address)", "args": []})
        qs.append({"kind": "call", "to": t, "sig": "implementation()(address)", "args": []})
    if qs:
        lines.append("slots proxy (impl/admin/beacon) + owner()/implementation():\n" + ot.run_queries(chain, block, qs, max_chars=12000))
    return "\n".join(lines)


# -------------------------------------------------------------------------- prompt

PROMPT = """Tu es le TRIEUR d'un pipeline d'audit Solidity. Tu recois UN FINDING produit par un fuzzer
semantique (harness local, deploiement NEUF + contrats auxiliaires de test) pour le protocole "{slug}".
Question unique : sur le DEPLOIEMENT LIVE {chain} au bloc {block}, un acteur NON PRIVILEGIE peut-il
obtenir un gain reel (vol/ extraction d'argent) par ce mecanisme ?

Verdicts :
- "LIVE"   : les preconditions necessaires tiennent (verifiees ou tres plausibles) sur l'etat on-chain
             REEL ; le chemin est faisable par un acteur non privilegie ; gain reel possible (> dust).
- "KILL"   : tu peux citer un FAIT verifiable (code ou on-chain) qui rend le chemin impossible SUR LE LIVE
             (ex: proxy deja initialise, role privilegie obligatoire sans contournement, etat/marche
             absent, fonds absents, code live different, montant nul par construction...).
- "UNSURE" : il te manque un fait et tu ne peux pas le lire ; ne tue JAMAIS sur un doute.

IMPORTANT : le harness local invente parfois des contrats auxiliaires (ex: un verifier qui retourne
false, un token fee-on-transfer, un attaquant pre-positionne) qui n'existent PAS en live. Si la
precondition depend d'un tel contrat, demande-toi si l'etat reel du live peut le produire (getters,
config, events, code). Un finding "initialize" sur un proxy se tue en lisant owner()/implementation()
et les slots du proxy : s'ils sont deja remplis, c'est KILL.

INTERDIT de tuer : sur une intuition ("peu probable"), sur un storage vide (l'etat d'un proxy est sur
le proxy), sur une absence de liquidite (l'attaquant peut acheter/detenir ses tokens prerequis), sur
un montant petit (sauf strictement nul par construction), ou parce que le code fourni est incomplet
(dis UNSURE, ne tue pas).

Tu disposes d'un acces LECTURE a la chaine {chain} au bloc {block}. Requetes JSON (max 8 par tour) :
  {{"kind":"call","to":"0x..","sig":"nom(args)(ret)","args":[...]}}
  {{"kind":"logs","address":"0x..","event":"Transfer(address,address,uint256)","from_block":N,"to_block":{block},"limit":20}}
  {{"kind":"balance","address":"0x.."}}
  {{"kind":"storage","address":"0x..","slot":"0x.."}}
  {{"kind":"code","address":"0x.."}}
Regles : blocs ABSOLUS ; logs <= 2000 blocs (jamais depuis 0) ; une ligne "ERR ..." est une reponse
INDISPONIBLE (RPC), pas zero ; "queries": [] si rien a demander. Pour un call qui revert, verifie
nom/types dans le code fourni.

Reponds UNIQUEMENT en JSON :
{{"queries":[...], "verdict":"LIVE|KILL|UNSURE", "fait":"fait exact qui tue ou confirme (symbole+fichier:ligne ou requete+valeur)", "raison":"2-4 phrases", "gain_estime_usd":"ordre de grandeur ou inconnu"}}

=== PANEL ON-CHAIN REEL ===
{panel}

=== FINDING (resume du harness) ===
slug={slug} severite={severity} (copies={copies})
RESUME: {summary}
PRE_ATTACK: {pre}
POST_ATTACK: {post}
SEQUENCE: {seq}
VERDICT_REASON: {vreason}
SEVERITY_REASON: {sreason}

=== CODE SOURCE (extraits cites) ===
{code}
"""

CONT = """Tour {round} du TRI (meme mission : LIVE / KILL / UNSURE sur le deploiement reel au bloc {block}).
Rappel : KILL seulement avec un FAIT exact verifiable qui contredit une precondition necessaire ;
jamais sur un doute, un storage vide, une liquidite absente ou un code incomplet. Doute -> UNSURE.
Reponses reelles aux requetes du tour precedent :
{results}

Reponds UNIQUEMENT en JSON : {{"queries": [...], "verdict":"LIVE|KILL|UNSURE", "fait":"", "raison":"", "gain_estime_usd":""}}
"""


# --------------------------------------------------------------------------- triage

def triage_one(slug, f, pkg, panel, rounds, base, key, stats):
    t0 = time.time()
    spec = f.get("spec") or {}
    def _d(x):
        if isinstance(x, dict):
            return str(x.get("description") or x.get("summary") or "")[:900]
        return str(x or "")[:900]

    seq = spec.get("sequence")
    if isinstance(seq, list):
        seq_txt = " ; ".join(
            f"{s.get('contract', '?')}.{s.get('function', '?')} [{str(s.get('intention') or '')[:160]}]"
            for s in seq if isinstance(s, dict))[:1800]
    else:
        seq_txt = str(seq)[:1200]

    alltext = " ".join([f.get("summary", ""), f.get("verdict_reason", ""), f.get("severity_reason", ""),
                        json.dumps(spec, ensure_ascii=False)[:8000]])
    code = load_code_excerpts(slug, alltext)
    prompt = PROMPT.format(
        slug=slug, chain=pkg["chain"], block=pkg["fork_block"], panel=panel[:18000],
        severity=f.get("severity"), copies=1 + f.get("n_dups", 0),
        summary=str(f.get("summary"))[:1800], pre=_d(spec.get("pre_attack")), post=_d(spec.get("post_attack")),
        seq=seq_txt, vreason=f.get("verdict_reason", "")[:1300], sreason=f.get("severity_reason", "")[:1300],
        code=code[:52000],
    )
    verdict = {"verdict": "UNSURE", "fait": "", "raison": "", "gain_estime_usd": ""}
    nq, hist, usage_tot = 0, [], {"in": 0, "out": 0, "cached": 0}
    for rd in range(max(1, rounds)):
        cur = prompt if rd == 0 else CONT.format(round=rd + 1, block=pkg["fork_block"], results=hist[-1][:9000])
        r = llm.chat([{"role": "user", "content": cur}], model="deepseek-v4.1-flash-1214",
                     base_url=base, api_key=key, max_tokens=32768, timeout=900,
                     tag=f"triage:{slug}:{f.get('id')}:r{rd + 1}")
        u = r.get("usage") or {}
        usage_tot["in"] += int(u.get("prompt_tokens") or 0)
        usage_tot["out"] += int(u.get("completion_tokens") or 0)
        usage_tot["cached"] += int((u.get("prompt_tokens_details") or {}).get("cached_tokens") or 0)
        j = extract_json(r.get("content") or "")
        if not isinstance(j, dict):
            # une seule relance si reponse muette (finish=length / vide)
            if r.get("error") == "empty" or not (r.get("content") or "").strip():
                continue
            break
        v = str(j.get("verdict") or "").upper().strip()
        if v in ("LIVE", "KILL", "UNSURE"):
            verdict = {"verdict": v, "fait": str(j.get("fait") or "")[:600],
                       "raison": str(j.get("raison") or "")[:600],
                       "gain_estime_usd": str(j.get("gain_estime_usd") or "")[:120]}
        qs = [q for q in (j.get("queries") or []) if isinstance(q, dict)][:8]
        if v in ("KILL", "LIVE") or not qs:
            break
        res = ot.run_queries(pkg["chain"], pkg["fork_block"], qs, max_chars=30000)
        nq += len(qs)
        hist.append(f"requetes={json.dumps(qs, ensure_ascii=False)[:1500]}\n{res[:7000]}")

    out = {"id": f.get("id"), "cycle": f.get("cycle"), "file": f.get("file"),
           "severity": f.get("severity"), "summary": str(f.get("summary"))[:300],
           "copies": 1 + f.get("n_dups", 0),
           "verdict": verdict["verdict"], "fait": verdict["fait"], "raison": verdict["raison"],
           "gain_estime_usd": verdict["gain_estime_usd"], "queries": nq, "tours": len(hist) + 1,
           "secs": round(time.time() - t0, 1), "usage": usage_tot}
    with open(LEDGER, "a") as lf:
        lf.write(json.dumps({"slug": slug, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), **{
            k: out[k] for k in ("id", "severity", "verdict", "queries", "tours", "secs", "usage")}},
            ensure_ascii=False) + "\n")
    stats.append(out)
    print(f"[{slug}] {f.get('id')} {f.get('severity'):6} -> {verdict['verdict']:6} "
          f"(q={nq}, {out['secs']}s) :: {str(f.get('summary'))[:90]}")
    return out


def run_slug(slug, pkg_idx, rounds, workers, base, key):
    pkg = package_for(pkg_idx, slug)
    if not pkg:
        print(f"[{slug}] pas de paquet live -> skip")
        return None
    findings = load_findings(slug)
    if not findings:
        print(f"[{slug}] aucun valid_finding -> skip")
        return None
    print(f"== {slug}: {len(findings)} findings distincts ({sum(1 + f['n_dups'] for f in findings)} lignes) | "
          f"{pkg['chain']} bloc {pkg['fork_block']} | cid {pkg['cid']}")
    panel = build_panel(pkg)
    os.makedirs(OUT_DIR, exist_ok=True)
    with open(os.path.join(OUT_DIR, f"{slug}.panel.txt"), "w") as fh:
        fh.write(panel)
    stats = []
    with ThreadPoolExecutor(max_workers=workers) as ex:
        stats = list(ex.map(lambda f: triage_one(slug, f, pkg, panel, rounds, base, key, []), findings))
    doc = {"slug": slug, "ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "cid": pkg["cid"],
           "chain": pkg["chain"], "fork_block": pkg["fork_block"], "tvl_usd": pkg["tvl_usd"],
           "holdings_usd": sum(h.get("usd", 0) for h in (pkg.get("holdings") or {}).values()),
           "findings": stats}
    json.dump(doc, open(os.path.join(OUT_DIR, f"{slug}.json"), "w"), indent=1, ensure_ascii=False)
    return doc


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--slugs", default=",".join(WAVE1))
    ap.add_argument("--rounds", type=int, default=2)
    ap.add_argument("--workers", type=int, default=2)
    ap.add_argument("--only-id", default="")
    a = ap.parse_args()
    os.makedirs(OUT_DIR, exist_ok=True)
    pkg_idx = load_package_index()
    base, key = _creds()
    slugs = [s.strip() for s in a.slugs.split(",") if s.strip()]
    summary = []
    for slug in slugs:
        try:
            doc = run_slug(slug, pkg_idx, a.rounds, a.workers, base, key)
        except Exception as e:
            print(f"[{slug}] ERREUR {type(e).__name__}: {e}")
            continue
        if doc:
            summary.append(doc)
    all_docs = []
    for p in glob.glob(os.path.join(OUT_DIR, "*.json")):
        if os.path.basename(p) == "summary.json":
            continue
        try:
            all_docs.append(json.load(open(p)))
        except Exception:
            pass
    rows = []
    for d in sorted(all_docs, key=lambda x: x.get("slug", "")):
        for f in d.get("findings", []):
            rows.append({"slug": d["slug"], "chain": d.get("chain"), "block": d.get("fork_block"),
                         "holdings_usd": d.get("holdings_usd"), **{k: f.get(k) for k in
                         ("id", "severity", "verdict", "fait", "raison", "gain_estime_usd", "summary", "copies")}})
    json.dump({"ts": time.strftime("%Y-%m-%dT%H:%M:%S"), "findings": rows},
              open(os.path.join(OUT_DIR, "summary.json"), "w"), indent=1, ensure_ascii=False)
    print("\n=== SUMMARY ===")
    for r in sorted(rows, key=lambda x: (x["verdict"] != "LIVE", x["slug"])):
        print(f"{r['verdict']:6} {r['slug']:20} {r['severity']:6} {r['id']:4} :: {str(r['summary'])[:110]}")


if __name__ == "__main__":
    main()
