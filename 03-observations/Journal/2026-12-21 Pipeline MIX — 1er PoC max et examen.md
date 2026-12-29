---
tags: [journal, pipeline, mix, poc]
created: 2026-12-21
---

# 2026-12-21 — Pipeline MIX : premier PoC max et examen

## Ce qui a été fait
- Pipeline MIX complète (FULL) : kickoff → findex → bible → 6 agents Pashov → réfuteur → invengine (invariants Foundry) → ItyFuzz → Medusa → revue → PROOF → validate.
- Noms fixés : FULL / PROOF / CAB (voir [[Pipeline MIX — banc, résultats et état (déc 2026)]]).
- PROOF vtswaphook (arbitrum, bloc 446382719) : cycle exact-output → exact-input sur le PoolManager V4, boucle + les deux directions →
  **4 874 766 vATH (99 % de la réserve VT)**, avant 0, forge [PASS], hard=[], flags=[], valid=True.
  - avant : 50 187 vATH (ancien CAB H1), puis 2 847 531 vATH (baseline).
  - théorique ~12,7 k$ au prix du pool (liquidité faible) ; 108 % de la jambe vATH du hack (4,5 M vATH + 2 M ATH).
  - fichier : `runs/2026-03-28-vtswaphook/proof_MAX_4874766vATH.sol` (sha256 a074645c…), valid : `runs/_baselines/valid_proof_max_4874766.json`.
- FULL sur 2 cas :
  - dlmc (bsc) : valid=True mais faible/entaché — 450 USDT (0,2 % du hack réel 222 600 $), bug du cooldown `sellTokenDaoMember`, flags prank(membre)+warp.
  - verus (mainnet) : échec (NO PROFIT / timeout forge).
- Corrections de pipeline : linter (prank tiers interdit, assertion de gain, vm.deal gas), prompt « rentable puis maximisé », anvil local, retry réseau LLM, retry « pas de code », réfuteur en drapeaux, revue souple, prove-top 3, preuves en parallèle, étages en parallèle, medusa branché.
- sharwa-finance lancé en FULL parallèle (en cours à 01:56).

## Règles de travail retenues
- Demander avant de lancer un run.
- 1 protocole à la fois tant qu'on n'a pas validé un PoC ≥ 50 % du hack réel.
- Un faux négatif de détection coûte plus cher qu'un test en trop.
- Toujours figer un PoC validé (copie + sha256) avant de relancer.

## Prochaine étape
- Attendre sharwa ; si seuil 50 % atteint (16 425 $) → continuer la série ; sinon itérer une brique à la fois.
