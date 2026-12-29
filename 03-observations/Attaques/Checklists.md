---
tags: [checklist, audit]
created: 2026-12-20
---

# Checklists

## A. Avant de commencer une cible
- [ ] Programme actif, asset in-scope confirmé (adresse + chaîne)
- [ ] Commit / déploiement épinglé, code vérifié on-chain
- [ ] Known issues + audits précédents lus et notés (pour éviter les doublons)
- [ ] Trust assumptions notées (qui est trusted : admin, keeper, oracle, bridge…)
- [ ] Règle IA + règle de publication + KYC/payout vérifiés
- [ ] TVL réelle au bloc de référence calculée (pas juste DeFiLlama)
- [ ] [[Note cible]] créée, fork de travail prêt

## B. Carte des flux de fonds
- [ ] Liste des fonctions qui transfèrent/mint/burn/empruntent/prêtent
- [ ] Pour chacune : token(s), montant, formule, stockage modifié, appelants autorisés
- [ ] Rôles et pouvoirs réels (pas ceux documentés)
- [ ] Appels externes : cible, données contrôlables par l'utilisateur ?, retour vérifié ?
- [ ] Points d'entrée sans contrôle d'accès (hooks, callbacks, `receive`, fallback)
- [ ] Upgradeability : proxy ? admin ? initializer ?

## C. Pour chaque fonction sensible
- [ ] `msg.sender` / rôle vérifié correctement (pas de `tx.origin`)
- [ ] `address(0)` impossible
- [ ] Ordre CEI respecté ; hooks après mise à jour d'état
- [ ] Arrondi : faveur de l'utilisateur ou du protocole ?
- [ ] Multiplication/division : ordre, échelle, décimales
- [ ] `deadline` / slippage / `minOut` présents et bornés
- [ ] Dette / solde / part mis à jour dans le bon ordre
- [ ] Chemin de revert : la transaction échoue-t-elle proprement ?
- [ ] Paramètre contrôlable par un non-privilégié → peut casser l'invariant ?

## D. Invariants à écrire (minimum)
- [ ] Solvabilité : `totalAssets() ≥ somme des créances`
- [ ] Unicité de la sortie : un utilisateur ne peut retirer plus que ses dépôts + gains
- [ ] Conservation : `Σ balances internes == token.balanceOf(contract)`
- [ ] Parts : `Σ shares == totalSupply`, prix de share monotone (hors pertes)
- [ ] Oracles : prix non manipulable par un acteur non whitelisté en 1 tx
- [ ] Paramètres : seuls les rôles autorisés peuvent les modifier
- [ ] Récompenses : `Σ réclamable ≤ budget alloué`
- [ ] Liquidations : santé recalculée avec la même source de prix que la liquidation

## E. Outils — premier passage
- [ ] `forge build && forge test` (tests existants)
- [ ] `forge coverage --report lcov` (zones non testées)
- [ ] Slither (`slither . --checklist`) / Aderyn (`aderyn .`)
- [ ] Filtrage des détecteurs par sévérité et chemin ; chaque hit = lead à tester
- [ ] `grep` ciblés : `tx.origin`, `.call{`, `delegatecall`, `ecrecover`, `selfdestruct`, `initialize`, `unchecked`, `assembly`, `block.timestamp`, `getReserves`, `slot0`, `latestRoundData`

## F. Validation d'un lead (table de preuve)
- [ ] Test fork qui passe sur commit/bloc épinglés
- [ ] Acteurs non privilégiés uniquement
- [ ] Aucun `vm.store` / `deal` / `vm.prank(admin)` pour créer la condition
- [ ] Gain net chiffré (après frais/gas) et perte chiffrée pour la victime
- [ ] Unicité vérifiée (known issues, audits, Solodit, déploiement)
- [ ] Sévérité justifiée par le barème du programme
- [ ] Rapport rédigé par un humain ; PoC inclus ; embargo respecté

## G. Signaux typiques de faille critical (pense-bête)
- Compteur/accumulateur mis à jour après un appel externe.
- `totalAssets()` qui lit `token.balanceOf(address(this))` (donation/flash loan).
- `withdraw` sans brûler les shares avant l'envoi.
- Prix spot d'un pool rarement arbitré.
- `initialize` sans `_disableInitializers`.
- `ecrecover` sans check de nonce ni d'adresse zéro.
- `onlyRole` sur la mauvaise fonction (le sibling n'a pas le modificateur).
- `epoch` / `checkpoint` modifiable par la gouvernance en cours de période.
- Arrondi à zéro sur `1 wei` de dépôt.
- Migration/mise à jour de vault qui ne met pas à jour tous les adapters.
