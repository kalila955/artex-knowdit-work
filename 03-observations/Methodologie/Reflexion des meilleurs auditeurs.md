---
tags: [methodologie, auditeurs, reflexion]
created: 2026-12-20
---

# La réflexion des meilleurs auditeurs

Synthèse de méthodes publiques (Hackenproof 2026, HackerNoon « first 20 minutes », Guardian « smart contract auditor », Dedaub, DeFiHackLabs/SunSec, articles « invariants first »). Ce sont les heuristiques humaines à encoder dans le harness et les prompts.

## 1. Auditer ≠ lire
- « Auditing isn't reading. It's building a mental model of a system, then probing that model for failure modes. » (Hackenproof)
- Modèle mental avant le code : qui détient l'argent, qui peut le bouger, quelles hypothèses de confiance, quels invariants.
- « Average auditors look for known patterns. Great auditors look for broken assumptions. »

## 2. Invariants d'abord, code ensuite
- Écrire les invariants **avant** d'ouvrir les corps de fonction : le protocole promet quoi ?
- Grille mentale : lignes = points d'entrée externes ; colonnes = invariants ; les cellules sont les zones de chasse.
- Lire ensuite chaque fonction comme « quel invariant est touché ici, et comment le casser ? » (et non « que fait cette fonction ? »).

## 3. Suivre l'argent (le chemin direct vers les crits)
Pour chaque chemin qui déplace des tokens/ETH, de bout en bout :
- D'où vient le transfert, où va-t-il ?
- Les soldes sont-ils mis à jour avant ou après le transfert ?
- Le retour de `transfer`/`transferFrom` est-il vérifié ?
- Token non standard (fee-on-transfer, rebasing, ERC-777 hooks) ?
- Que se passe-t-il si le transfert échoue silencieusement ?
Spécifique par domaine (Dedaub) : tokens → minting, fees, règles de transfert ; lending → prix, liquidations, intérêts ; DEX → swap math, slippage.

## 4. Lire en machines à états
- Ne pas lire ligne par ligne au début : carte des fonctions et des appels (où l'état change, où les invariants peuvent casser, où le contrôle est perdu).
- Parcours « money in / money out / qui peut bouger sans avoir déposé » (HackerNoon).
- Inventaire des clés d'unicité : chaque clé de stockage écrite, qui contrôle chaque composant (nonce, hash, epoch, id).

## 5. Trois façons de trouver un critical (Guardian)
1. Lire le code et remarquer le bug.
2. Écrire le test qui l'expose.
3. Écrire un invariant et laisser le fuzzer le casser.
Les meilleurs utilisent les trois. Un invariant cassé donne l'impact d'abord ; on remonte à la cause racine.

## 6. Discipline de session
- Sessions de 90 minutes avec un objectif écrit (Guardian).
- Diagrammes, tableau blanc pour les maths et les chemins d'attaque.
- Persévérance : revenir un 9e fois sur un fichier.
- Nouvelle perspective à chaque passe (ou un binôme) : relire avec un autre angle (comptabilité, contrôle d'accès, économie, ordre des appels).
- Écrire chaque idée ; tuer vite les leads non testables.
- Après chaque concours/audit raté : étudier chaque finding manqué (la boucle d'amélioration la plus rentable).

## 7. Le drill des 20 premières minutes (HackerNoon)
1. Vérifier que le bytecode déployé correspond au code, lire les args du constructeur.
2. Dessiner : où entre la valeur, où elle sort, qui peut la bouger sans déposer.
3. Inventorier chaque clé d'unicité (hash, nonce, merkle leaf…) → chercher le champ contrôlé par l'appelant.
4. Lister les pouvoirs de l'owner, les pauses, les `break` dans les boucles ordonnées par l'utilisateur.
5. **Écrire le PoC avant la prose.**

## 8. Questions d'attaque (à poser à chaque fonction)
- « Si j'avais 10 M$ et des flash loans illimités, qu'est-ce que je tenterais ? » (Hackenproof)
- Que se passe-t-il si j'envoie de l'ETH/token directement au contrat ? (`selfdestruct`, donation)
- Quels sont les acteurs et leurs pouvoirs réels (pas documentés) ?
- Quel ordre d'appels casse l'invariant ? (séquence, pas fonction isolée)
- Quelles hypothèses le programme déclare-t-il « trusted » ? (sinon le finding est rétrogradé)
- Le code fait-il ce que la doc promet ? (gap intention/implémentation = bug)
- Quel est l'état intermédiaire entre deux mises à jour, et peut-on le lire/exploiter (reentrancy read-only, oracle) ?

## 9. Du lead au finding
- Un lead = propriété violée + acteurs + état + séquence + impact (sinon c'est du bruit).
- Tester sur fork avec des acteurs non privilégiés ; PoC minimal ; chiffres avant/après ; rejouer sur un anvil neuf.
- Ne pas confondre « ça a l'air dangereux » et « c'est extractible » : l'impact se chiffre en USD au bloc de référence.
- Vérifier unicité (known issues, audits, Solodit) avant d'écrire le rapport.

## 10. Ce que regardent les meilleurs en premier (ordre de priorité)
1. Contrôle d'accès / initialisation / proxy (SC01, SC10).
2. Comptabilité des shares/vaults/4626 (SC02, SC07).
3. Prix & oracles, flash loans (SC03, SC04).
4. Ordre des mises à jour / reentrancy / hooks (SC06, SC08).
5. Arrondis & échelles (SC07).
6. Signature / permit / nonce (SC05).
7. Incitations, epochs, récompenses, liquidations.

Voir [[OWASP SC Top 10 2026]], [[Classes de bugs critiques DeFi]], [[Workflow 10 etapes]].
