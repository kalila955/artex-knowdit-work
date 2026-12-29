# Nuit 26→27 décembre 2026 — Knowdit transformer en chasseur

## 1. Ce qui a été construit / réparé

- **KG Knowdit final** : `~/bb-work/knowdit/knowdit.db` → **27 contests Code4rena 2024–2026**
  (341 sémantiques, 502 findings, 1 404 liens).
  Contests appris : 4 de la veille + 2 (next-generation, iq-ai) + 19 (batch7) + garden/canto.
- **Proxy flash** (`flash_proxy.py`, 127.0.0.1:8799) : contourne le fait que llmy ne connaît pas
  la fenêtre de contexte de `deepseek-v4.1-flash-1214` (max_input=0 → chunks de 2 000 tokens,
  ~40 min/contest). Le proxy fait croire à llmy qu'il parle à `deepseek-v4-flash` (registre,
  fenêtre 655k) et réécrit `model` → `deepseek-v4.1-flash-1214` (+ clamp max_tokens 32768).
  Résultat : 1 chunk par contest, ~2–10 min/contest, 77–98 % de cache. Flash only, clé Alibaba.
- **Restauration de cibles** (`restore_target.py`) : reconstruit l'arbre Sourcify (fichiers +
  remappings) depuis les paquets aplatis ; 16 cibles compilent (via_ir/osaka au besoin).

## 2. Cibles auditées par Knowdit (autoloop)

| cible | specs | valid (sev) | nature |
|---|---|---|---|
| alcor (KG=6, 1re passe) | 15 | 4 Medium | feeTo=0 brûle les frais (doublon) |
| votre | 12 | 1 Low 1 Med | bande LTV 0-0 ; configHub taker/provider |
| gloam | 13 | 1 Low | front-run dépôt shield (griefing) |
| norekt | 17 | 5 Medium | setMaxBorrowMultiplier, **provide(0) inflation**, bool transferFrom, réentrance borrow |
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
| alcor2 (KG=27) | 4 | 4 Medium | re-run : MÊME feeTo=0 → KG plus gros n'apporte rien ici |
| saabfi | 12 | 3 Medium | repayPrincipal sans pull, initialAuthority=0 |
| big32 | 17 | 0 | tous ExpectedViolation |
| silent-protocol | 0 | — | paquet Sourcify sans code du protocole |
| eulerdebt | — | — | source = BeaconProxy seulement |

Les 4 « High » (common, onrail, superreturn ×2) sont tous de la même classe : **initialiseur public
sur proxy** → vérifiés on-chain : proxy déjà initialisé (owner/init true) → non exploitables.
Beaucoup de Medium sont des grief/DoS ou des doublons (le grader ne déduplique pas entre specs).

## 3. LE POC : norekt / SharwaFinance — share inflation via provide(0)

Fichier : `~/bb-work/knowdit/poc-norekt/test/ProvideZero.t.sol` (vue dans poc-norekt/README.md).
Fork Arbitrum bloc 536954561. `forge test -vv` → PASS.

- `LiquidityPool.provide(amount)` : si `getTotalLiquidity() == 0` → `shareChange = 1e18` sans
  `require(amount > 0)`. Pool WETH `0xE79826F7e7813c306e11095929e023F8FdbBFec3` = vide au bloc.
- `provide` est `PROTOCOL_ROUTER_ROLE`, mais `OneClickLiquidityPoolRouter` (0x0F19…5AdD) expose
  `provide(token, amount)` / `withdraw(token, shares)` sans plancher.
- Séquence : attacker `Router.provide(WETH, 0)` → 1e18 shares gratuites ;
  victime `Router.provide(WETH, 37 ether)` → 1e18 shares (capacité max) ;
  attacker `approve` + `Router.withdraw(WETH, 1e18)` → **18.5 WETH**.
- Limites : le gain vient d'un déposant **ultérieur** (pool vide au fork) ; victime simulée
  (EOA + vm.deal) ; le `provide(0)` fait `approve(pool,0)` et casse le chemin `provideETH()`
  (la victime passe par `provide(token, amount)` qui ré-approuve). Aucun vm.store/etch/mockCall.

## 4. Ce qui reste à faire / constats

- Knowdit produit beaucoup de doublons (même finding via plusieurs specs) et des « valid » non
  filtrés par exploitable → il faut un étage de tri (fork PoC) derrière.
- Les 3 High « init front-run » sont non applicables sur les déploiements déjà initialisés ;
  penser à vérifier systématiquement l'état on-chain avant de crier High.
- Le KG (27 contests) reste petit vs 331 du papier ; possible d'ajouter les 22 « medium »
  contests restants avec le proxy (rapide maintenant).
