---
tags: [cibles, programmes, live]
created: 2026-12-20
---

# Cibles live — programmes et sélection

> À re-vérifier le jour où tu t'y mets : les programmes, règles IA, TVL et scopes changent vite. Ce snapshot date du 20 déc 2026.

## Où chasser (plateformes actives)
- **Immunefi** — https://immunefi.com/bug-bounty/ (≈ 51 bounties live au 10 nov 2026). Exemple : **Uniswap Labs jusqu'à 15,5 M$** (cité par Guardian, 16 déc 2026). Programmes DeFi, bridges, L2. Règles IA strictes + KYC possible. Bonus : Immunefi Studio pour vérifier les doublons/known issues avant soumission.
- **Cantina** — competitions + bounties (ex. Revert v4lend, 50 k$ USDC, oct-nov 2026) ; revue humaine obligatoire.
- **Sherlock** — concours + bounties ; 1 seule vuln in-scope par rapport.
- **CodeHawks (Cyfrin)** — concours, lint/publie Solodit et Aderyn.
- **HackenProof** — bounties ; certains programmes exigent un PoC exécutable pour l'IA.
- **Code4rena** — fermé (13 mai 2026). Ne plus cibler.
- **Hors plateforme** : certains protocoles ont leur propre page security/bounty (ex. Medion… non, rien à voir) — vérifier le site du protocole.

## Filtres de sélection (détail dans [[Recon et selection de cible]])
1. Solidity in-scope, adresses déployées et vérifiées.
2. TVL on-chain entre ~1 M$ et ~200 M$ (assez pour payer, pas trop pour être saturé).
3. Payout critical ≥ 50 k$ (ou ≥ 10 % du TVL plafonné).
4. Scope < ~3 000 lignes (ou 1 contrat cœur bien identifié).
5. Peu d'audits/concours passés sur le même code ; pas de known issue qui couvre tout.
6. Règles IA : le PoC est roi ; l'humain relit.

## Snapshot TVL DeFiLlama (20 déc 2026) — pour situer
Voir le tableau complet dans [[Recon et selection de cible]].
Tête : Lido 14,7 Md$, Aave V3 12,6 Md$, Morpho Blue 8,6 Md$, LayerZero V2 7 Md$, Hyperliquid Bridge 5,5 Md$, Sky Lending 4,4 Md$, EigenCloud 3,2 Md$, ether.fi 3,0 Md$, SparkLend 2,8 Md$, Maple 1,6 Md$, Compound V3 959 M$, Aave V4 958 M$, Jupiter Lend 916 M$.

> Ces géants sont très surveillés (V12, Octane, Helix, concours). Pour un premier critical, chercher la **couche 2** : 5-100 M$ de TVL, protocoles récents, bridges spécialisés, restaking, vaults ERC-4626, perp DEX, RWA.

## Shortlist de travail (à remplir)
| # | Protocole | Chaîne | TVL on-chain | Payout max | Scope (LOC) | Audits/concours | Règle IA | Note |
|---|---|---|---|---|---|---|---|---|
| 1 | | | | | | | | |
| 2 | | | | | | | | |
| 3 | | | | | | | | |

## Routine de vérification d'une cible (5 min)
```bash
# 1. TVL instantané
curl -s https://api.llama.fi/tvl/<slug>
# 2. Chaîne + code vérifié
cast chain-id --rpc-url <RPC>
cast code <addr> --rpc-url <RPC> | wc -c
# 3. Implémentation du proxy (EIP-1967)
cast storage <proxy> 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc --rpc-url <RPC>
# 4. Solde réel du vault au bloc courant
cast call <token> "balanceOf(address)(uint256)" <vault> --rpc-url <RPC>
```
- Vérifier le programme **aujourd'hui** (pas un snapshot) et noter la date de vérification dans la [[Note cible]].
- Vérifier les **known issues** et les **audits** avant de lire le code.
- Vérifier si un concours est en cours ou vient de finir sur les mêmes lignes (→ forte densité de doublons).

## Sources pour découvrir des programmes récents
- Pages « bounties » d'Immunefi / Cantina / Sherlock / HackenProof (trier par date ou par nouveau).
- Annonces des protocoles (miroir : nouvelles pages scope, audits publiés, « audit competition »).
- DeFiLlama : protocoles récemment listés avec TVL > 1 M$.
- GitHub : commits récents sur des repos Solidity avec audit/bounty dans le README.
