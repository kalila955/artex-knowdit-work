---
tags: [attaques, defi, critiques, patterns]
created: 2026-12-20
---

# Classes de bugs critiques DeFi (vol de fonds)

Cible : **perte directe de fonds** (critical). Classement orienté « ce qui a réellement volé de l'argent » 2024-2026, avec le point d'entrée à chercher dans le code.

## 1. Désynchronisation de comptabilité (accounting desync)
- **A mis à jour, B oublié** : un solde interne, `totalShares`, `totalAssets`, une dette, une récompense, un checkpoint d'utilisateur.
- Point d'entrée : toute fonction qui modifie un solde ; chercher la 2e variable qui devrait bouger et ne bouge pas (ou bouge dans le mauvais ordre).
- Exemple TestMachine/Azimuth (août 2026) : mise à jour du solde de dépôt **après** la distribution des points → dividendes sur-alloués → drain (~56,73 ETH / ~107 k$).
- Grep : `totalSupply`, `totalShares`, `totalAssets`, `balanceOf`, `cumulativeRewardPerShare`, `lastUpdate`, `-_?share`.

## 2. Inflation / manipulation de prix de share (ERC-4626, vaults)
- Dépôt minimal + donation pour gonfler `pricePerShare` → l'attaquant fait `redeem` ou fait racheter à un autre contract.
- Variantes : premier déposant, `totalSupply()==0`, rounding en faveur du déposant, partiellement décollatéralisé, frais mint sur `deposit` vs `withdraw`.
- Grep : `convertToShares`, `convertToAssets`, `previewDeposit`, `previewRedeem`, `assets * supply` / `assets / supply`, `asset.balanceOf(address(this))`.

## 3. Oracle / prix manipulable
- Spot price d'un pool utilisé comme source de vérité (sans TWAP ou avec fenêtre courte), TWAP vérifié à la création du produit mais pas à l'exécution, séquence L2 non vérifiée, `answer <= 0` non géré, décimales inversées.
- Impact : liquidation à prix manipulé, emprunt sur collatéral surévalué, échange de mauvais montant.
- Grep : `getReserves`, `slot0`, `observe`, `latestRoundData`, `consult`, `price0`, `twap`.

## 4. Reentrancy (cross-function, read-only, hooks)
- `safeMint` / `safeTransferFrom` → callback `onERC721Received` avant finalisation d'une écriture.
- Read-only reentrancy : une `view` (ex. `getRate()`) est consommée par un autre protocole pendant que l'état est incohérent.
- Grep : `.call{`, `safeTransferFrom(`, `safeMint(`, `onERC` ; vérifier l'ordre CEI et `nonReentrant` sur *toutes* les fonctions concernées.

## 5. Contrôle d'accès défaillant
- Initialisation non protégée / reinitializer, `tx.origin`, rôle `operator` capable de contourner un paramètre `owner` (ex. Alchemix v3, selfagent oct 2026 : un `operator` peut réécrire le mapping du vault d'un adapter).
- Signature/permit : nonce non consommé, `ecrecover` sur adresse zéro, domain separator sans chainId, deadline non vérifiée, replay cross-chain (Argent wallet 2026).
- Grep : `ecrecover`, `permit`, `nonces`, `initialize`, `onlyRole`, `== address(0)`.

## 6. Récompenses / époques / points
- Le calcul de récompense ne tient pas compte d'un dépôt au bon moment, d'une conversion de part, d'un transfert, d'un epoch boundary.
- Exemple Intuition (Code4rena mars 2026, M-02) : un paramètre de gouvernance pouvait changer les maths en cours d'epoch.
- Grep : `rewardPerToken`, `earned`, `epoch`, `checkpoint`, `notifyRewardAmount`, `updatedAt`.

## 7. Liquidation / collatéral / dette
- Seuil mal calculé, prix de liquidation ≠ prix de santé (ex. Fluid DEX v2, Sherlock : liquidation au prix pool, santé à l'oracle).
- Auto-liquidation, seizing de collatéral sans vérification, poussière laissée par la liquidation.
- Grep : `liquidate`, `health`, `seize`, `closeFactor`, `badDebt`.

## 8. Dérivés / pertes / indices
- `index` dérive par rapport au midpoint, arrondi des positions, funding rates, expirations.
- Exemple Guardian (Perp City) : indice perp dérivait loin du midpoint malgré la preuve du whitepaper → High.

## 9. Bridge / messages cross-chain
- Validation de message, replay, quorum, relayers, finalité, tokens non standard (fee-on-transfer, rebasing).
- Vérifier l'émetteur réel (endpoint/peer) et la chaîne (chainId) côté réception.

## 10. Upgrades / proxies
- Voir SC10. Un upgrade non protégé = vol direct de tout le TVL.

## 11. Math / arrondis / poussière
- Arrondi répété sur des milliers d'itérations, `mulDiv` arrondi vers le haut, division avant multiplication, scale mismatch (Uranium $8,59 M), `1e18` vs `1e6` sur USDC.

## 12. Hypothèses économiques / incitations
- Le protocole suppose des acteurs rationnels ; l'attaquant peut être un LP/validateur/keeper.
- Vérifier si le programme classe le rôle comme trusted (sinon → Informational).

## Heuristiques de tri (pour aller vite)
- **Qui perd ?** Si personne ne perd directement de fonds → pas critical.
- **Qui appelle ?** Si l'appelant doit être admin/owner/trusted → hors scope.
- **Combien ?** Si le montant extractible est plafonné par une poussière → low/medium.
- **État de départ ?** Si le test a besoin de `vm.store` → lead invalide.
- **Dup ?** Vérifier Solodit et les audits du protocole avant d'écrire le rapport.

## Rappel de data
- La majorité des crits pays sont des **business logic errors** (Guardian : >50 % de ses 360+ crits publics sont classés Logical Error) tandis que Zellic affirme que ~70 % des bugs (crits inclus) sont des erreurs de codage simples.
- Conclusion : couvrir les deux : patterns de code (statique + grep) **et** invariants métier (fuzz stateful + lecture des docs).
