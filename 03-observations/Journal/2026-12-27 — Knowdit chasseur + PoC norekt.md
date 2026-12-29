---
tags: [journal, knowdit, 2026, poc, fork, bilan]
created: 2026-12-27
---

# 2026-12-27 — Knowdit chasseur + PoC norekt (nuit du 26 au 27)

## En une phrase
Nuit de 10 h : Knowdit appris sur 27 contests Code4rena, 16 cibles live passées en autoloop, et un **PoC fork rentable** signé norekt / SharwaFinance : `provide(0)` → shares gratuites quand le pool WETH est vide → **18,5 WETH** (1 appel) / **36,26 WETH** (49 appels) — mais le gain dépend d'un **déposant ultérieur** (probabilité quasi nulle en l'état : pool WETH jamais utilisé en 172 jours, TVL 452 USDC).

## Chiffres clés
- **KG** : 27 contests Code4rena (2024-2026) → 341 sémantiques, 502 findings, 1 404 liens.
- **18 runs autoloop** sur 16 cibles ; **1 seul finding exploitable** (norekt provide(0)).
- **4 « High » = faux positifs** : tous des « initialiseur public sur proxy » → vérifiés on-chain, proxies déjà initialisés.
- **PoC** : fork Arbitrum bloc 536954561 ; +18,5 WETH / +36,26 WETH ; ≈ 27 500 € / 53 900 € (ETH 1 590 $ le 27/12).
- **Coût** : ~311 M tokens in (80-98 % cache) + 13 M out sur le plan Alibaba token-plan.

## Le PoC — norekt / SharwaFinance (Arbitrum)
Fichier : `~/bb-work/knowdit/poc-norekt/test/ProvideZero.t.sol` (+ `README.md`), `forge test -vv` → **2 passed** (`test_provideZeroInflation`, `test_manyProvideZeroNearlyDrainsDeposit`).

Adresses (Arbitrum, bloc 536954561) :
- Router `0x0F190621972CeCCAdD6ae41B93CABF567C8D5AdD` (OneClickLiquidityPoolRouter, public)
- OneClickLiquidityPool `0x401C02A877256de1968524A4BafEC71b915De6Ac` (détient PROTOCOL_ROUTER_ROLE)
- Pool WETH `0xE79826F7e7813c306e11095929e023F8FdbBFec3` (vide au bloc du fork)
- WETH `0x82aF49447D8a07e3bd95BD0d56f35241523fBab1` ; pool USDC `0xFCCC86b1759CF6bD37F420C225F5e74EB6F664CE`

### Bug
`LiquidityPool.provide(uint amount)` :
```solidity
uint shareChange = totalLiquidity > 0 ? (depositShare * amount) / totalLiquidity : 1e18;
```
Quand `getTotalLiquidity() == 0`, il minta **1e18 shares forfaitaires sans `require(amount > 0)`**.
`provide` est `onlyRole(PROTOCOL_ROUTER_ROLE)`, mais le router public expose
`provide(token, amount)` / `withdraw(token, shares)` **sans plancher sur amount** et passe `msg.sender`.

### Séquence (test 1)
1. Attaquant (0 capital) : `Router.provide(WETH, 0)` → 1e18 shares.
2. Victime : `approve(OneClick, 37 ether)` + `Router.provide(WETH, 37 ether)` (capacité max) → elle ne reçoit que 1e18 shares (branche forfaitaire).
3. Attaquant : `approve(OneClick, shares)` + `Router.withdraw(WETH, 1e18)` → **18,5 WETH**.

### Variante amplifiée (test 2)
`provide(0)` est réitérable (coût = gas) : 49 appels → 49e18 shares. La victime reçoit toujours 1e18 shares → l'attaquant retire 49/50 du dépôt = **36,26 WETH** sur 37 WETH.

### Limites honnêtes
- Le gain vient d'un **déposant ultérieur** : la pool WETH est vide au bloc du fork → aucun fonds présent à voler.
- L'attaquant peut **pré-positionner** ses shares (gas seulement) et attendre : n'importe quel premier dépôt est siphonné à N/(N+1). Ticket gratuit, pas profit immédiat.
- `provide(0)` fait `approve(pool, 0)` → casse le chemin `provideETH()` (la victime doit passer par `provide(token, amount)` qui ré-approuve).
- Aucun `vm.store` / `vm.etch` / `vm.mockCall` ; la victime est simulée (EOA + `vm.deal`).

### Probabilité qu'un dépôt arrive (état on-chain, 27/12)
- Pool WETH déployé le **8 juil. 2026** (bloc 481658434) → **172 jours, 0 événement Provide** (seulement des grants de rôles).
- Pool USDC : 3 dépôts seulement, 13-28 juil. 2026 (50, 402, 10 000 USDC), puis plus rien ; 2 retraits le 9 déc. 2026 (~8 000 USDC sortis) ; TVL restante **452 USDC** ; aucun événement depuis 18 jours.
- Bloc du fork = 26 déc. 2026 19:35 UTC : toujours vide, zéro dépôt.
- Verdict : protocole en sommeil (TVL 450 $), exploit **latent** ; espérance de gain ≈ 0 tant qu'il ne reprend pas d'activité. Ce n'est pas le « PoC fork rentable sur fonds présents » visé — c'est un bug valide (share inflation au premier déposant).

## Ce qui a été réglé (le moteur Knowdit)
- **Proxy fenêtre flash** : llmy ne connaît pas `deepseek-v4.1-flash-1214` → fenêtre 0 → chunks de 2 000 tokens → ~40 min/contest. `flash_proxy.py` (127.0.0.1:8799) présente `deepseek-v4-flash` (registre, 655k) et réécrit `model` → `deepseek-v4.1-flash-1214` → 1 chunk par contest, 2-10 min/contest. Flash only (clé Alibaba token-plan).
- **Goulot merge** : 78 min/contest par défaut → `--merge-concurrency 4` (avec `--concurrency 4`).
- **`learn link`** : impossible en flash → fait une fois en `deepseek-v4-pro` (0,14 $).
- **Restauration cibles** : `restore_target.py` (paquets Sourcify aplatis → arborescence + remappings) ; `via_ir = true` pour stack too deep ; evm_version osaka pour `clz`.
- **KG** complété à 27 contests ; `learn link --until-all-linked`.

## Les cibles (autoloop)

| cible | specs | valid | nature |
|---|---|---|---|
| alcor (KG=6) | 15 | 4 Medium | feeTo=0 brûle les frais (doublon ×4) |
| alcor2 (KG=27, re-run) | 4 | 4 Medium | MÊME feeTo=0 → le KG plus gros n'apporte rien ici |
| votre | 12 | 1 Low 1 Med | bande LTV 0-0 ; configHub taker/provider |
| gloam | 13 | 1 Low | front-run dépôt shield (griefing) |
| **norekt** | 17 | 5 Medium | **provide(0) inflation → PoC** ; maxBorrowMultiplier ; bool transferFrom ; réentrance borrow |
| common | 12 | 1 High 4 Med | init front-run (déjà initialisé), DoS cap balance, réentrance |
| skycore | 10 | 2 Med 1 Low | évasion de frais, treasury=self |
| onrail | 12 | 1 High 2 Med | init front-run (déjà initialisé), overflow uint48 |
| vara-bridge | 10 | 1 Low | isChallengingRoot au timestamp 0 |
| fynd-amm | 8 | 5 Med 1 Low | fees perdues au full-withdraw (×5 doublons) |
| zk.money | 15 | 2 Med 1 Low | firstProver coincé, constructeur zéro-adresse |
| milk-finance | 4 | 1 Medium | buy/sell sans slippage/deadline |
| soulbound-finance | 20 | 2 Med 4 Low | changeOperator ne révoque pas gasManager, tokenList |
| superreturn | 12 | 2 High 4 Med | BoringVault.initialize public (déjà initialisé) |
| the-interfold | 13 | 6 Medium | lock manager (rôles), gate post-sunset |
| lucid-labs | 14 | 5 Medium | bridge : overrides sans pause/whitelist, threshold |
| saabfi | 12 | 3 Medium | repayPrincipal sans pull, initialAuthority=0 |
| big32 | 17 | 0 | tous ExpectedViolation |
| silent-protocol | 0 | — | paquet Sourcify sans code du protocole |
| eulerdebt | — | — | source = BeaconProxy seulement |

Non faits : regents-autolaunch (sources Sourcify avec chemins absolus `/Users/...` → restore impossible), big20 / big05 (fichiers manquants, structure `@aave` cassée), cork-v1 (import `IPermit2.sol` manquant), vara-bridge (build OK après via_ir).

## Leçons
- Les 4 « High » sont la même classe : **initialiseur public sur proxy** → vérifier on-chain que le proxy est déjà initialisé avant de crier High.
- Le grader de reflect **ne déduplique pas** (plusieurs specs → même bug : fynd 5×, alcor 4×) → prévoir un étage de tri « exploitable » / fork.
- Beaucoup de Medium = grief/DoS ou rôles privilégiés, pas du profit.
- Le KG plus gros (27 vs 6) n'a rien changé sur alcor (même finding).
- Leçon PoC : un bug de share inflation a besoin d'un **déposant** — vérifier l'historique on-chain (events Provide) avant de promettre un profit.

## Suite
- Ajouter les 22 contests « medium » restants au KG avec le proxy (rapide).
- Chercher un finding dont le profit sort **des fonds déjà présents** (autres Medium de norekt, lucid, interfold…).
- Étage de tri « exploitable » après Knowdit (le fork tranche).

## Fichiers
- `~/bb-work/knowdit/RESULTAT_NUIT.md` — bilan complet + tableau
- `~/bb-work/knowdit/poc-norekt/{test/ProvideZero.t.sol,README.md}`
- `~/bb-work/knowdit/flash_proxy.py`, `restore_target.py`, `autoloop_*.log`
- Outil : [[Knowdit — KG d'audit Code4rena et autoloop]]
