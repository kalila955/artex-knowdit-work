---
tags: [outils, harness, replay, foundry]
created: 2026-12-20
---

# Harness de replay — PoC fork rentables

Objectif actuel : **rejouer des hacks documentés** sur un fork local et obtenir un PoC Foundry qui passe et logge un profit. Le harness isole chaque test, exécute `forge test` et enregistre le résultat dans `results.jsonl`.

## Emplacement
- `/home/f/bb-work/harness/` — projet Foundry dédié
  - `scripts/replay.py` — runner (1 test ou batch 2026, parallèle, parsing profit)
  - `scripts/gen_vault_hacks.py` — génère [[00 - Hacks 2026 Index]] + 418 notes depuis DeFiLlama
  - `data/llama_hacks.json` — snapshot API `/hacks` (418 hacks 2026)
  - `results.jsonl` — une ligne par run (statut, profit, durée, erreur)
  - `workers/w1..w3` — copies de travail pour le parallélisme
- `/home/f/bb-work/DeFiHackLabs/` — 979 tests, 193 `*_exp.sol` en 2026 (jusqu'à 2026-12)

## Commandes
```bash
cd /home/f/bb-work/harness

# un hack
python3 scripts/replay.py --file src/test/2026-01/makina_exp.sol

# tout 2026 (reprend où on s'est arrêté)
python3 scripts/replay.py --all-2026 --jobs 3 --timeout 300 --skip-done

# un mois
python3 scripts/replay.py --all-2026 --month 2026-01 --jobs 3

# rapport
python3 scripts/replay.py --report

# régénérer le vault (après avoir mis à jour results.jsonl)
python3 scripts/gen_vault_hacks.py
```

## Ce que fait le harness (adaptations nécessaires)
1. **Isolation** : copie `basetest.sol`, `tokenhelper.sol`, `interface.sol` et le test dans `test/<AAAA-MM>/` (les imports `../basetest.sol` résolvent alors correctement).
2. **RPC archive** : chaque alias `[rpc_endpoints]` pointe sur un RPC qui sert l'état historique (voir tableau). Les RPC publics non-archive (publicnode ETH, base publicnode, etc.) échouent avec `state not available` / `Archive requests require a personal token`.
3. **Compat `attacker`** : les anciens tests déclarent `address attacker = makeAddr("attacker")` alors que `basetest.sol` actuel a déjà un champ `attacker` → le harness retire la déclaration et ajoute `attacker = makeAddr("attacker");` au début de `setUp`.
4. **Capital de setUp** : `balanceLog()` dans le `basetest` courant fait `vm.deal(_attacker(), 0)`, ce qui efface le capital donné dans `setUp` (ex. PRXVT a besoin de 2 ETH) → le harness neutralise ces deux lignes dans la copie de `basetest.sol` (pas dans le repo d'origine).
5. **Parsing** : statut `pass` / `partial` (plusieurs fonctions de test, au moins une passe) / `fail` / `error`, profit depuis `Attacker Before/After exploit … Balance:` et depuis les lignes `Final Profit … $ N` (ex. Makina = 4 304 016 $).
6. **Timeout** par test (300 s) ; nouveaux essais au run suivant (les `fail`/`error` ne sont pas marqués "done").

## Endpoints RPC validés le 2026-12-20
| Chaîne | Endpoint | Remarque |
|---|---|---|
| mainnet | `https://eth-mainnet.public.blastapi.io` | archive OK (bloc 24.27M) ; `eth.drpc.org`, `eth.merkle.io`, `api.zan.top`, `rpc.mevblocker.io` OK aussi ; `ethereum-rpc.publicnode.com` = pas d'archive |
| bsc | `https://bsc-mainnet.public.blastapi.io` | OK bloc 92.4M ; `bsc-rpc.publicnode.com` demande un token archive ; `bsc-dataseed.binance.org` OK récent mais `missing trie node` au bloc cible |
| base | `https://mainnet.base.org` | OK ; `base.drpc.org`, `base-mainnet.public.blastapi.io` OK aussi ; `base.llamarpc.com` HS ; `developer-access-mainnet.base.org` DNS mort |
| arbitrum | `https://arbitrum-one.public.blastapi.io` | OK ; `arbitrum-one-rpc.publicnode.com` et `arb1.arbitrum.io/rpc` : état historique indisponible au bloc cible |
| optimism | `https://mainnet.optimism.io` | OK |
| polygon | `https://polygon-bor-rpc.publicnode.com` | OK |
| avalanche | `https://api.avax.network/ext/bc/C/rpc` | OK |
| gnosis | `https://gnosis-rpc.publicnode.com` | OK |
| cronos | `https://cronos-evm-rpc.publicnode.com` | OK |
| linea | `https://linea-rpc.publicnode.com` | OK |
| mantle | `https://mantle-rpc.publicnode.com` | OK |
| hyperliquid | `https://rpc.hyperliquid.xyz/evm` | OK |
| unichain | `https://mainnet.unichain.org` | OK |

> Piège : `cast` lit le `foundry.toml` du dossier courant et peut polluer un parsing JSON ; lancer les tests RPC depuis `/tmp` ou via curl POST.

## Premiers résultats (2026-01, 6 tests)
- **pass** : `makina_exp.sol` → `Final Profit in USDC: $ 4304016` ; `Truebit_exp.sol` → profit 8 540,41 ETH (mesure `balanceLog`) ; `MTToken_exp.sol` ; `futureswap_exp.sol`.
- **partial** : `SynapLogic_exp.sol` (1 fonction sur 2 passe ; `testSynapLogicExploit` revert « buy failed », `testSynapLogicExploitUSDC` passe).
- **timeout** : `PRXVT_exp.sol` (test long : boucle de helpers ; revert `OutOfFunds` corrigé par l'adaptation capital).
- Le batch complet 2026 (193 tests) tourne en arrière-plan ; résultats mis à jour dans `results.jsonl` puis `gen_vault_hacks.py`.

## Améliorations prévues
- [ ] Reprise par test après timeout : baisser le nombre de helpers ou lancer PRXVT seul avec timeout 600 s.
- [ ] Détecter les tricheries dans les tests (`vm.store`, `deal`, `vm.prank(admin)`) et les signaler comme `cheat_detected` pour la revue honnête.
- [ ] Scoring : profit USD, profit normalisé, difficulté (LOC, nombre d'appels), classe (classification DeFiLlama), temps de run.
- [ ] Grouper par mois et par technique pour construire le "curriculum" d'entraînement (voir [[Specialiser une IA frontier]]).
- [ ] Sortie Markdown par hack + mise à jour automatique de la note du hack dans le vault.

## Notes liées
- [[Foundry cookbook PoC]] · [[Toolchain]] · [[00 - Hacks 2026 Index]] · [[Solidity 2026 - Replay queue]]
