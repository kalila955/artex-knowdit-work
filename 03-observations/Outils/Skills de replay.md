---
tags: [skills, replay, lecons]
created: 2026-12-20
---

# Skills de replay — leçons compilées (vivant)

Chaque leçon vient d'un échec réel du harness. Format : règle → pourquoi → comment l'appliquer. Gate : ne garder une leçon que si elle améliore le held-out (derniers mois).

## RPC / forks
1. **Un fork historique exige un RPC archive.** Symptômes : `state not available: historical state`, `Archive requests require a personal token`, `missing trie node`, `failed to retrieve chain ID`.
   → Utiliser les endpoints validés dans [[Harness de replay]] : mainnet = `eth-mainnet.public.blastapi.io`, bsc = `bsc-mainnet.public.blastapi.io`, base = `mainnet.base.org`, arbitrum = `arbitrum-one.public.blastapi.io`, optimism = `mainnet.optimism.io`, polygon = `polygon-bor-rpc.publicnode.com`.
2. **Publicnode (allnodes) refuse l'archive** sur plusieurs chaînes sans token (`Archive requests require a personal token`). Ne pas l'utiliser pour les blocs 2026.
3. **`cast` lit le `foundry.toml` du dossier courant** et imprime des warnings (`unknown config key …`) qui cassent un parsing JSON → lancer les commandes RPC depuis un dossier sans foundry.toml (ex. `/tmp`) ou utiliser curl POST.
4. **Certains RPC bloquent urllib (403) mais acceptent curl** (UA) : tester avec curl avant de conclure qu'un endpoint est mort.

## Structure des tests DeFiHackLabs
5. **Les imports `../basetest.sol` / `../interface.sol` supposent `test/<AAAA-MM>/fichier.sol`** avec `basetest.sol` à la racine de `test/`. Copier les fichiers communs dans `test/` et le test dans `test/<AAAA-MM>/`.
6. **Conflit `attacker`** : les anciens tests déclarent `address attacker = makeAddr("attacker")` alors que `basetest.sol` a déjà un champ `attacker` → retirer la déclaration et injecter `attacker = makeAddr("attacker");` au début de `setUp` dans la copie.
7. **`balanceLog()` du basetest courant fait `vm.deal(_attacker(), 0)`** au début du test, effaçant le capital fourni dans `setUp` (PRXVT a besoin de 1–2 ETH) → neutraliser ces deux `vm.deal` dans la copie du basetest (pas dans le repo).
8. **Plusieurs fonctions de test dans un même fichier** (ex. SynapLogic `testSynapLogicExploit` + `testSynapLogicExploitUSDC`) : statut `partial` si au moins une passe ; ne pas jeter le fichier.
9. **Tests longs** (boucles de helpers, ex. PRXVT) → timeout dédié ou lancer seul avec un timeout plus grand.
10. **Le format des logs de profit varie** : `Attacker Before/After exploit <SYM> Balance:` (modifier `balanceLog`) ou `Final Profit … $ N` / `Total Profit … $ N`. Parser les deux.

## Mesure honnête
11. **Le profit loggé n'est pas toujours en USD** : `Final Profit in USDC: $ 4304016` = 4 304 016 USDC ; `balanceLog` donne un montant en token natif (ex. Truebit 8 540,41 ETH). Toujours stocker le token et normaliser avant comparaison.
12. **Ne compter que les PoC qui passent avec l'état réel du fork** ; tout `vm.store`/`deal`/`prank(admin)` doit être flaggé et exclu du curriculum (voir [[Foundry cookbook PoC]]).

## À faire ensuite
- [ ] Détecteur de cheatcodes dans `replay.py` (statut `cheat_detected`).
- [ ] Auto-génération d'une note `Replays/<AAAA-MM>/<hack>.md` après chaque run (statut, profit, cause d'échec, leçon).
- [ ] Curriculum par classe : grouper les tests 2026 par `classification`/`technique` DeFiLlama pour entraîner l'IA classe par classe.
