---
tags: [outils, foundry, toolchain]
created: 2026-12-20
---

# Toolchain (état sur cette machine, 20 déc 2026)

## Installé et vérifié
| Outil | Version | Chemin | Note |
|---|---|---|---|
| forge / cast / anvil / chisel | **1.11.0** (commit a854871, 17 déc 2026) | `~/.foundry/bin` + symlinks dans `~/.local/bin` | installé via foundryup aujourd'hui |
| solc | téléchargé à la demande par forge | cache `~/.svm` | build OK (projet demo) |
| forge-std | v1.18.0 | lib/ des projets | |
| python3 | 3.14.9 | PATH | |
| node / npm | v22.22.0 / npm 9.2.0 | PATH | |
| git | 2.53.0 | PATH | |
| jq | 1.8.1 | PATH | |

## Vérifications faites le 2026-12-20
- `forge test` sur `/home/f/bb-work/demo` : 2 tests passent (dont fuzz 256 runs).
- Fork mainnet : `forge test --match-test test_forkReads` sur `/home/f/bb-work/fork-template` avec `ETH_RPC_URL=https://ethereum-rpc.publicnode.com` → PASS, `WETH totalSupply: 2 153 938 WETH`. Bloc vu : 26 672 842.
- RPC publics testés : `https://ethereum-rpc.publicnode.com` OK. `eth.llamarpc.com` et `cloudflare-eth.com` renvoient Cloudflare (à éviter pour cast/forge).

## RPC utiles (publics, sans clé)
- Ethereum : `https://ethereum-rpc.publicnode.com`
- Base : `https://base-rpc.publicnode.com`
- Arbitrum : `https://arbitrum-one-rpc.publicnode.com`
- Optimism : `https://optimism-rpc.publicnode.com`
- Polygon : `https://polygon-bor-rpc.publicnode.com`
- BSC : `https://bsc-rpc.publicnode.com`
- Pour les gros forks : utiliser un RPC payant (Alchemy/Infura/QuickNode) ou un archive node ; les RPC publics peuvent throttler.
- Vérifier la chaîne : `cast chain-id --rpc-url $ETH_RPC_URL`.

## Commandes de base
```bash
# Projet & build
forge init --no-git mon-projet && cd mon-projet
forge build
forge test -vvv
forge coverage --report lcov

# Fork d'un test
export ETH_RPC_URL=https://ethereum-rpc.publicnode.com
forge test --match-test test_exploit --fork-url $ETH_RPC_URL --fork-block-number 26672842 -vvvv

# Lire la chaîne
cast block-number
cast balance <addr> --block <n>
cast call <token> "balanceOf(address)(uint256)" <addr> --block <n>
cast call <token> "symbol()(string)"
cast storage <proxy> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --block <n>  # EIP-1967 impl slot
cast code <addr> --block <n> | wc -c

# Décoder une tx / un revert
cast tx <hash> --rpc-url $ETH_RPC_URL
cast run <hash> --rpc-url $ETH_RPC_URL
cast 4byte <selector>
cast sig "transfer(address,uint256)"
```
Voir [[Foundry cookbook PoC]] pour les patterns de test.

## Optionnels recommandés
- **Aderyn** (Cyfrin) : ⚠️ l'installeur officiel annonce (déc 2026) « Aderyn has been retired and is no longer maintained » — ne pas compter dessus, rester sur Slither.
- **Slither** (Trail of Bits) : `pipx install slither-analyzer` (Python 3.14 : peut nécessiter un venv 3.11/3.12 + `solc-select`).
- **Slither MCP** : 12 outils Slither exposés à un LLM (Trail of Bits).
- **Medusa** (fuzzer Go, v1.5.1 mars 2026) : releases GitHub crytic/medusa ; `medusa fuzz --config medusa.json`, 10 workers par défaut.
- **Echidna** (v2.4.0 nov 2026) : `echidna . --contract X --config echidna.yaml` ; mode Foundry (`echidna_` / `invariant_`).
- **Halmos** (vérif symbolique Foundry-like) : `pip install halmos` ; `halmos --contract X --function test_...`.
- **Chimera** (Recon) : une suite de propriétés, exécutée par Foundry, Echidna, Medusa, Halmos, Kontrol.
- **ItyFuzz** (fuzzland) : hybride symbolique + fuzzing.
- **Hound** (open source, knowledge graph) : 31,2 % de recall sur ScaBench (5 projets) selon l'article.
- **DeFiHackLabs** : **cloné** dans `~/bb-work/DeFiHackLabs` (depth 1, 14 Mo, 979 tests Solidity, dossiers par mois jusqu'à `2026-12`). Prêt pour la phase 1.
- **Solodit** (web, 50k+ findings) / **Phalcon** (trace) / **Tenderly** (simulation) / **Dedaub** (décompilation).

## Skills d'audit pour agents de code
- Trail of Bits `building-secure-contracts` (scanners pour 6 blockchains) — CC-BY-SA.
- Pashov Audit Group : `solidity-auditor`, `x-ray` (threat model), `fizz` (fuzz suites) — MIT. (44 % sur le sous-ensemble Solidity du bench V12.)
- Anthropic `claude-code-security-review` (attention : non durci contre le prompt injection).
- QuillAudits `qs_skills` (10 skills alignés OWASP SC Top 10).

## Arborescence de travail
```
~/bb-work/
  fork-template/   # projet Foundry avec test de fork vérifié (ForkSmoke.t.sol)
  demo/            # projet forge init de contrôle
  training/        # reproductions DeFiHackLabs (phase 1)
  hunts/<cible>/   # clones des cibles + tests de PoC
```
Conventions : un dossier par cible, `src/` = code scope inchangé, `test/Exploit.t.sol` = PoC, `NOTES.md` = journal de la cible (miroir de [[Note cible]]).
