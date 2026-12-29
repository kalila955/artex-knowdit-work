# Optimiser la pipeline vers des bugs LIVE MONÉTISABLES

## Constat (146 findings triés, 0 LIVE, 35 UNSURE, 111 KILL)
Répartition approximative des KILL :
- ~40 % chemins **réservés à un rôle** (onlyOwner / OPERATOR / TRADER_ROLE / timelock) : le harness peut appeler n'importe qui, le live non.
- ~20 % **état on-chain contredit** la précondition (proxy déjà initialisé, paused, emergencyStop, slot rempli).
- ~20 % **pas de gain attaquant** (DoS, griefing, read-only, perte pour l'utilisateur lui-même, dilution vers le manager).
- ~15 % **tokens/comportements fictifs** (fee-on-transfer, LEND qui retourne false, réponses RPC inexistantes) : mocks du harness.
- ~5 % autres (préconditions non déclenchables : opérateur, liquidation, etc.).

Cause racine : l'autoloop génère des **contre-exemples d'invariantes dans un harness à mocks** ; il ne raisonne ni l'état live, ni les rôles, ni la profitabilité. Le triage (LLM) fait le filtre à ~10k tokens/finding et laisse 24 % d'UNSURE (souvent RPC en erreur).

## 1. Complétude des sources (le trou le plus coûteux) — IMPLÉMENTÉ sur lido-lend-ctl
- Le package ne contient que les contrats « targets » ; les **contrôleurs / stratégies / oracles qui encadrent les hooks n'étaient pas scannés** (ex. LidoLend : 66 Ko de contrôleur absent → l'autoloop n'a jamais vu `_handleSettle`, `hasBadDebt`, l'activation du collatéral).
- Action : après packaging, crawler les références on-chain (getters `marketController(id)`, `oracle()`, `irm()`, `beacon()`, `implementation()`) → résoudre les impls vérifiées via Sourcify → ajouter au projet target (avec libs + remappings).
- Fait à la main : `targets/lido-lend-ctl` = LidoLend + LidoLendMarketController (13 contrats) + libs ; nouveau scan `scan-lido-lend-ctl`.

## 2. Pré-triage on-chain automatique (avant LLM) — à faire
- **init front-run** : si le finding parle d'`initialize/initializer/reinitializer`, lire `owner()`, slot EIP-1967, `initialized`/`isInitialized` au bloc du package ; si déjà initialisé → KILL auto (0 token). ~15 findings tués pour rien cette nuit.
- **rôles** : extraire du call path toute garde `onlyOwner/onlyRole/checkRole/timelock` ; si présente → tag « privileged » (à confirmer par un humain seulement si le rôle est un contrat public).
- **actifs** : exiger que les tokens du scénario soient ceux du package/des holdings ; rejeter les mocks (`Mock*`, fee-on-transfer) sans équivalent live.

## 3. Harness « fork-first » au lieu de mocks
- Le `prove.py` du pipeline fait déjà des tests fork au bloc réel. Idéal : générer les specs directement contre le fork (adresses réelles, soldes réels, rôles réels) au lieu de redéployer un projet mocké.
- À défaut : le reflect doit exiger que le scénario prouve un **transfert de valeur net vers le caller non privilégié** (gain chiffré en token de prêt), sinon « expected_violation ».

## 4. Triage : fiabilité RPC + auto-résolution des UNSURE
- 35/146 = 24 % d'UNSURE, presque tous dus à des `eth_call` en erreur (429/revert/timeout) → pools de RPC plus larges + retry/backoff + pin au bloc exact + cache.
- Boucle de triage : 2e passe forcée sur les UNSURE avec « tu dois produire une requête pour chaque inconnue » (comme fait à la main), au lieu de les laisser au humain.

## 5. Ciblage des cibles
- Privilégier : holdings_usd du contrat cible élevé (les fonds sont DANS le contrat audité), protocoles récents / peu audités / petite surface, pas les blue-chips (Aave/Morpho/Euler/Gearbox/Dolomite… déjà ultra-audités : ~0 trouvables).
- Écarter les packages sans source protocole (proxy seul, yuzu/mézzanine/predmart) ou avec sources incohérentes (zoo : OZ 4/5 mélangés ; dolomite : AST 0.5 non parsable) — le temps de scan est perdu.
- Prioriser aussi les cibles où le contrat détient le token de valeur (pas seulement une TVL DefiLlama répartie ailleurs).

## 6. Débit de scan (night-safe)
- 2 jobs max via `safe_wave.sh` (systemd-run 4G/1G/200% par job + `--forge-mem-cap-gb 3` : sinon knowdit crée un cgroup forge à 12 GiB → OOM global, vu à 08:47).
- `GEN_LINKS=2` et `MAP_BATCH_SIZE=64` pour les gros projets (mapping 16→64 divise par ~4 les batches).
- Enchaîner les vagues en automatique : restore → compile → preflight → autoloop → triage → auto-résolution UNSURE → `to_hunt.py` → `prove.py` (fork) sur les LIVE.

## 7. Post-triage : `prove.py` sur les LIVE/UNSURE prometteurs
- `to_hunt.py --slug X --id T#` → `hunt_knowdit.json` → `prove.py --case <cid> --hunt ... --hyp slug-T#` pour un PoC fork directement.
- Utiliser ce chemin dès qu'un LIVE/UNSURE émerge au lieu de re-chatter.
