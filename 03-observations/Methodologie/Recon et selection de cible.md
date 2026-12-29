---
tags: [recon, cibles, defillama]
created: 2026-12-20
---

# Recon et sélection de cible

## Marché des plateformes (état au 20 déc 2026)
- **Code4rena** : fermé (annoncé le 13 mai 2026). Customers migrés vers Immunefi. Ne plus compter dessus pour des concours.
- **Immunefi** : 51 bounties live au 10 nov 2026 (ex. Uniswap Labs jusqu'à 15,5 M$). Règles IA strictes (voir [[Regles IA et plateformes]]). Immunefi Studio lancé le 18 nov 2026 (vérif doublons / known issues avant soumission). +136 % de soumissions en 2026.
- **Cantina** : competitions + bounties, revue humaine obligatoire, dépôt de soumission possible.
- **Sherlock** : concours + Audit Engine ; règles IA non spécifiques mais 1 seule vuln in-scope par rapport.
- **CodeHawks (Cyfrin)** : concours, publie Solodit et Aderyn.
- **HackenProof** : bounties ; au moins un programme rejette les rapports IA sans PoC exécutable.
- Volume : les concours ont chuté de ~83 % (2024 H1 : 76 concours, 208 soumissions/concours → 2026 H1 : 13 concours, 1 509 soumissions/concours). Les leads IA sont abondants → **seule la preuve paye**.

## Critères de sélection (scorer chaque cible /5)
| Critère | Bon signe | Mauvais signe |
|---|---|---|
| TVL réel on-chain | 1 M$ – 200 M$ | > 1 Md$ (trop de chasseurs) ou < 100 k$ |
| Payout critical | ≥ 50 k$ ou ≥ 10 % du TVL | plafonné bas |
| Taille du scope Solidity | < 3 000 lignes, 1 repo | monorepo 20k lignes |
| Âge / fraîcheur | récent ou gros diff non audité | audité 4 fois, figé 2 ans |
| Known issues | peu ou pas de « won't fix » | liste longue qui couvre tout |
| Règles IA | PoC accepté, humain-in-the-loop | bannissement IA total |
| Densité | compétitions passées déjà réglées | concours ouvert il y a 3 jours sur les mêmes lignes |

## Sources de données
- **DeFiLlama API** (gratuit, sans clé) :
  - `curl -s https://api.llama.fi/protocols` → `name`, `tvl`, `chain`, `chains`, `category`, `url`, `slug`, `mcap`.
  - `https://api.llama.fi/protocol/<slug>` → historique TVL et breakdown par chaîne.
  - `https://api.llama.fi/tvl/<slug>` → TVL instantané.
- **Immunefi** : page programme (scope JSON/texte), liste des assets in-scope avec adresses et chaines, severity classification.
- **Cantina / Sherlock / CodeHawks / HackenProof** : pages programme / concours.
- **DeFiHackLabs** : `https://github.com/SunWeb3Sec/DeFiHackLabs` — 681+ reproductions Foundry d'exploits réels.
- **Solodit** : `https://solodit.cyfrin.io` — 50k+ findings d'audits (grep de patterns connus).
- **OpenZeppelin / Trail of Bits / Pashov skills** : checklists de vulns connues par catégorie.

## Snapshot TVL (DeFiLlama, 20 déc 2026, catégories DeFi principales)
| Protocole | TVL | Chaîne |
|---|---|---|
| Lido Liquid Staking | 14 680 M$ | Multi |
| Aave V3 | 12 567 M$ | Multi |
| Morpho Blue | 8 571 M$ | Multi |
| LayerZero V2 | 7 044 M$ | Multi |
| Binance staked ETH | 5 933 M$ | Multi |
| Hyperliquid Bridge | 5 476 M$ | Multi |
| Sky Lending | 4 397 M$ | Ethereum |
| EigenCloud | 3 196 M$ | Ethereum |
| TENET | 3 173 M$ | Ethereum |
| ether.fi Stake | 3 000 M$ | Multi |
| SparkLend | 2 814 M$ | Multi |
| Maple | 1 582 M$ | Multi |
| Spark Savings | 1 416 M$ | Multi |
| Compound V3 | 959 M$ | Multi |
| Aave V4 | 958 M$ | Multi |
| Jupiter Lend | 916 M$ | Solana |

> Les géants sont très concurrentiels : préférer 1–200 M$ de TVL, avec un scope Solidity récent et un payout critical ≥ 50 k$.

## Commandes de recon utiles
```bash
# TVL instantané d'un protocole
curl -s https://api.llama.fi/tvl/morpho-blue

# Cloner et geler un commit
git clone <repo> && cd <repo> && git checkout <COMMIT_SHA>
forge build

# Statistiques du code (scope)
cloc src/ --include-lang=Solidity
# ou
find src -name '*.sol' | xargs wc -l | tail -1

# Vérifier l'état on-chain au bloc épinglé
export ETH_RPC_URL=https://ethereum-rpc.publicnode.com
cast block-number
cast balance <VAULT> --block <BLOCK>
cast call <TOKEN> "balanceOf(address)(uint256)" <VAULT> --block <BLOCK>
cast storage <PROXY> <SLOT> --block <BLOCK>
```

## Vérifications avant de s'engager sur une cible
1. Le programme est **actif** aujourd'hui (pas d'annonce de fermeture).
2. Les contrats déployés correspondent au commit (vérifier via la block explorer / Sourcify).
3. Le vocabulaire du scope : « smart contract » uniquement, ou web + smart contract ?
4. Les rôles trusted : le programme dit-il « deployed contracts are trusted » ?
5. La règle sur les rapports IA et le KYC (paiement en USDC/crypto, KYC possible).
6. La TVL est-elle réellement accessible sur la chaîne visée (bridge, coffre, pool) ?

## Journal de la cible → [[Note cible]]
Créer la note avant la première lecture profonde ; la mettre à jour à chaque session, même si c'est pour écrire « rien trouvé, hypothèse X réfutée ».
