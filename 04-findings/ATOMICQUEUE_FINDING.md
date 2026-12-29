# Découverte — ether.fi AtomicQueue : `solve()` sans authentification de `solver` (vulnérabilité LIVE non patchée)

## Résumé
`AtomicQueue` (mainnet `0xD45884B592E316eB816199615A95C182F75dea07`, vérifié Sourcify `exact_match`, jamais upgradé)
expose `solve(offer, want, users, runData, solver)` **sans aucun contrôle d'accès sur `solver`**.
Toute adresse ayant (1) un solde du token `want` et (2) une allowance active vers l'AtomicQueue peut être
désignée comme `solver` : la boucle fait `offer.safeTransferFrom(user, solver, ...)` (offrande sans valeur),
appelle `IAtomicSolver(solver).finishSolve(...)`, puis `want.safeTransferFrom(solver, users[i], assetsToUser)`
où `assetsToUser = atomicPrice * offerAmount / 10**offerDecimals` est entièrement fixé par l'attaquant.
L'attaquant « user » a mis une requête avec `offerAmount = 1e18` de son propre token sans valeur et
`atomicPrice = min(balance(victime), allowance(victime, queue))` -> il tire tout le `want` de la victime.

C'est le même bug que l'exploit **ether.fi AtomicQueue du 25/09/2026** (DeFiHackLabs
`src/test/2026-09/EtherFiAtomicQueue_exp.sol`, tx `0x7cbe0b43…`, 14.4455 liquidETH drainés sur 9 victimes).

## État actuel (28/12/2026, bloc ~26 730 000) — toujours vivant, partiellement mitigé
Le code de la queue n'a pas changé. ether.fi a mitigé côté **tokens** via le `beforeTransfer` hook des vaults
(`TellerWithMultiAssetSupport`, champ `operatorDenyList`) : l'opérateur `AtomicQueue` y est refusé
(`TellerWithMultiAssetSupport__TransferDenied(from, to, AQ)`).

| Token | Hook bloque `operator=AQ` ? | Holders avec solde+allowance | Total tirable | Valeur | Victime avec `finishSolve` OK ? |
|---|---|---|---|---|---|
| **liquidUSD** `0x08c6…364C` | **NON** (hook 0xdfa4… allow) | **132** | **84 266,86 liquidUSD** | **≈ 100 650 $** (1,194 $) | **NON** : 109 EOA (`call to non-contract`), 23 comptes 7702 revert |
| liquidETH `0xf0bb…416C` | OUI | — | — | — | — |
| liquidBTC `0x5f46…0726` | OUI | — | — | — | — |
| sETHFI `0x86b5…0161` | OUI (hook 0x35dD…179b) | 173 | 764 181 sETHFI | ≈ 302 000 $ | 1 seul (Argent `0xbb1a131e…a565`, 61,28 sETHFI ≈ 24 $) mais bloqué par le hook sETHFI |
| eBTC `0x657e…8642` | non testé (token standard) | 49 | 0,1900 eBTC | ≈ 9 250 $ | NON : 40 EOA, 8 7702, 1 contrat revert |
| eEIGEN `0xe770…eee9` | non bloquant (?) | 36 | 31 472,65 eEIGEN | (prix EIGEN à vérifier) | NON : 35 EOA, 1 7702 |
| weETHs `0x917c…9d88` | ? | 154 | 443,86 weETHs | (prix weETHs à vérifier) | NON : 127 EOA, 27 7702 |
| eETH `0x35fa…8ac2` | — | 0 | 0 | — | — |
| ETHFI / LBTC | — | 1 / 1 (0 solde/allow) | 0 | — | — |

## Pourquoi ce n'est pas monétisable aujourd'hui (blocage exact)
`solve()` appelle obligatoirement `IAtomicSolver(solver).finishSolve(...)` sur `solver` (= la victime) :
- **EOA sans code** : Solidity insère un check `extcodesize` → revert `call to non-contract address`.
- **comptes EIP-7702** (23 octets, délégation) : le delegate appelé sur le sélecteur `finishSolve` revert
  (`FnSelectorNotRecognized()` / revert vide) pour les 107 comptes 7702 testés.
- **contrats** : 1 seul accepte le callback (wallet Argent `0xbb1a…a565`) mais son token (sETHFI) est hook-bloqué.
- `liquidUSD` (le seul token non hook-bloqué avec un gros montant) n'a **aucune** adresse avec code acceptant `finishSolve`
  parmi ses 132 holders (scan exhaustif de déploiement 19 672 707 -> 26 729 943, toutes fenêtres).

=> Exploit conditionné à : un holder de liquidUSD (ou autre token non hook-bloqué) avec allowance + solde + code
acceptant `finishSolve`. Aucun aujourd'hui. Le jour où un tel holder apparaît (wallet contrat/7702 permissif),
le drain est immédiat et sans permission.

## PoCs produits (fork, non broadcastés) — `poc/atomicqueue/`
- `test/AtomicQueueLive.t.sol` : drain liquidETH via 9 victimes historiques (revert car hook bloque operator=AQ).
- `test/LiquidUSDPoC.t.sol` : 132 victimes liquidUSD (revert `call to non-contract` / `finishSolve`).
- `test/SETHFIPoC.t.sol` : wallet Argent sETHFI 61,28 (revert hook sETHFI `TransferDenied`).
- Scripts d'analyse : `/tmp/aq/` (scan Approval via mevblocker 10k fenêtres + Multicall3 + tests finishSolve via anvil).

## Recommandation
- Signaler à ether.fi (responsible disclosure) : liquidUSD n'a pas la protection `operatorDenyList` de l'AtomicQueue
  (contrairement à liquidETH/liquidBTC/sETHFI) ; 132 holders / 84 266 liquidUSD (~100 k$) restent à risque.
- Patch : ajouter `AtomicQueue` à l'`operatorDenyList` du hook liquidUSD (comme les autres), ou patch `AtomicQueue.solve`
  pour exiger `msg.sender == solver` / signature.
