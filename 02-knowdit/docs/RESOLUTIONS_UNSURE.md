# Résolutions manuelles des UNSURE (nuit 28/12/2026)

Les verdicts ci-dessous complètent `triage/*.json` (le triage automatique avait laissé ces findings en UNSURE par manque de données RPC ou d'analyse du contrôleur).

## Vague 3 (7 UNSURE → 7 KILL)

| Cible | ID | Sév. | Verdict manuel | Preuve |
|---|---|---|---|---|
| moneyfi-v1 | T2 | High | **KILL** | `MoneyFiRouter.depositFundToStrategySameChainFromOperator` est `onlyAtLeastOperator` ; aucun chemin public vers `strategy.deposit`/`mint` ; `emergencyWithdrawFund`/`setEmergencyStop` sont `onlyDelegateAdmin` ; `emergencyStop=true` sur le live. Le scénario d'inflation de shares exige une entrée dans le vault (router) ou un `emergencyWithdraw` (admin) → impossible pour un non-privilégié. |
| moneyfi-v1 | T4 | High | **KILL** | Même chemin (variante `afterDeposit`/`allBridgePool`), mêmes gates `onlyAtLeastOperator`/`onlyDelegateAdmin`. |
| bitty-vaults | T1 | High | **KILL** | LEND mainnet `0x80fb784b7ed66730e8b1dbd9820afd29931aab03` : `transferFrom` sans solde **revert** (eth_call au bloc 26724882) — le token « retourne false » n'existe que dans le harness. L'adresse du migrator dans le panel était malformée (39 chiffres hex). |
| rollx | T3 | Medium | **KILL** | `grantRole`/`revokeRole` sur les 2 diamonds (Base) revert `AccessControl: account ... missing role` pour un appelant sans rôle (eth_call au bloc 76114117) ; facet `AccessControlEnumerableFacet`. |
| vaultedge | T1 | Medium | **KILL** | `PegStabilityModuleWithStrategy.setStrategy` est `onlyTimelock` ; le flag `_strategyLossDetected` ne peut être effacé que par le timelock. |
| frgmnt | T1 | Medium | **KILL** | `requestCashWithdraw` revert `QueuedWithdrawalDisabled` tant que `isImmediateWithdrawEnabled=true` (live : true) ; `lastRequestId()=0` : aucun retrait queued n'existe. |
| frgmnt | T4 | Medium | **KILL (griefing sans gain)** | `collectFees`/`_accrueYield` : la perte de management fee est subie par le manager/feeCollector, aucun gain pour l'attaquant (au mieux ~quelques $ de fee sur la fenêtre). |

## Vagues 1–2 (UNSURE résolus)

| Cible | ID | Sév. | Verdict manuel | Preuve |
|---|---|---|---|---|
| lido-lend | T1 | Medium | **KILL** | Marché settlement-enabled `0xe4af89…de29` (controller `0xcf1b…0e88`) : 9 borrowers, **tous healthy** (LTV max 0,9677 < LLTV 0,98), `hasBadDebt()=false`, `isFrozen=false`, `isPaused=false`. Le scénario exige un borrower avec dette irrécouvrable ; le controller revert `SettlementBadDebt` si le root est bad debt. Aucune victime aujourd'hui. |
| lido-lend | T2 | Medium | **KILL** | Idem T1 : aucun bad debt live ; `hasBadDebt()` gate bloque le settle d'un root en bad debt ; les borrowers sains ne ont pas de shortfall. |
| alphagrowth | T1 | Medium | **KILL** | Assets live = reUSDe / USDC / USDT : aucun fee-on-transfer (reUSDe = ShareToken OZ standard, 133 octets proxy). |
| alphagrowth | T3 | Medium | **KILL** | Idem : pas d'asset fee-on-transfer sur les 3 vaults. |
| alphagrowth | T4 | Medium | **KILL** | `permit2Address()` = `0x000000000022D473030F116dDEE9F6B43aC78BA3` (Permit2 canonique) avec 9 152 octets de code sur les 3 vaults. Le « permit2 sans code » n'existe pas. |
| alphagrowth | T5 | Medium | **KILL** | Idem : Permit2 a du code, le low-level call n'est pas un no-op. |
| origin-arm | T1 | Medium | **KILL (non actif)** | `paused()=false` sur les 2 ARM au bloc 26710799 ; un attaquant ne peut pas déclencher `pause()` (onlyOperatorOrOwner). Le bypass de pause n'est pas exploitable dans l'état live. |
| origin-arm | T2 | Medium | **KILL (pas de gain attaquant)** | `collectFees()` envoie les fees à `feeCollector`, pas au caller ; le re-basing du checkpoint cause une sur-facturation aux utilisateurs, pas un profit pour l'attaquant. |
| origin-arm | T5 | Medium | **KILL** | Proxies déjà initialisés (slot Initializable 2 et 1 ; owner/operator/fees en place) ; `Proxy.initialize` est `onlyOwner` ; `registerLidoWithdrawalRequests` (reinitializer 2) `onlyOwner`. |
| superreturn | T3 | Medium | **KILL** | `initialize(...)` simulé depuis un attaquant revert `0xf92ee8a9` = `InvalidInitialization()` (bloc 536954811) ; initializer consommé. |
| superreturn | T5 | Medium | **KILL (pas un profit non-privilégié)** | Le contournement du share-locker passe par `enter`/`exit` (`requiresAuth`, rôles minter/burner) ou par un `hook` configuré ; aucun chemin public ne donne un gain. |
| superreturn | T6 | High | **KILL** | Même preuve que T3 : `initialize` revert `InvalidInitialization()`. |
| onrail | T2 | High | **KILL** | Slot `IMPLEMENTATION_SLOT` de `0x0111…29c2` = `…0197201ca430f1876468a617d6a2e4b99d032d02bc` → impl `0x9720…d02bc` + bool `initialized=true` (octet 0x01). `checkedUpgrade` simulé depuis un attaquant revert. |
| the-interfold | T1 | Medium | **KILL (rôle)** | `linkClaim` est un chemin `LOCK_MANAGER` (rôle privilégié). |
| the-interfold | T3 | Medium | **KILL (TGE déjà passé)** | `tgeTimestamp()=1787148023` (19/08/2026) < timestamp courant (28/12/2026) ; la précondition « tge() n'a jamais fired / tgeTimestamp==0 » est fausse ; `NO_MORE_LOCKS=1915884000` (2030). |
| the-interfold | T5 | Medium | **KILL (rôle)** | `tge()`/lock policies : accessible au rôle/admin ; pas de gain non-privilégié immédiat. |
| soulbound-finance | T1 | Medium | **KILL (privilégié)** | `changeOperator`/`setGasManager` sont `onlyOperator` ; seul l'ancien `gasManager` (adresse de confiance connue, pas l'attaquant) garde le pouvoir. |
| saabfi | T1 | Medium | **KILL (précondition opérateur)** | Le double-comptage exige un pré-transfert USDC fait par l'opérateur/protocole avant `repayPrincipal` ; pas déclenchable par un attaquant non privilégié. |
| skycore | T3 | Medium | **KILL (précondition non contrôlable)** | Il faut qu'un exit claim échoue (token de reward défaillant). Le reward token live est standard ; un attaquant ne peut pas forcer l'échec. |
| norekt | T2 | Medium | **KILL** | `poolToken()` = USDC (Arbitrum) qui retourne `true` sur `transferFrom` ; le « bool false » n'existe pas ; de plus l'appelant doit détenir `PROTOCOL_ROUTER_ROLE`. |
| lucid-labs | T4 | Medium | **KILL (rôle, DoS)** | `burnLockedUSDC` est role-gated (`BURN_LOCKED_TOKENS_ROLE`) ; l'effet décrit est un revert/DoS, pas un profit attaquant. |
| narausd | T1 | Low | **ouvert (Low)** | SafeProxy + singleton `0x41675c…` ; pas de gain attaquant établi. Faible priorité. |
| forest-road-vault | T3 | Low | **ouvert (Low)** | Reentrancy `materialize` via `prepareReliefPricing` (default manager) ; returns tronqués, à creuser si le temps ; faible priorité. |

## Notes
- Tous les UNSURE restants sont soit de faible priorité (Low), soit non exploitables par un acteur non privilégié.
- Aucun verdict LIVE n'a été trouvé sur l'ensemble des vagues 1–4 (~130 findings triés).

## Vague 4+ (nouvelles cibles scannées, 28/12 05:36–07:32)

| Cible | ID | Sév. | Verdict | Preuve |
|---|---|---|---|---|
| derive-v3-options | T1 | Medium | **KILL** | `SpotVault.initialize` front-run : le proxy `0x2e7df4…ec42` a déjà `owner()=0x62c004a8…90f7` (eth_call bloc 26711031) → initializer consommé. |
| nonce-capital | — | — | **0 finding** | 2 cycles, violations classées `expected_violation` (0 valid_finding). |
| usd-ai | — | — | **0 finding** | 2 cycles, 0 valid_finding (1 incomplete step). |
| origin-ether | T1 | Medium | **KILL** | Saturation uint128 de `withdrawalQueueMetadata.queued` : chaque `requestWithdrawal` brûle des OETH (`oToken.burn`) et ajoute `_amount` (18 dec). Max uint128 = 3,4e20 OETH ; `OETH.totalSupply()` = 27 835 OETH (2,78e22 wei) → il faudrait ~12 000 000× la supply totale. Inatteignable. |
| origin-ether | T2 | Medium | **KILL** | `RemoteWOTokenStrategy` vaultAddress=0 → seuls les rôles privilégiés (operator/governor/strategist) sont affectés (revert) ; aucun gain pour un non-privilégié ; fonds récupérables par operator/governor. |

## Vague 7 (uncx-network-v3)
| Cible | ID | Sév. | Verdict | Preuve |
|---|---|---|---|---|
| uncx-network-v3 | T1 | Medium | **KILL** | Allowance résiduelle → DoS d'approbation (tokens stricts type USDT), aucun transfert vers l'attaquant. |
| uncx-network-v3 | T2 | **UNSURE → pas de victime actuelle** | Le bug est réel : `increaseLiquidity` ne rembourse pas l'excédent (tokens laissés dans le locker V2 `0x7f5c…8234`) et `lock()` → `_convertPositionToFullRange` minte avec `balanceOf(locker)` entier et envoie le reste au `dustRecipient` du nouveau lock. MAIS énumération des 257 locks (`LOCKS(i)`), 85 actifs, 87 tokens des NFT + 13 tokens majeurs : **balanceOf(V2) = 0 partout** au bloc 26727498 → aucun token égaré à voler aujourd'hui. Exploit possible seulement si un utilisateur laisse un excédent (précondition non contrôlable par l'attaquant, et le voler serait alors un vol de fonds d'autrui). |

## mstable-v2 T1 (Medium, UNSURE) → **KILL**
- Preuve : le proxy Aave V3 Pool `0x87870bca…4fa4e2` a déjà son slot EIP-1967 rempli (`impl=0x4295fe69…12fcb`) ; `initialize(address)` simulé depuis un attaquant **revert** (garde `require(_implementation() == address(0))`). La cible Safe `0x3dd46846…8e1b41` est un Gnosis Safe initialisé (singleton `0xd9db270c…`, owners/threshold en place). Aucun proxy « fraîchement déployé » accessible.
