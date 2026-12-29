---
tags: [regles, ia, immunefi, disclosure]
created: 2026-12-20
---

# Règles IA et plateformes (état 2026)

Sources : Immunefi Rules (immunefi.com/rules/), Guardian « AI Bug Bounty Hunting for Web3: What Works in 2026 » (12 nov 2026, mis à jour 24 nov 2026), HackerOne Code of Conduct (avril 2026), Cantina ToS (23 oct 2026), HackenProof Multipli (12 août 2026), Sherlock platform rules.

## Ce que dit chaque plateforme
| Plateforme | Règle IA | Conséquence |
|---|---|---|
| **Immunefi — Rules** | Interdit les rapports « AI-generated/automated scanner » qui n'apportent pas les informations requises sur l'impact pour l'asset | suspension temporaire ou ban, zéro payout |
| **Immunefi — Researcher Terms (9 sept 2026)** | Interdit de soumettre des rapports générés par IA ou scanner automatisé (plus large que les Rules) | suspension, ban, forfeiture du payout |
| **Immunefi — Studio (18 nov 2026)** | Review de draft : vérifie doublons et known issues avant soumission ; si validé, pas de frais de soumission | outil côté chercheur |
| **Cantina (23 oct 2026)** | Le chercheur doit relire et vérifier personnellement chaque soumission | dépôt perdu, suspension si abus |
| **HackenProof Multipli (12 août 2026)** | Rapports IA sans PoC exécutable rejetés | rejet |
| **Sherlock** | Pas de règle IA spécifique ; 1 vuln in-scope par rapport | retrait, ban, payout retenu si abus |
| **HackerOne (avril 2026)** | IA autorisée (recon, découverte, PoC, édition) mais le chercheur est responsable de chaque soumission ; volume low-quality = avertissement → ban 12 mois → ban permanent | |

## Conséquence pratique
1. **Toujours** écrire le rapport soi-même ; l'IA sert à explorer, scripter, reformuler.
2. **Toujours** joindre un PoC Foundry exécutable, sur fork local, avec l'état épinglé.
3. Ne jamais soumettre une liste de leads non validés. Un seul rapport par bug / par chaîne d'attaque.
4. Vérifier les known issues du programme **et** les audits précédents (le programme peut classer en « known »).
5. Vérifier la politique de publication : Immunefi catégorie 2 → 21 jours de review avant publication ; catégorie 3 → accord explicite.
6. Pas de test sur le live, pas de scan agressif, pas d'accès non autorisé à des données hors scope.

## Ce qu'est un « AI slop » (à ne jamais produire)
- Référence à des fonctions qui n'existent pas, ou mauvais fichier/ligne.
- Impact vague (« pourrait mener à une perte de fonds ») sans chiffres.
- Précondition inatteignable ou exigeant un rôle trusted.
- Pas de repro (commande unique), ou repro qui dépend d'un état bricolé.
- Sévérité gonflée sans respecter le barème du programme.

## Signaux de qualité d'un rapport (vu par les triagers)
- Titre factuel : « `Vault.redeem()` can be drained via share price inflation when totalAssets()==0 »
- Chemin d'appel exact, valeurs numériques avant/après.
- Bloc/commit épinglé, adresses, commandes.
- PoC court, lisible, sans cheatcode qui invente l'état.
- Proposition de fix en 3-5 lignes (optionnel mais apprécié).

## Rappels de disclosure
- Ne pas publier le détecté avant embargo.
- Ne pas contacter des tiers, ne pas utiliser le bug pour prendre des fonds.
- Si le protocole a fermé son programme : ne pas soumettre, chercher un canal de responsible disclosure.
- Voir [[Workflow 10 etapes]] et [[Rapport et severite]].
