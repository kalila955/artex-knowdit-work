---
tags: [owasp, attaques, checklist]
created: 2026-12-20
source: Zealynx « OWASP Smart Contract Top 10 2026 » (2026)
---

# OWASP Smart Contract Top 10 — 2026

Liste 2026 (scs.owasp.org) et questions d'audit correspondantes. Utilisée par les programmes et les outils IA (QuillAudits skills, etc.).

## SC01:2026 — Access control vulnerabilities
- `tx.origin`, `msg.sender` vérifié partout ? rôles checkés sur chaque fonction privilégiée ?
- Initializer callable plusieurs fois ? `_disableInitializers()` dans le constructeur de l'impl ?
- Rôles `operator`/`keeper`/`manager` peuvent-ils faire des actions réservées à `owner` ?
- Vérifier les domaines de confiance : un `operator` peut-il changé ce que `owner` a fixé ?
- Grep : `tx.origin`, `onlyOwner`, `onlyRole`, `require(msg.sender`, `initialize(`

## SC02:2026 — Business logic vulnerabilities
- 1ère catégorie de pertes en 2025. Le code fait ce qu'il dit, mais casse une règle du protocole.
- Questions : peut-on sauter une étape (cooldown, lockup, epoch) ? réentrer dans un état intermédiaire ? exploiter l'ordre des opérations ? dépasser un cap ? réutiliser un identifiant/epoch ?
- Méthode : écrire les invariants du protocole (docs, whitepaper) puis chercher par séquences (fuzzing stateful, simulation manuelle).
- Lire aussi : [[Classes de bugs critiques DeFi]].

## SC03:2026 — Price oracle manipulation
- Spot prices (Uniswap V2/V3 pool) utilisés comme oracle ? TWAP manipulable (flash loan, faible liquidité) ?
- Fenêtre du TWAP vérifiée à **l'exécution** et pas seulement à la création ?
- Oracle A → il faut déplacer le prix A avec du capital ; calculer le coût vs le gain.
- Chainlink : staleness, `latestRoundData` round complet, décimales, séquence de L2.
- Grep : `getReserves`, `slot0`, `observe`, `latestRoundData`, `price0CumulativeLast`

## SC04:2026 — Flash loan–facilitated attacks
- Toute hypothèse d'attaquant doit considérer un capital flash-loanable (Aave/Balancer/Uniswap).
- Les invariants « prix stable », « collatéral sain », « ratio de shares » doivent tenir sous flash loan.
- Outils : `vm.createSelectFork` + prêt flash réel dans le test, ou simulateur (deal temporaire uniquement si c'est la source légitime du capital — pas pour fabriquer l'état).

## SC05:2026 — Lack of input validation
- `address(0)`, `msg.sender`, longueur des arrays, doublons, plafonds, `deadline`, `minOut`.
- Paramètres utilisateur non bornés → DOS ou comptabilité fausse.
- Grep : `function .*\\(.*external` et vérifier chaque paramètre.

## SC06:2026 — Unchecked external calls
- `call` sans vérification de retour, `transfer` vs `safeTransfer`, ETH forcé via `selfdestruct`.
- Callbacks entrants (ERC721 `onERC721Received`, ERC1155, ERC777, `receive`) : réentrance cross-function ?
- `try/catch` masque des échecs.

## SC07:2026 — Arithmetic errors (rounding & precision)
- Arrondi dans le sens de l'utilisateur vs protocole ; division avant multiplication ; `1 wei` d'inflation de shares (ERC4626 inflation/donation attack).
- Échelles incohérentes (10 000 vs 1 000 — cf. exploit Uranium $8,59 M dans A1).
- Formule d'index (reward per share, cumulatives) : dépassement, ordre des mises à jour.
- Outils : fuzz `invariant_` avec montants proches de 0 et proches de `type(uint256).max` (bornés).

## SC08:2026 — Reentrancy attacks
- Cross-function, read-only reentrancy (view utilisée par un autre protocole pendant l'appel), cross-contract.
- CEI (checks-effects-interactions) partout ? `nonReentrant` sur toutes les fonctions qui modifient les soldes, pas seulement le retrait ?
- Grep : `.call{`, `safeTransfer`, `mint(`, `burn(`, hooks.

## SC09:2026 — Integer overflow and underflow
- Unchecked blocks, casting (downcast), `int`/`uint`, `mulDiv` arrondis, `unchecked { ... }`.
- Le compilateur ≥0.8 protège l'arithmétique standard mais pas les casts ni les blocs `unchecked`.

## SC10:2026 — Proxy & upgradeability vulnerabilities
- Proxies custom = zone à risque. Initialisation, stockage (slots), autorisation d'upgrade (UUPS `_authorizeUpgrade`), Beacon, Diamond.
- Vérifier : `constructor` des impls, `initialize()` sur le proxy, gaps de stockage, upgrade sans timelock, `selfdestruct` dans impl.
- Grep : `upgradeTo`, `_authorizeUpgrade`, `initializer`, `storageGap`, `delegatecall`.

## Comment auditer la liste (méthode)
1. Mapper les frontières de confiance : chaque fonction public/externe, chaque appel sortant, chaque dépendance.
2. Définir 10+ invariants en clair.
3. Les traduire en tests de propriété : Foundry fuzz/invariant, Médusa/Echidna pour les campagnes longues, Halmos/Certora pour les propriétés critiques.
4. Outillage par catégorie (SC07 → Halmos sur les identités de conversion ; SC02 → fuzzing stateful).
5. Comparer avec les incidents 2025-2026 (voir [[Classes de bugs critiques DeFi]]).
