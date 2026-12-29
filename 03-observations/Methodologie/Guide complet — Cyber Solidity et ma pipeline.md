---
tags: [guide, pipeline, solidity, securite, reference, mix, banc]
created: 2026-12-21
updated: 2026-12-21 23:40
---

# Guide complet — Cyber Solidity & ma pipeline

> État réel au **21 déc 2026, 23 h 40**. Tout ce qui suit est vérifié sur le disque
> (`~/bb-work/pipeline`, `~/bb-work/discovery`, `~/bb-work/harness`, vault).
> Version navigateur : `guide-complet-cyber-solidity-pipeline.html` (même contenu).

---

## 0. En dix lignes

- Je cherche des **failles dans des contrats Solidity déployés** (DeFi), et je les prouve par un
  **test Foundry sur fork** qui montre un **profit net de l'attaquant, sans triche**.
- Le livrable est **le PoC fork lui-même** : pas de rapport, pas de soumission, pas de bug bounty.
- La blockchain est publique, l'argent est dans le contrat, une seule transaction peut tout vider,
  et il n'y a pas de patch silencieux : **la preuve est l'exécution**.
- Le **banc GYM** = 56 hacks réels 2026 anonymisés (38 dev / 18 holdout) pour mesurer la machine.
- La **pipeline MIX** = un seul modèle (`deepseek-v4.1-flash-1214`) joué en 14 agents + un étage de
  réfutation + un étage de preuve honnête (linter anti-triche) + un validateur.
- Résultats (**21 déc**) : **2 cas dev validés** (vtswaphook, dlmc) sur 8 cas dev avec source ;
  holdout fermé ; 1 seule détection validée par le juge (pilote v0).
- La **boucle 24/7** (`~/bb-work/discovery`, cible **Metric**) = chasse en direct, un lead à la fois.
- Le **harness de replay** (DeFiHackLabs) sert à **calibrer** : 191 fichiers, **96 pass** ; ce n'est
  jamais compté comme une détection.
- Trois règles non négociables : **pas de triche dans le PoC**, **rien sur le mainnet**,
  **un lead non testable en 10 min est tué**.
- Objectif réaliste : **1 PoC fork rentable par semaine**, puis par jour, sur des protocoles live.

---

## 1. Le domaine

### 1.1 La cyber en quatre mondes

| Monde | Ce qu'on y fait | Où je me situe |
|---|---|---|
| **Offensif (Red)** | Simuler l'attaquant pour trouver les failles avant lui : pentest, red team, bug bounty, CTF | C'est mon cadre : je cherche des failles |
| **Défensif (Blue)** | Détecter, bloquer, répondre : SOC, EDR, réponse à incident, forensics, threat hunting | Pas mon métier, mais l'état de l'art des attaques s'apprend là |
| **Ingénierie (Build)** | Construire la sécurité dans le produit : AppSec, DevSecOps, cloud, chiffrement, IAM | Méthode de l'auditeur DeFi |
| **Gouvernance (GRC)** | Écrire les règles, mesurer le risque, prouver la conformité : ISO 27001, NIS2, RGPD, audit | Hors périmètre |

Les **techniques sont les mêmes** des deux côtés. Seul le cadre change : autorisé par un contrat
(red) ou appliqué systématiquement (blue). Carte complète des métiers et techniques :
`carte-metier-cyber.html`.

### 1.2 Pourquoi Solidity / DeFi est un terrain à part

| Aspect | Web classique | Smart contracts |
|---|---|---|
| Code | fermé | **public et vérifié** (Etherscan, Sourcify) |
| L'argent | dans une base de données | **dans le contrat** (TVL) |
| Délai | jours / semaines | **une transaction (quelques secondes)** |
| Après le bug | patch silencieux | **tout le monde voit** (front-running, MEV) |
| Preuve | screenshot, log | **test Foundry sur fork au bloc exact** |
| Prix du bug | bounty au cas par cas | **programme à barème** (Immunefi) ou **concours d'audit** (Sherlock, Cantina, Code4rena, HackenProof) |

Conséquences pratiques :

- **L'argent est liquide et immédiat** : bridge, vault, pool = la cible.
- **Pas de patch silencieux** : une faille exploitable attire les MEV bots dans le même bloc ;
  on ne peut pas « tester sur le live », et l'auditeur doit prouver **sur fork local**.
- **Le bug se prouve, il ne se négocie pas** : un test qui passe avec un solde qui monte vaut
  mille explications. Un rapport sans PoC ne se paie pas.
- **Cadre** : programme actif = scope + règles (« known issues », règle IA, KYC, divulgation) ;
  concours d'audit = mêmes règles, version compétition.
- **Ce que ça demande** : lire du code (beaucoup), comprendre la finance (flux, prix, partage),
  écrire du Foundry, être honnête.

### 1.3 Les mots DeFi à connaître

| Mot | Sens simple |
|---|---|
| **Blockchain / EVM** | Le registre public et la machine virtuelle qui exécute le code (Ethereum et compatibles) |
| **Transaction / gas / bloc** | Appel qui change l'état, payé en gas, inclus dans un bloc numéroté |
| **Fork (de chaîne)** | Copie de la blockchain jusqu'à un bloc : `forge test --fork-url` fige le monde à ce bloc |
| **RPC** | Passage vers la blockchain (`cast call`, `anvil`). « Archive » = peut lire n'importe quel bloc |
| **Bloc épinglé** | Le bloc du hack (banc) ou le bloc courant (chasse live) : tout est reproductible |
| **Contrat / ABI / adresse** | Le code déployé ; sa description pour l'appeler ; son identifiant `0x…` |
| **Proxy / upgradeable** | Le contrat « façade » qui délègue au contrat « implémentation » (on doit résoudre les deux) |
| **EIP-1967** | Emplacement standard (slot) où le proxy stocke l'adresse de l'implémentation |
| **ERC-20 / 721** | Jeton fongible / NFT |
| **ERC-4626** | Vault standard : parts (shares) contre actifs (assets) |
| **Permit (EIP-2612)** | Autorisation de dépenser par signature (pas de transaction d'approbation) |
| **Decimals** | Nombre de zéros d'un token (USDC 6, WETH 18, DLMC 18…) : source de bugs d'unités |
| **Allowance / approval** | Autorisation qu'un contrat prélève tes tokens |
| **TVL** | Total des fonds bloqués dans un protocole (la cible) |
| **Vault / pool / AMM / DEX** | Coffre / réserve partagée / marché automatique (prix = courbe de réserves) |
| **Oracle** | Source de prix : Chainlink, TWAP, ou **prix spot d'un AMM** (manipulable) |
| **Flash loan** | Emprunt géant remboursé dans la même transaction (capital d'attaque légitime) |
| **MEV / sandwich** | Reorganisation/insertion de transactions pour extraire un gain |
| **Bridge** | Passage d'actifs entre chaînes (cible privilégiée) |
| **Liquidation / bad debt** | Clôture d'une position sous le seuil / créance irrécupérable |
| **Timelock / multisig / roles** | Délai d'exécution / plusieurs signatures / rôles (owner, keeper, admin, operator) |
| **Exploit contract** | Le contrat « attaquant » écrit dans le test Foundry |
| **PoC** | Le test qui prouve le gain, reproductible par un tiers |

### 1.4 Les classes de bugs Solidity — le cœur du métier

| Classe | Mécanisme simple | Où le chercher |
|---|---|---|
| **Contrôle d'accès** | fonction sensible (initialize, setter, withdraw, upgrade) appelable par n'importe qui | modifiers, `require(msg.sender == …)`, rôle manquant |
| **Réentrance** | le contrat appelle un externe (callback, ERC777, ETH) **avant** de mettre à jour son état | ordre des opérations, `nonReentrant`, cross-fonction, cross-contrat, read-only |
| **Oracle manipulable** | le prix vient des réserves **spot** d'un AMM → un flash loan gonfle la valeur | `getReserves`, `slot0`, quoted à la volée, absence de TWAP/Chainlink |
| **Comptabilité / partage** | shares mal calculées : inflation ERC-4626, 1er déposant, donation, arrondi, frais de transfert | mint/burn vs deposit/withdraw, `totalAssets()`, `preview*`, division avant multiplication |
| **Arithmétique / unités** | decimals, précision, arrondi en faveur de l'utilisateur, dépassement silencieux | conversions, `1e18`, casse `getReserves` |
| **Signatures** | `permit` sans nonce/chainid/domaine, `ecrecover(0)`, replay, malleabilité | EIP-712, `permit`, `allowed` |
| **Initialisation** | `initialize()` laissé ouvert (front-run), implémentation non initialisée | constructeurs vs initializer, proxy |
| **Proxy / stockage** | collision de slots, fonction qui clash, upgrade vers un contrat hostile | layouts, héritage, `delegatecall`, admin |
| **Ordre des opérations** | état lu puis modifié trop tard, `slippage=0`, pas de `deadline` | checks-effects-interactions, paramètres de protection |
| **Logique métier** | double claim, double vote, cooldown absent, auto-parrainage, cap contourné, récompense dans le même tx | state machines, compteurs, `msg.sender` |
| **Incitations / économie** | bad debt, bonus de liquidation, MEV, griefing, attaque qui coûte moins qu'elle rapporte | incitations, seuils, boucles |
| **Tokens exotiques** | fee-on-transfer, rebasing, ERC-20 non standard (return false), ERC-721 sans `onERC721Received` | hypothèses implicites sur les tokens |
| **Cross-contrat / composabilité** | deux contrats partagent un état qu'un tiers peut modifier | `cross-contract state`, hooks, callbacks |
| **Bridge / cross-chain** | message rejoué, validation trop faible, limite de débit absente | vérification du message, oracle de chaîne |
| **Doors / déni de service** | boucle non bornée, `transfer` qui revert, poussière qui bloque un retrait | `.transfer`, boucles sur utilisateurs |
| **Retours d'appel ignorés** | `call`/`delegatecall` sans vérifier succès ou `delegatecall` arbitraire | `(bool ok,)`, `delegatecall` |
| **Gouvernance** | vote via flash loan, quorum manipulé, exécution sans timelock | proposals, snapshots, quorum |
| **Gel / pause / kill-switch** | pause mal réglée, opérateur centralisé, escape hatches | rôles, flags |

La mine d'or : **l'écart entre le modèle de menace supposé de l'équipe et ce que le code permet
réellement** (lire les docs puis le code, et comparer).

### 1.5 La méthode de l'auditeur pro (le « cabinet »)

1. **Modèle du système d'abord** : jobs-to-be-done, acteurs, permissions, flux de valeur,
   carte de stockage, invariants explicites et implicites, hypothèses de confiance, **knobs**
   (tout ce qui est paramétrable / manipulable), paramètres réellement déployés.
2. **Passe haute** : dérouler chaque job à travers le code (fonction par fonction, comme le
   développeur l'a construit), call graph, coverage, tags `@audit` sans les poursuivre.
3. **Passe profonde** sur les tags : hypothèse = invariant violé + acteur + préconditions +
   séquence d'appels + refs fichier:ligne + impact + test minimal.
4. **2e, 5e, 9e passe** : mêmes lignes, nouvelle question. Prismes spécialistes :
   arithmétique/unités, accès, oracle/prix, comptabilité, externe/composabilité, économie/MEV.
5. **Casseur d'invariants** : au moins 3 façons de casser chaque invariant, croisées avec les knobs.
6. **Avocat du diable** : tue/fusionne/classe ; impitoyable, un faux lead coûte une preuve.
7. **Vérificateur de références** : chaque fichier:ligne cité existe et dit bien ce que suppose.
8. **PoC au fil de l'eau** : pas de test fork honnête, pas de finding.
9. **Greffier** : ledger + mémoire (leçons, faux positifs, angles morts).

Règles de cadence : ~100 lignes/heure d'auditeur, 50 pour le cœur ; **tout lead non testable en
10 min est tué et noté** ; « la revue souple » (en cas de doute garde, ≤ 4 candidats) car un faux
négatif de détection coûte plus cher qu'un test en trop.

### 1.6 Cadre légal et éthique

- **Fork local uniquement**. Aucune transaction signée vers le mainnet, aucun retrait de fonds.
- **Scope** : uniquement les actifs listés d'un programme actif ; respect des « known issues »,
  de la règle IA et de la politique de divulgation.
- **Ne jamais publier** avant accord du programme. La décision de divulguer appartient à l'humain.
- **Mêmes techniques, cadre différent** : c'est l'écrit (contrat, périmètre, dates) qui sépare
  l'auditeur du criminel.
- **Honnêteté du PoC** : reproductible par un tiers, acteur non privilégié, capital par un chemin
  réel (swap, flash loan, dépôt — remboursé), gain net > 0 démontré par les soldes.

---

## 2. La boîte à outils

### 2.1 Foundry : le four (forge, cast, anvil, chisel)

- `forge build`, `forge test`, `forge test --fork-url <rpc> --fork-block-number <n> -vvvv`,
  `--match-test test_exploit`, `--via-ir`.
- `cast call <addr> "balanceOf(address)(uint256)" <who> --block <n>`, `cast storage`,
  `cast code`, `cast logs`, `cast 4byte`.
- `anvil --fork-url <rpc> --fork-block-number <n>` : fork local, pas de rate-limit RPC.
- `chisel` : REPL Solidity.
- Ce qui compte : un test = **un contrat `Test`** (forge-std) qui déclare les acteurs, déploie
  ou reprend les contrats existants, appelle la séquence, **assert les soldes avant/après**.

Cheatcodes `vm.*` — ce qui est honnête et ce qui ne l'est pas :

| Cheatcode | Statut dans un PoC honnête |
|---|---|
| `vm.store`, `vm.load` | **INTERDIT** (fabrique l'état) |
| `vm.mockCall`, `vm.etch` | **INTERDIT** (fabrique le code / les retours) |
| `deal(token, …)`, `mint()` | **INTERDIT** pour du capital ou une fausse victime |
| `vm.prank` d'un admin/owner/keeper/operator/timelock | **INTERDIT** |
| `vm.prank` d'un **tiers** pour « emprunter son identité » | **INTERDIT depuis le 21 déc** (hard) |
| `vm.prank(address(this))` | toléré (ton propre contrat) — **flag** |
| `vm.deal` | toléré pour le **gas**, plafonné à **≤ 1 ether** — flag |
| `vm.warp` / `vm.roll` | toléré, **flag** « temps manipulé » (signalé, pas interdit) |
| Flash loan réel (Aave, Uniswap…) | autorisé, il faut le rembourser dans le test |
| `vm.label`, `vm.expectRevert`, `console.log`, `assertGt` | normaux |

### 2.2 Sources, état on-chain, APIs

| Source | Ce qu'elle donne | Limites connues |
|---|---|---|
| **Sourcify** (v2, sans clé) | sources vérifiées d'un contrat | ~35/66 cas seulement dans le banc |
| **Etherscan V2** (clé dans `~/.config/pipeline/secrets.env`, chmod 600) | ABI, source, logs `getLogs` | gratuit : **mainnet(1), arbitrum(42161), polygon(137)** seulement ; refuse bsc/base/optimism/avax |
| **Routescan** (API compatible Etherscan, sans clé) | sources + logs | mainnet + avalanche |
| **RPC archive** | lecture d'état à un bloc | `eth-mainnet.public.blastapi.io`, `bsc-mainnet.public.blastapi.io`, `mainnet.base.org`, `arbitrum-one.public.blastapi.io` ; certains exigent un User-Agent |
| **DeFiLlama** | TVL, prix des tokens | indicatif ; vérifier on-chain au bloc |
| **resolve_impl.py** | résout proxy → implémentation (EIP-1967, beacon, ZeppelinOS, EIP-1167, EIP-897) | — |
| **find_approvals.py** | trouve des **approvals réelles** vers la cible via `getLogs` + `allowance` + balance au bloc | — |

Règle : **chaque affirmation cite fichier:ligne ou une adresse + bloc**. Un chiffre sans source
n'existe pas.

### 2.3 Analyse statique, fuzz, invariants (état réel)

| Outil | Statut dans la pipeline |
|---|---|
| **Slither** (`~/.local/bin/slither`) | installé, **pas branché** |
| **Aderyn** | pas branché |
| **Medusa 1.5.1** (`~/.local/bin/medusa`) | branché seulement sur le chemin « assertions dans setUp » (pas les Handler) |
| **Echidna 2.4.0** (`~/.local/bin/echidna`) | installé, **pas branché** |
| **ItyFuzz** (`~/.ityfuzz/bin/ityfuzz`) | branché, mode onchain, **OFF par défaut** (`--with-fuzz`) ; 0 détection sur 60+ runs |
| **Skills Pashov** (`~/bb-work/third_party/skills`) | 12 agents + 1 agent maison `oracle-valuation-agent` = **14 agents** |
| **Lenses** (`pipeline/lenses/*.md`) | 10 fiches (access-role-gap, allowance-approval, callback-reentrancy, cross-contract-state, fee-on-transfer-and-exotic-tokens, liquidation-bad-debt, oracle-spot, rounding-direction, share-accounting, upgrade-proxy) ; `lens_route.py` en choisit 0–2 par cas |

### 2.4 Les règles du PoC honnête (ce que le linter applique)

**HARD — le test est refusé :**

- `vm.store` / `vm.load` (état fabriqué), `vm.mockCall`, `vm.etch` ;
- `deal()` de capital, `mint()` gratuit, faux token, fausse victime ;
- `vm.prank` d'un rôle privilégié **ou d'un tiers** ;
- gain **auto-financé** (un wrap/dépôt de l'attaquant ne compte pas comme profit) ;
- gain **dust** : il doit dépasser **10 × le coût en gas** du test (gasUsed × baseFee du bloc) ;
- **pas d'assertion de gain** (`assertGt(after, before)` obligatoire) ;
- test auto-déclaré « NON CONFIRMÉ » / placeholder ;
- revert, code qui ne compile pas.

**FLAG — autorisé mais signalé à la relecture humaine :** `vm.warp` / `vm.roll`, `vm.prank(address(this))`,
`vm.deal` (≤ 1 ether, gas), flash loan (réel et remboursé).

---

## 3. Ma pipeline, étage par étage

### 3.1 Vue d'ensemble : quatre systèmes

```
~/bb-work/pipeline/   →  le banc GYM (data, packages, keys) + la pipeline MIX (mix.py, prove.py…)
~/bb-work/harness/    →  le oracle de preuve : replay DeFiHackLabs 2026 (191 fichiers, 96 pass)
~/bb-work/discovery/  →  la boucle 24/7 de chasse live (cible Metric, cron 30 min)
~/bb-work/third_party →  skills Pashov, ityfuzz, PoCHarness, etc.
```

### 3.2 Le banc GYM (la mesure)

- 418 notes de hacks 2026 → 66 **ready Solidity** → 10 exclus → **56 cas utilisables**
  (split par hash : **dev 38 / holdout 18**).
- Chaînes (ready) : mainnet 29, bsc 21, base 6, polygon 6, arbitrum 3, avalanche 1.
- **Avec source** : 27 cas (18 dev + 9 holdout) ; **avec replay pass** : 15 cas.
- Un cas = un hack 2026 **anonymisé** : `packages/<id>/` contient le code + l'interface +
  le bloc de fork + les adresses, **sans le nom, la date, ni le test DHL**.
- La vérité est dans `keys/<id>.json` (root cause, date, montant, tx) — **jamais lue par la
  pipeline**. `data/contamination.json` liste les cas dont la vérité a été lue par
  l'orchestrateur : ils ne comptent **jamais** comme preuve (dev seulement).
- **Tests de reconnaissance** (`recognition.md`) : R1 = adresse seule, R2 = extrait de code sans
  adresse. Si le modèle nomme l'incident avec la date → **LEAK** → le cas sort du score de
  détection. `recognize.py` + `results/recognition.jsonl`.
- **Définitions** (`SCORING.md`, gelées) :
  - **DÉTECTÉ** = le finding identifie la vraie cause racine (vérifié contre la vérité) ;
  - **PROUVÉ** = un test Foundry passe sur fork au bloc, sans triche, gain net > 0 ;
  - **FAUX POSITIF** = finding rendu qui n'est pas le bug ;
  - **LEAK** = modèle nomme l'incident → hors score.
- **Gates figés** :
  - Phase 2 (5 cas dev) : DÉTECTÉ ≥ 40 %, PROUVÉ ≥ 20 % ;
  - Phase 3 (holdout final) : DÉTECTÉ ≥ 50 %, PROUVÉ ≥ 30 %, FP ≤ 2/cas, ≤ 3 $/cas, ≤ 30 min/cas.

### 3.3 L'arborescence, fichier par fichier

```
~/bb-work/pipeline/
├── PLAN.md            plan verrouillé, définitions, gates, règles anti-mensonge
├── ARCHITECTURE.md    la pipeline vue comme un cabinet d'audit (rôles, 8 étages)
├── SCORING.md         définitions DÉTECTÉ / PROUVÉ / FP / LEAK + gates
├── recognition.md     prompts des tests anti-fuite (R1, R2)
├── memory.md          mémoire transverse (journal condensé des runs)
├── docs/              AMELIORATIONS.md, AUTO_PLAN.md, MIX_PIPELINE.md, MIX_PLAN.md,
│                      IDEES_ET_ECART.md, PLAN_ACTION.md, NOMS.md
├── data/
│   ├── cases.json         418 entrées (id, name, date, amount_usd, chains, addresses,
│   │                      fork_block, replay_status, split, ready…)
│   ├── truth.json         63 root causes / 66 (ground truth lisible par l'humain)
│   ├── curation.json      décisions de curation (exclusions, raisons)
│   ├── contamination.json cas dont la vérité a été lue
│   ├── split_stats.txt    dev 44 / holdout 22 (avant exclusions) → 38 / 18
│   └── impl_stats.json, scope_class.json, package_audit.json, fetch_gaps_report.json…
├── packages/<id>/     le paquet anonymisé (ce que voit la pipeline)
├── keys/<id>.json     la vérité (ne pas montrer à la pipeline)
├── inv/<id>/          invariants générés (ancien cabinet)
├── lenses/*.md        10 fiches de lentilles d'audit
├── proofs/<cas>_hyp_<id>/   workspace Foundry d'une preuve (test/Exploit.t.sol, out/, cache/)
├── runs/<id>/         sorties d'un run :
│     kickoff.json, system.json (bible), skills_findings.json, refuted_skills.json,
│     mix_review.json, mix_hunt.json, mix_hunt2.json, carryover.json,
│     prove_result_<hyp>.json, prove_test_<hyp>.sol, valid_proof_<hyp>.json,
│     judge.json (juge de détection), mix_ledger.json, mix.log, prompt_*.txt
├── runs/_baselines/   PoC de référence figés (+ sha256) — vtswaphook, dlmc, faux positifs
├── runs/_llm_calls.jsonl   log de chaque appel LLM (durée, tokens, finish_reason)
├── runs/_trace.jsonl       trace complète (content + reasoning)
├── results/recognition.jsonl
└── scripts/           ~45 scripts (voir 3.8)

~/bb-work/harness/         replay DeFiHackLabs (foundry.toml, src/, test/, lib/, results.jsonl)
~/bb-work/discovery/       STATE.md, targets/metric/{NOTE.md, context.md, leads.jsonl, repos/},
                           scripts/{lead.py, check_poc.py, recon.py}, prompts/auditor_cycle.md
~/bb-work/third_party/     skills (Pashov), ityfuzz, PoCHarness, invgen, fuzzming, PoCo-public
```

### 3.4 La pipeline FULL (`scripts/mix.py`) — les étages

```
python3 scripts/mix.py --case <id> [--force] [--prove-top 3] [--with-inv] [--with-fuzz]
```

| # | Étage | Ce qu'il fait | Sortie |
|---|---|---|---|
| 1 | **kickoff** (`kickoff.py`) | faits on-chain + signaux : grep `sync`, `getReserves`, `delegatecall`, `tx.origin`, hooks… | `kickoff.json` |
| 2 | **findex** (`findex.py`) | index fonctionnel mécanique : fonctions, visibilité, modifiers, state vars, appels, coverage, réfutations naïves | `findex` |
| 3 | **bible** (`bible.py`) | modèle d'intention : jobs, invariants, knobs, acteurs | `system.json` (réutilisé s'il existe) |
| 4 | **skills** (`skills_agents.py`) | **14 agents** (12 Pashov + `oracle-valuation-agent`) : 1 agent = 1 objectif, sortie JSON findings | `skills_findings.json` |
| 5 | **review** | un appel LLM qui sélectionne les candidats exploitables par un acteur non privilégié | `mix_hunt.json` |
| 6 | **falsify** (`refuter.py`) | avocat du diable : tue avant la preuve, en citant fichier:ligne | `refuted_skills.json` (keep / kill) |
| 7 | **precheck** (`precheck.py`) | déterministe : `eth_getCode` au bloc, symboles existants → écarte les impossibles | `precheck.json` |
| 8 | **prove** (`prove.py` × top 3, en parallèle) | écrit le test, le compile, le passe sur anvil, boucle de réparation | `prove_result_*.json`, `valid_proof_*.json` |
| 9 | **round2** | si 0 validé : 3 nouvelles hypothèses (avec `out_tail` forge, `carryover`, candidats falsify-kill écartés) | `mix_hunt2.json` |
| 10 | **ledger** | récap du run | `mix_ledger.json` |

Options et comportements utiles :

- `--force` : refait kickoff/bible/findings (sinon réutilisés : « pas de --force » = on garde).
- `--with-inv` : réactive `invengine.py --anvil` (invariant stateful généré depuis la bible) + Medusa
  (0 détection sur 60+ runs → OFF par défaut).
- `--with-fuzz` : réactive ItyFuzz (`ityrun.py`).
- **`carryover.json`** : toute hypothèse ratée pour une raison **technique** (compile KO, revert
  non NO-PROFIT) est stockée et réinjectée dans la revue des runs suivants (réf. `carryover:<id>`,
  confiance 0,99).
- **lenses** : `lens_route.py` choisit 0–2 fiches par cas → passées aux agents (`--lenses`).
- Étages indépendants lancés **en parallèle** (bible | skills+réfuteur | invariants) ; preuves
  **en parallèle** avec un workspace par hypothèse (`proofs/<cas>_hyp_<id>`).

### 3.5 La fabrication du PoC (`scripts/prove.py`)

1. Reçoit **une hypothèse** (réf. `--hyp` ou `--hunt mix_hunt.json`).
2. Construit le prompt : code du paquet + bible + hypothèse + adresses + bloc de fork + état
   on-chain utile + règles d'honnêteté (pas de vm.store, etc.).
3. Le modèle écrit un **test Foundry complet** (`test/Exploit.t.sol`) : acteurs, flash loan,
   séquence d'appels, asserts de soldes (avant/après), logs `Attacker … Before/After`.
4. Le script l'écrit dans le workspace (`proofs/<cas>_hyp_<id>/`), corrige les checksums
   d'adresses, compile (`via_ir`), lance `forge test` sur **anvil local** (fork au bloc, cache).
5. **Linter anti-triche** : retire commentaires et chaînes, cherche les cheatcodes interdits,
   vérifie que l'assertion de gain existe.
6. **Boucle de réparation : jusqu'à 5 essais**, avec consigne « change d'approche » ; indices
   automatiques selon le revert (ex. `ERC721:` → ajouter `onERC721Received`).
7. Si PASS : **maximise** (une séquence rentable qui passe, puis par paliers : boucler,
   épuiser la réserve, les deux tokens / les deux directions). Sauvegarde
   `prove_test_<hyp>_PASS.sol` + `valid_proof_<hyp>.json`.
8. Timeouts : `forge` 600 s par défaut ; les grosses boucles qui font ramer forge sont à borner.

### 3.6 Le validateur (`scripts/validate_proof.py`, `precheck.py`)

- Relit le test, applique le linter **hard / flags** (cf. 2.4).
- Exécute le test sur fork et **lit les soldes réelles** de l'attaquant (avant / après) dans les logs.
- Refuse si : gain nul, gain < 10× le gas, gain auto-financé, assert de gain absent, test
  auto-déclaré « NON CONFIRMÉ ».
- Sortie : `{valid, passed, hard: [], flags: [], attacker_before: [], attacker_after: [], ws}`.
- C'est lui qui a annulé les faux positifs de **goldpesa** (wrap de son propre ETH) et de
  **nmt** (1 wei de WETH) le 21 déc.

### 3.7 Le modèle (`scripts/llm.py`)

- **Un seul modèle** : `deepseek-v4.1-flash-1214`, provider `alibaba-token-plan`.
- Credentials : `~/.hermes/auth.json` → `credential_pool["alibaba-token-plan"][0]`
  (`base_url`, `access_token`) — **jamais en dur dans le code**.
- `temperature=0.2`, **`max_tokens=65536`**, **`timeout=1800 s`** ; 1 retry sur 429/5xx/réseau.
- Deux logs : `runs/_llm_calls.jsonl` (durée, tokens, finish_reason, erreur) et
  `runs/_trace.jsonl` (content + reasoning complets, lus par `replay.py`).
- **Quirks à connaître** :
  - avec un `max_tokens` petit (≈8k) le modèle **consomme tout en reasoning** et rend un
    `content` vide avec `finish_reason=length` → toujours 32k–65k et un timeout long
    (il peut réfléchir plusieurs minutes par appel) ;
  - le reasoning n'est **jamais** recopié dans `content` (sinon `extract_code` prend du code
    au milieu du raisonnement) ;
  - quota « token-plan 1-month » : un 429 = quota épuisé → mettre le cron en pause puis
    `hermes cron resume pipeline-mix-nuit-auto`.

### 3.8 Les scripts, rôle par rôle

| Script | Rôle |
|---|---|
| `llm.py` | client unique du modèle (auth, retries, logs) |
| `mix.py` | pipeline **FULL** (étages 3.4) |
| `prove.py` | **PROOF** seule : hypothèse → test → linter → anvil → réparation → maximisation |
| `validate_proof.py` | validateur honnête (hard/flags, soldes, gas, auto-financement) |
| `precheck.py` | pré-filtre déterministe (code au bloc, symboles) |
| `score.py` | juge de **détection** (LLM) : compare les findings à la vérité → `judge.json` |
| `exam.py` | examen blanc (pilote dev / holdout, workers) |
| `run_pilot.py` | lance un pilote et résume coût/temps |
| `build_cases.py` | construit `cases.json` depuis les 418 notes 2026 |
| `curate_bench.py` | curation : exclusions, split dev/holdout |
| `make_package.py` | construit un paquet anonymisé `packages/<id>/` |
| `resolve_impl.py` | résolution proxy → implémentation (EIP-1967, beacon, EIP-1167, EIP-897…) |
| `find_approvals.py` | approvals réelles vers la cible via logs + allowance au bloc |
| `recognize.py` | tests de reconnaissance R1/R2 (LEAK) |
| `refcheck.py` | vérifie chaque `fichier:ligne` cité (anti-hallucination) |
| `refuter.py` | avocat du diable (falsify) |
| `bible.py` | bible du système (invariants, knobs, acteurs) |
| `highpass.py`, `deep.py` | ancienne passe haute / passe profonde (cabinet) |
| `findex.py` | index fonctionnel (fonctions, appels, coverage) |
| `kickoff.py` | faits on-chain + signaux |
| `skills_agents.py` | agents Pashov + lenses + bundle de code (cap 200k) |
| `lens.py`, `lens_route.py` | lentilles d'audit (10 fiches) et routage 0–2 par cas |
| `invengine.py`, `invbreak.py` | invariant stateful généré + façons de le casser |
| `medusa_run.py`, `ityrun.py` | Medusa / ItyFuzz (branchés, OFF par défaut) |
| `anvil_fork.py` | démarre/arrête un anvil local forké |
| `audit_packages.py` | audite les paquets : ajoute des contrats réels, retire tokens/usdc/weth |
| `fetch_gaps.py`, `build_source_gaps.py`, `probe_gaps.py` | comblent les trous de source (API, Sourcify) |
| `cabinet.py` | ancien orchestrateur du cabinet — **archivé**, ne tourne plus |
| `ledger.py`, `verify.py` | ledger des leads, vérifications |
| `auto_loop.py` | boucle autonome (voir `docs/AUTO_PLAN.md`) |
| `status_all.py` | état global : banc, runs, proofs, scripts |
| `stats_replay.py` | stats du harness de replay |
| `replay.py` | viewer d'un run (rejoue les appels LLM, reasoning, etc.) |
| `chk.py`, `chk2.py`, `inspect_mismatch.py`, `test_es.py` | utilitaires de debug |
| `discovery/scripts/lead.py` | file de leads (`open → testing → dead → confirmed`) |
| `discovery/scripts/check_poc.py` | vérificateur honnête de la boucle 24/7 (cheatcodes, PASS, profit) |
| `discovery/scripts/recon.py` | contexte on-chain d'une cible (`context.md/json`) |

### 3.9 Le harness de replay (`~/bb-work/harness`)

- Rejoue les tests **DeFiHackLabs** (les PoC officiels des hacks) sur fork : 191 fichiers uniques,
  **96 pass**, 6 partial, 5 error, 84 fail.
- Son rôle : **calibrer** le harness et le vérificateur (fork, RPC, profit, anti-triche).
- Il ne compte **jamais** comme une détection (c'est l'oracle de la phase « PROUVÉ »).
- Dans le banc : 15 cas ont un replay pass.

### 3.10 La boucle 24/7 de découverte (`~/bb-work/discovery`)

- `STATE.md` = l'état courant. `targets/metric/NOTE.md` = scope, architecture, invariants,
  plan de chasse. `leads.jsonl` = file de leads. `prompts/auditor_cycle.md` = prompt d'un cycle.
- **Cible active : Metric** (Immunefi, max 500 k $, TVL ~34,6 M $, live 10 nov 2026),
  repo de travail `targets/metric/repos/pool-contracts` (forge build OK).
- **Un cycle (30 min max)** : lire l'état → prendre **un** lead (`lead.py next`) → écrire un test
  fork minimal (≤ 120 lignes) → `check_poc.py` (PASS + profit + pas de triche → `confirmed`,
  sinon `dead` + raison) → mettre à jour `STATE.md` et `leads.jsonl` → rapporter 3–6 lignes.
- **Cron Hermes** « auditor-loop-metric » toutes les 30 min, `continuity=true`,
  workdir `/home/f/bb-work/discovery`.
- Règle : 2 essais max par lead et par cycle ; **rien n'est publié** ; la décision de
  divulgation appartient à l'humain.

---

## 4. Les résultats au 21 décembre 2026 (23 h 19)

### 4.1 Tableau de bord

| Cas (dev, avec source) | Verdict | Ce que le PoC fait | Preuve |
|---|---|---|---|
| **2026-03-28-vtswaphook** (arbitrum, bloc 446 382 719) | **VALIDÉ, au max** | 0 → **4 874 766 vATH** (≈ 99 % de la réserve VT) ; 108 % de la jambe vATH du hack (4,5 M vATH + 2,0 M ATH) ; la jambe ATH (T = 0) manque | `hard=[]`, `flags=[]` ; baseline `runs/_baselines/proof_BASELINE_2847531vATH.sol` ; max `valid_proof_max_4874766.json` ; sha256 `af2b6df3…` |
| **2026-06-24-dlmc** (bsc) | **VALIDÉ, mais pas le bug historique** | BOUND-A1 : flash loan Aave V3 USDT 50 k → achat LPT → inscription affiliée via un **vrai membre DAO trouvé par getter public (aucun prank)** → `warp` 251 j → claim dividendes ×2 → vente → remboursement : 26,54 → **55 864 DLMC** (~23 k $, ~10 % du hack 222 600 $) | flag unique `vm.warp` ; baseline `…BOUND-A1_exploit.sol` sha256 `63d7f6b1…` |
| **dlmc — BEST (23 h 19)** | **amélioré** | 26,54 → **223 542 DLMC** (223 542 018 936 329 868 440 044 wei) ≈ **92 k $** au prix 0,4126 (≈ 41 % du hack) | `runs/_baselines/2026-06-24-dlmc_BEST_exploit.sol` sha256 `d91c4aae…` |
| 2026-05-01-sharwa-finance | 0 valid | round2 du 21 déc 23:17 : ACCES-A1, FLOW-A1, INVAR-A2 → 3 preuves, `valid_count=0`. Le run 6 avait **détecté la bonne classe** (spot Quoter + flash loan → emprunt) ; la preuve a échoué sur `ERC721: transfer to non ERC721Receiver implementer` → fix prompt + `carryover:ECONO-A1` | `runs/2026-05-01-sharwa-finance/mix_ledger.json` |
| 2026-05-25-new-market-trading | 0 valid | 2 faux positifs « dust » (1 wei de WETH, soldes identiques) → annulés par le validateur durci | — |
| 2026-06-23-royal-io | 0 valid | « no tier discovered on fork », NO PROFIT, test écrit sur la mauvaise chaîne | — |
| 2026-06-14-aztec-connect | 0 valid | sources partielles (1 cible), 4 adresses DHL non vérifiées | — |
| 2026-07-22-verus-ethereum-bridge | 0 valid | 1 rejet hard (mint() fabriqué) + 1 gain 0 ; round2 : 3 échecs | — |
| 2026-10-02-goldpesa | 0 valid | 2 faux positifs **auto-financés** (wrap de l'ETH du `vm.deal`) → annulés | `…_FAUXPOSITIF_selfwrap.*` |

### 4.2 Ce que ces chiffres disent honnêtement

- **PROUVÉ = 2 cas dev / 8 avec source** (vtswaphook, dlmc). Le holdout (9 cas avec source)
  est **fermé** (règle : ≥ 5 cas dev validés d'abord).
- **DÉTECTÉ** : sur le pilote v0 (5 cas), **1 seul** (`squidmulticall`) ; le juge de détection
  n'a **pas** été relancé sur les runs MIX → le taux de détection MIX n'est pas encore mesuré.
- **dlmc** : c'est un **PROUVÉ** (le test passe, gain réel) mais **pas le bug historique**
  (le bug prouvé = `sellTokenDaoMember` ne met pas à jour `lastSellTimestamp` ; le hack réel
  était une manipulation d'oracle). Donc DÉTECTÉ = non.
- Le **goulot** n'est plus la preuve : c'est la **détection** (hypothèses économiques
  cross-contrats) et le **cadrage** du bon chemin (cf. sharwa).
- Le gate de Phase 2 (5 cas dev : ≥ 40 % détecté, ≥ 20 % prouvé) **n'est pas encore passé
  formellement** : la mesure manque.

---

## 5. Les leçons et pièges (ce qui a cassé, et le correctif)

| Piège | Ce qui s'est passé | Correctif générique |
|---|---|---|
| **Bundle tronqué** | le prompt des 14 agents était plafonné à 140k chars **triés par taille croissante** → 53 fichiers OpenZeppelin + `hardhat_console.sol` (69k) remplissaient le cap, `MarginAccount.sol` (18,8k) était coupé | console exclu, **protocole avant libs**, cap **200k** |
| **Accolades dans un template** | le snippet `onERC721Received` injecté dans le prompt contenait `{ }` non échappés → `PROMPT.format()` levait `KeyError` à chaque prove (py_compile ne le voit pas) | doubler les accolades `{{ }}` ; vérifier par un vrai `.format()` |
| **Gain auto-financé** | goldpesa « gagnait » 0,001 WETH en wrappant l'ETH du `vm.deal` (fonds de l'attaquant) | hard : un wrap/dépôt de l'attaquant ne compte pas ; logs `Attacker Native Before/After` obligatoires ; « NON CONFIRMÉE » = pas une preuve |
| **Gain dust** | nmt « gagnait » **1 wei** de WETH | hard : gain > **10× gas** (gasUsed × baseFee du bloc, via RPC avec User-Agent) — aussi dans precheck |
| **Prank d'un tiers** | dlmc utilisait `vm.prank` d'un vrai membre DAO pour s'inscrire | hard depuis le 21 : `vm.prank` interdit sauf `address(this)` ; il faut un chemin **public** (getter public, flash loan, dépôt) |
| **ERC-721 non reçu** | revert `ERC721: transfer to non ERC721Receiver implementer` (le contrat attaquant dépose un NFT en collatéral) | règle `onERC721Received` dans le prompt + indice de réparation sur `ERC721:` |
| **Boucles énormes** | le modèle écrit des boucles qui font ramer/timer out forge (600 s) | borner ; timeouts ; « d'abord une séquence qui PASSE, puis maximise par paliers » |
| **Détection perdue d'un run à l'autre** | la détection est régénérée à chaque run ; la bonne hypothèse (sharwa ECONO-A1) n'a pas été re-sélectionnée | **carryover.json** : réinjecter les hypothèses ratées pour raison technique |
| **Modèle qui « pense » tout** | `max_tokens` ≈ 8k → tout en `reasoning`, `content` vide, `finish_reason=length` | `max_tokens` 32k–65k, timeout 1800 s, retry |
| **RPC public** | rate-limit, 403 sans User-Agent → anvil « fail to get block timestamp » | **anvil local** obligatoire pour les tests ; UA sur les RPC ; `drpc` en tête pour polygon |
| **Anvil orphelins / batch qui meurt** | processus anvil laissés ; les batches s'arrêtaient à la fin d'un cycle cron | tuer les anvils orphelins ; relancer en `persist_on_release` |
| **Quota 429** | quota « token-plan 1-month » épuisé → 22 appels en erreur, cron en échec | pause du cron, `hermes cron resume pipeline-mix-nuit-auto` |
| **Paquets incomplets** | tokens (USDC, WETH, Universal Router) comptés comme « vulnérables » | `audit_packages.py` : ajouter les contrats réels, retirer les tokens/infra |

---

## 6. Commandes utiles

```bash
cd ~/bb-work/pipeline

# 1) état global (banc, runs, proofs)
python3 scripts/status_all.py

# 2) pipeline FULL sur un cas (réutilise bible/findings s'ils existent)
python3 scripts/mix.py --case 2026-05-01-sharwa-finance --prove-top 3

# 3) tout refaire sur ce cas
python3 scripts/mix.py --case <id> --force

# 4) réactiver invariants+medusa (--with-inv) ou l'ityfuzz (--with-fuzz)
python3 scripts/mix.py --case <id> --with-inv --with-fuzz

# 5) preuve seule sur une hypothèse
python3 scripts/prove.py --case <id> --hunt runs/<id>/mix_hunt.json --hyp ECONO-A1

# 6) valider un test (linter + soldes + gas)
python3 scripts/validate_proof.py --case <id> --ws <suffixe>

# 7) juge de détection
python3 scripts/score.py --case <id> --hunt runs/<id>/mix_hunt.json

# 8) examen blanc (pilote dev / holdout)
python3 scripts/exam.py --dev --workers 6
python3 scripts/exam.py --holdout --workers 6

# 9) rejouer un run (viewer)
python3 scripts/replay.py --case <id>

# 10) boucle autonome (voir docs/AUTO_PLAN.md)
python3 scripts/auto_loop.py

# 11) boucle découverte 24/7 (cible Metric)
cd ~/bb-work/discovery && cat STATE.md
python3 scripts/lead.py next            # prendre un lead
python3 scripts/check_poc.py --case <id>  # vérifier le test
hermes cron resume pipeline-mix-nuit-auto   # reprendre un cron en pause
```

---

## 7. Ce qui reste à faire (par ordre)

1. **Faire passer sharwa** : détection correcte connue (ECONO-A1) + fix ERC-721 + carryover →
   le cas dev le plus proche du but.
2. **Les 5 autres cas dev** (nmt, royal-io, verus, goldpesa, aztec) : goulot = **détection**
   (hypothèses économiques cross-contrats), pas la preuve.
3. **dlmc** : continuer la maximisation vers ≥ 50 % du hack réel (déjà 223 542 DLMC ≈ 41 % au 23 h 19).
4. **Holdout** : 9 cas avec source, à ouvrir seulement après ≥ 5 cas dev validés.
5. **Sources manquantes** : 20 cas dev sans source → clés API basescan / bscscan / snowtrace.
6. **Outils** : brancher Slither/Aderyn, Echidna, le Handler de Medusa ; x-ray.
7. **Mesurer** : relancer le juge de détection (et non seulement `valid`) sur les runs MIX.
8. **Puis** : la chasse live continue sur Metric (boucle 30 min, `check_poc.py`), et les
   grosses sessions (10 → 100 protocoles/jour) quand le coût unitaire est maîtrisé.
9. **Interdits** : jamais de transaction réelle, jamais de publication sans accord de l'humain.

---

## 8. Glossaire

| Terme | Définition |
|---|---|
| **audit contest** | concours où plusieurs auditeurs cherchent les failles du même code (Sherlock, Cantina, Code4rena, HackenProof) |
| **anvil** | nœud de test local de Foundry ; `--fork-url` copie la chaîne |
| **bench / banc GYM** | les 56 hacks 2026 anonymisés qui servent à mesurer la pipeline |
| **bible (`system.json`)** | modèle d'intention du protocole : jobs, acteurs, flux, invariants, knobs |
| **carryover** | file des hypothèses ratées pour raison technique, réinjectée dans les runs suivants |
| **cast / chisel / forge** | outils Foundry : appels RPC-CLI / REPL Solidity / build-test |
| **détecté** | le finding identifie la vraie cause racine (vérifié contre la vérité) |
| **facteur limitant** | le goulot : ici la détection, pas la preuve |
| **flag vs hard** | flag = autorisé mais signalé (`vm.warp`) ; hard = refusé (triche) |
| **fork (RPC)** | copie locale de la chaîne à un bloc donné |
| **lenses** | 10 fiches de lentilles d'audit (oracle-spot, share-accounting, callback-reentrancy…) |
| **LEAK** | le modèle nomme l'incident → hors score de détection |
| **linter anti-triche** | scan des cheatcodes + règles d'honnêteté avant/après exécution |
| **mix.py / prove.py** | orchestrateur FULL / fabrique du PoC |
| **NO PROFIT** | le test passe mais le solde de l'attaquant ne monte pas |
| **PoC** | le test Foundry qui prouve le gain |
| **PROUVÉ** | test Foundry PASS, fork au bloc, sans triche, gain net > 0 |
| **round2** | seconde vague de 3 hypothèses après un round1 sans preuve |
| **skill (agent)** | un rôle LLM spécialisé (Pashov hacking-agents) |
| **TVL** | total des fonds bloqués dans un protocole |
| **valid / valid_count** | verdict du validateur / nombre de preuves valides dans un run |

---

## 9. Voir aussi

- `carte-metier-cyber.html` — la carte des métiers et de toutes les techniques
- `carte-hackers-2026.html` — qui sont les hackers, ce que ça rapporte
- `TV-hacker-a-regarder.html` — les VODs à regarder (IppSec, NahamSec, Cyfrin…)
- `Pipeline MIX — banc, résultats et état (déc 2026).md` — le point court
- `Journal/2026-12-21 Bilan nuit — pipeline MIX.md`, `Journal/2026-12-21 nuit auto — pipeline MIX.md`
- `~/bb-work/pipeline/PLAN.md`, `ARCHITECTURE.md`, `SCORING.md`
- `~/bb-work/pipeline/docs/MIX_PIPELINE.md`, `docs/AMELIORATIONS.md`
