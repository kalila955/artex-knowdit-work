---
tags: [outils, triage, onchain, knowdit, pipeline]
created: 2026-12-27
---

# Triage on-chain (étage 2 du funnel)

Étage entre la **détection** (Knowdit `valid_findings`) et la **preuve** (`prove.py`).
But : tuer les faux positifs et les bugs sans gain **avant** de dépenser des tokens de prover, en lisant l'état réel au bloc du paquet.

## Fichiers
- `~/bb-work/knowdit/triage.py` — le triage (LLM flash + `onchain_tools.py`).
- `~/bb-work/knowdit/to_hunt.py` — pont triage → `prove.py` (hypothèse `hunt_knowdit.json`).
- `~/bb-work/knowdit/triage/<slug>.json` — verdicts par finding (LIVE/KILL/UNSURE, fait, raison, gain estimé).
- `~/bb-work/knowdit/triage/<slug>.panel.txt` — panneau on-chain envoyé au modèle.
- `~/bb-work/knowdit/triage/summary.json` — tous les findings, toutes cibles.
- `~/bb-work/knowdit/triage/ledger.jsonl` — coût par finding (tokens in/out/cached, requêtes, secs).
- `~/bb-work/pipeline/runs/<cid>/hunt_knowdit.json` — hypothèse prête pour `prove.py`.

## Commandes
```bash
cd ~/bb-work/knowdit
# triage d'une ou plusieurs cibles (slugs = noms de scan-<slug> et de packages live)
python3 triage.py --slugs origin-arm,lido-lend --rounds 2 --workers 3

# vérifier le résumé global
python3 - <<'EOF'
import json; rows=json.load(open('triage/summary.json'))['findings']
for r in sorted(rows,key=lambda x:(x['verdict']!='LIVE',x['slug'])): print(r['verdict'],r['slug'],r['severity'],r['summary'][:90])
EOF

# transformer un LIVE/UNSURE en hypothèse prove.py (refuse KILL)
python3 to_hunt.py --slug lido-lend --id T1
cd ~/bb-work/pipeline && python3 scripts/prove.py --case live-2026-12-26-29 \
  --hunt runs/live-2026-12-26-29/hunt_knowdit.json --hyp lido-lend-T1
```

## Comment ça marche
1. **Paquet live** : `live_packages.json` donne `slug → cid/chain/fork_block` ; `packages/<cid>/package.json` donne `addresses` + `holdings` (USD au bloc).
2. **Dédup** des `valid_findings` par cause racine (préfixe du summary normalisé) — le grader Knowdit ne dédupe pas.
3. **Panneau** : code, solde natif, holdings, slots EIP-1967 (impl/admin/beacon), `owner()`, `implementation()` sur chaque cible.
4. **Modèle** (deepseek-v4.1-flash-1214, clé token-plan) : verdict **LIVE / KILL / UNSURE** + ≤ 8 requêtes on-chain par tour (2 tours) via `onchain_tools.run_queries` (eth_call, logs, balance, code, storage).
   - **LIVE** = préconditions vraies (ou très plausibles) sur le live + acteur non privilégié + gain réel.
   - **KILL** = un FAIT vérifiable contredit une précondition nécessaire sur le live.
   - **UNSURE** = pas assez de faits (jamais tuer sur un doute).
5. `to_hunt.py` mappe le finding vers le schéma `prove.py` (`titre`, `preconditions`, `sequence`, `refs`, `impact`, `test_minimal`, `confiance`, `triage`).

## Pièges
- Le harness Knowdit déploie des contrats **auxiliaires** (verifier qui retourne false, token FoT, oracle mock) qui n'existent pas en live : le triage doit vérifier l'état réel, pas la lettre du spec.
- Un proxy a un storage « vide » sur l'implémentation : l'état est sur le proxy.
- Ne jamais KILL sur « pas de liquidité » (l'attaquant peut l'acheter) ni sur un montant petit (sauf zéro par construction).
- `KILL` sur un finding « init front-run » : appeler `owner()` + lire les slots EIP-1967 suffit.
- Les slugs `live_newest` / `live_candidates_*` et les noms de `targets/` peuvent différer (`votre_r` vs `votre`) : vérifier `pipeline/data/live_packages.json`.

## Résultats
Vague 1 (27 déc) : 8 cibles, 30 findings distincts → **19 KILL, 11 UNSURE, 0 LIVE**. Détail et leçons : [[2026-12-27 — Triage on-chain (étage 2) et bilan vague 1]].
