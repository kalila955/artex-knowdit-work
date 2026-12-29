---
tags: [methodologie, workflow]
created: 2026-12-20
---

# Workflow 10 étapes — de la cible au PoC

Synthèse opérationnelle tirée de Guardian (« AI Bug Bounty Hunting for Web3: What Works in 2026 », 12 nov 2026), du guide d'audit IOCsec et de la méthode immunefi.

## 1. Geler la cible
- Commit exact, adresses déployées, chaîne, bloc de référence, configuration in-scope.
- Lire la page du programme : scope, **out of scope**, trust assumptions (« deployed contracts are trusted »), known issues, barème, règles IA.
- Écrire dans [[Note cible]] : référence du scope + date de vérification.

## 2. Charger le contexte
- README, docs, whitepaper, specs, audits précédents, forum de disclosure.
- Répondre à : qui détient les fonds ? qui peut appeler quoi ? quels rôles sont « trusted » selon le programme ? quels invariants le protocole revendique-t-il ?

## 3. Cartographier (recon)
- Liste de toutes les fonctions qui déplacent des fonds, mintent/burnent des shares, liquidént, lisent un prix, ou font un `call` externe.
- Carte des rôles (owner, operator, keeper, guardian, multisig, timelock) et de leurs pouvoirs réels.
- Diagramme des appels inter-contrats (utiliser Slither `call-graph`, ou grep + Aderyn).
- Pour chaque flux : token d'entrée, token de sortie, formule de comptabilité, stockage mis à jour.

## 4. Écrire les invariants en anglais clair
10 invariants minimum pour un protocole non trivial. Exemples :
- « totalAssets() ≥ somme des actifs détenus par les utilisateurs »
- « un utilisateur ne peut retirer plus que ses dépôts + gains »
- « le prix de l'oracle ne peut pas être déplacé sur un même tx par un non-whiteliste »
- « la somme des parts est toujours ≤ totalSupply »
- « un non-admin ne peut jamais changer un paramètre de risque »

## 5. Choisir les outils
- Statique : Slither, Aderyn (1er passage, sortie filtrée : c'est une source de leads, pas un rapport).
- Fuzz : Foundry `testFuzz` pour 1 appel ; `invariant_` + handlers pour les séquences.
- Formel ciblé : Halmos / Kontrol sur les propriétés critiques (comptabilité).
- Recherche : Solodit (50k+ findings), DeFiHackLabs, Phalcon/Tenderly pour tracer une tx réelle.

## 6. Générer les hypothèses (IA + humain)
Une hypothèse exploitable contient : **propriété violée**, **acteurs**, **état de départ**, **séquence d'appels**, **impact**.
Tout le reste est du bruit. Voir prompts dans [[IA prompts et workflow]].

## 7. Tester chaque lead sur un fork local
- `vm.createSelectFork($RPC, BLOCK)` ; acteurs réalistes (`address(0xBEEF)`, comptes non privilégiés) ; montants réalistes.
- Interdits : `vm.store`, `deal` pour fabriquer l'état vulnérable, `vm.prank(admin)` (sauf pour reproduire une condition déjà atteignable par un attaquant — et le documenter).
- Format : test unitaire `test_exploit` qui assert le gain de l'attaquant et la perte du protocole en chiffres.

## 8. Minimiser et rejouer
- Réduire la séquence, supprimer tout ce qui n'est pas nécessaire.
- Rejouer avec `forge test --match-test test_exploit -vvvv` sur un anvil neuf (le grader de SCONE-bench redémarre anvil pour empêcher l'état pré-préparé).
- Vérifier que le gain net est positif (frais, slippage, gas).

## 9. Chiffrer l'impact et choisir la sévérité
- Valeur réellement extractible au bloc de référence (pas le TVL total si la faille ne touche qu'un vault).
- Comparer au barème du programme (Immunefi : Critical = ≥ 10 % des fonds ou ≥ $X ; Impact direct « loss of funds »).
- Vérifier unicité (known issues, audits, Solodit, rapports du programme) et scope.

## 10. Rédiger et soumettre
- Rapport rédigé par un humain ; l'IA reformule seulement. Voir [[Rapport et severite]].
- Inclure le PoC, les commandes, les adresses, les chiffres avant/après.
- Respecter la politique de publication (Immunefi catégories 1-3 / délais 21 jours, etc.).
- Après triage : répondre factuellement, pas de spam de relance.

## Table de preuve (à joindre à chaque candidat)
| Check | Preuve à garder | Red flag |
|---|---|---|
| Reachability | test qui passe sur le commit épinglé | revert, ou code inexistant |
| Préconditions | état, acteurs, timing exacts | exige un admin ou un rôle trusted |
| Impact | balances avant/après chiffrées | « pourrait mener à une perte » |
| Reproductibilité | une commande unique | ne marche qu'avec un état édité à la main |
| Unicité | known issues + rapports passés | déjà signalé / audit connu |
| Scope | asset listé in-scope | contrat tiers / oracle |
| Sévérité | barème du programme appliqué par soi-même | sévérité copiée du modèle |

## Anti-patterns de méthode
- Confondre « le code fait ce qu'il dit » avec « bug » : la majorité des critiques payées sont des **business logic errors** (la moitié des 360+ crits publics de Guardian sont classés Logical Error) ou des erreurs de codage simples (Zellic : ~70 % des bugs, même crits/highs, sont des coding mistakes).
- Empiler 10 leads sans en tester aucun.
- Oublier que l'IA est non déterministe et peut citer une fonction qui n'existe pas : vérifier chaque ligne citée.
- Traiter un keeper/bridge/oracle comme non fiable alors que le programme l'exclut (→ finding rétrogradé Informational).
