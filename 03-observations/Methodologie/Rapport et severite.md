---
tags: [rapport, severite, immunefi]
created: 2026-12-20
---

# Rapport et sévérité

## Barème Immunefi (rappel)
- **Critical** : perte directe de fonds, ou ≥ une part significative des fonds en jeu (souvent ≥ 10 % du TVL in-scope ou seuil du programme), ou vol de fonds non restituables. Payout typique 10 % du TVL in-scope plafonné par le programme (ex. Uniswap Labs jusqu'à 15,5 M$).
- **High** : perte de fonds conditionnelle / partielle, ou impact nécessitant des conditions non triviales mais atteignables par un non-privilégié.
- **Medium** : griefing, DOS temporaire, vol limité.
- **Low / Info** : pas de démonstration d'impact direct.
- Chaque programme précise son propre barème et ses plafonds : **lire la page du programme**, ne jamais copier une sévérité « au feeling ».

## Critères de validité (à cocher avant soumission)
| Critère | Exigence |
|---|---|
| In-scope | contrat, chaîne et asset listés dans le scope |
| Commit / adresse | identifiés et vérifiés on-chain |
| Impact | perte directe démontrée, chiffrée, pour des utilisateurs ou le protocole |
| PoC | test Foundry exécutable sur fork local, sans état fabriqué |
| Préconditions | acteurs non privilégiés uniquement (sauf si le programme inclut le rôle) |
| Unicité | absent des known issues, audits publiés, Solodit, rapports passés |
| Repro | une commande : `forge test --match-test test_exploit -vvvv` |

## Template de rapport
```
Titre : <Contrat.fonction> — <effet en une phrase>

Résumé
  En 2-3 phrases : ce que fait l'attaquant, ce qu'il gagne, qui perd.

Périmètre
  - Programme : <Immunefi ...>
  - Asset in-scope : <adresse> sur <chaîne>
  - Commit / déploiement : <sha / adresse vérifiée>
  - Bloc de référence du fork : <numéro>

Cause racine
  - Fichier, contrat, fonction, lignes.
  - Ce que le code fait vs ce qu'il devrait faire (l'invariant violé).

Préconditions
  - Acteur : non privilégié (EoA avec X tokens)
  - État : <liquidity, réserves, prix, timing>
  - Montant / capital de départ : <X>

Séquence d'attaque (n appels)
  1. ...
  2. ...
  3. ...

Impact
  - Victime(s) : <vault, LPs, protocole>
  - Montant : <USDC / ETH / shares, calcul détaillé>
  - Avant / après : <balances>

PoC
  - Fichier : <test/Exploit.t.sol>, commande : forge test --match-test test_exploit -vvvv
  - Sortie attendue : <lignes clés>

Facteur atténuant / limites
  - ...

Fix suggéré
  - <patch de 3-5 lignes>

Divulgation
  - Je respecte la politique de publication du programme (catégorie <1/2/3>).
```

## Chiffrer l'impact sans se tromper
- Utiliser les soldes **du fork** : `token.balanceOf(vault)` au bloc de référence, pas le TVL global de DeFiLlama.
- Calculer le gain net : sortie − entrée − frais de swap − gas (en USD au prix du fork).
- Attention aux « fonds à risque » vs « fonds extractibles » : si le bug nécessite que quelqu'un dépose dans la même tx, le montant extractible est limité par la liquidité disponible.
- Citer le prix (oracle ou pool) utilisé pour convertir.

## Erreurs qui font rejeter un bon bug
- Mauvais programme / mauvais asset (hors scope).
- Rôle trusted présenté comme attaquant (ex. keeper, operator, admin du timelock).
- Bug déjà couvert par un known issue / audit (le triager le classe « known »).
- PoC qui utilise `vm.store` ou `deal` pour créer la condition vulnérable.
- Plusieurs bugs mélangés dans un même rapport (1 rapport = 1 root cause).
- Sévérité surévaluée (downgrade → moins de payout, voire fermeture).
- Rapport style IA : fonctions inventées, lignes fausses, impact non chiffré.

## Après soumission
- Répondre aux questions factuellement, sans relance agressive.
- Si demandé : fournir le test complet + traces `-vvvv`.
- Attendre la fin de l'embargo avant toute publication/blog.
- Noter le retour du triager dans la [[Note cible]] pour améliorer la méthode.
