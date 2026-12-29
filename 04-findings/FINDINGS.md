# 04 — Findings (synthèse)

> Date de référence : **30/12/2026**. Règle : un finding n'existe que s'il est **prenable par un acteur non privilégié sur l'état live au bloc** (voir [`../02-knowdit/docs/STANDARD_MONEY_LIVE.md`](../02-knowdit/docs/STANDARD_MONEY_LIVE.md)). Tout le reste est classé : latent, non déployé, sans victime, mitigé, ou réfuté.

## Tableau de synthèse

| # | Cible | Sévérité | Statut 30/12 | Pourquoi (preuve) | Réf |
|---|---|---|---|---|---|
| 1 | **ether.fi AtomicQueue** (mainnet `0xD45884B592E316eB816199615A95C182F75dea07`) | High si exploitable | **Live, mitigé — non prenable** | `solve()` sans auth sur `solver` ; hooks `operatorDenyList` bloquent les vaults ; **liquidUSD** non bloqué : 132 holders / 84 266,86 liquidUSD ≈ 100 650 $ → mais `finishSolve` obligatoire, 109 EOA + 23 comptes 7702 revert → 0 holder avec code acceptant. À signaler à ether.fi. | [`ATOMICQUEUE_FINDING.md`](ATOMICQUEUE_FINDING.md) |
| 2 | **norekt / SharwaFinance** (Arbitrum) | Medium | **Latent** (PoC fork PASS) | `LiquidityPool.provide(0)` minta 1e18 shares si `getTotalLiquidity()==0` ; routeur public ne met pas de plancher. Pool WETH `0xE798…BFec3` vide au bloc 536954561 (0 Provide en 172 j ; TVL 452 USDC) → 18,5 WETH (1 appel) / 36,26 WETH (49 appels) sur un dépôt victime de 37 WETH, mais il faut un déposant ultérieur. | [`../02-knowdit/poc/norekt/README.md`](../02-knowdit/poc/norekt/README.md) |
| 3 | **wildcat-protocol** (mainnet, ~6-7 M$ TVL) | Medium **in-scope** | **Latent** | `_executeWithdrawal` convertit tout le batch à un ratio unique ; `_applyWithdrawalBatchPayment` réserve au scale factor courant ; un 2ᵉ burn dans le même batch à un autre SF surpaie l'early queuer. Vérifié 30/12 : 91 marchés, 49 ouverts ; batches pending uniformes/expirés/burn=0 ; aucun holder sanctionné (top-100 de 14 marchés), oracle Chainalysis actif, `nukeFromOrbit` revert `BadLaunchCode`. | [`../03-observations/Journal/2026-12-29 — JACKPOT wildcat-protocol.md`](../03-observations/Journal/2026-12-29%20—%20JACKPOT%20wildcat-protocol.md) |
| 4 | **monolith-market** (mainnet, 8,7 M$) | Medium **in-scope** | **Latent** | « Stale-oracle unwind » : liquidation d'emprunteurs sains à un prix décroissant fabriqué. Au 30/12 : feeds frais vs `stalenessThreshold` (âges 1,2k–25k s / seuils 86k–108k s) ; 2 Lenders à seuil 1 an (~50 j) → stale dans ~10,5 mois sans update. | [`../03-observations/Journal/2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline.md`](../03-observations/Journal/2026-12-30%20—%20Post-nuit%20:%20findings%20perdus,%20vérifs,%20fixes%20pipeline.md) |
| 5 | **cork-v1** | High (logique) | **Non déployé** | `ProtectedUnit` : mint ne paie pas RA, burn rend une part pro-rata de `raReserve` ; `raDustThreshold=1e17` comparé à des décimales natives → un marché RA 6 décimales permettrait mint+burn pour vider la réserve. Live : `CorkConfig.protectedUnitFactory()=0x0`, `paused()=true` → aucun contrat. | [`../02-knowdit/docs/BILAN_NUIT_28.md`](../02-knowdit/docs/BILAN_NUIT_28.md) |
| 6 | **uncx-network-v3** | Medium | **Pas de victime** | `increaseLiquidity` laisse l'excédent dans le locker V2 `0x7f5c…8234` ; `lock()` → `_convertPositionToFullRange` minte avec `balanceOf(locker)` + envoie le reste à `dustRecipient`. Live : 85 locks actifs, 87 tokens vérifiés + 13 majeurs → `balanceOf(V2)=0` partout. | [`../02-knowdit/docs/BILAN_NUIT_28.md`](../02-knowdit/docs/BILAN_NUIT_28.md) |
| 7 | **steer-protocol** (9,5 M$) | High / Medium | **Pas de vault concerné** | Implémentations bare vault déployées sur Arbitrum, mais les 716 `VaultCreated` du `BareVaultRegistry` sont **tous MultiPosition** (395 Uni, 152 Sushi, 101 Camelot, 26 Horiza, 19 Pancake…) → 0 vault bare. | [`../03-observations/Journal/2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline.md`](../03-observations/Journal/2026-12-30%20—%20Post-nuit%20:%20findings%20perdus,%20vérifs,%20fixes%20pipeline.md) |
| 8 | **harmonix-finance** | High | **Jamais déployé** | Replay signature `ERC721V1.mint`→`ERC721V2.burn`→`BurnRegistryV1.burn` qui paierait `recoverETH()` en boucle : aucune création ERC721/BurnRegistry (58 Arbitrum + 18 mainnet du deployer `0x8737…` passées au crible ; impls des proxies vérifiés ; emitters `Burned`/`Minted` scannés). | idem |
| 9 | **lido-lend** | Medium | **Précondition absente** | Settle sans write-off : exige un borrower en bad debt. Live : marché settlement-enabled (`0xe4af…de29`, controller `0xcf1b…0e88`), 9 borrowers **tous sains** (LTV max 0,9677 < LLTV 0,98), `hasBadDebt()=false`, `hasBadDebt()` gate revert `SettlementBadDebt`. | [`../02-knowdit/docs/RESOLUTIONS_UNSURE.md`](../02-knowdit/docs/RESOLUTIONS_UNSURE.md) |
| 10 | **bifi** | High (réfuté) | **Faux positif** | `handlerViewProxy` delegatecall sans garde : pas de `setAmount` dans le TokenHandler réel `0x47be…`, pas de collision, `eth_call` revert ; BFCModel live `0x488933…` a `rewardPerBlock=0` (émission finie). | [`../03-observations/Journal/2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline.md`](../03-observations/Journal/2026-12-30%20—%20Post-nuit%20:%20findings%20perdus,%20vérifs,%20fixes%20pipeline.md) |

Autres cas tranchés (UNSURE → KILL) : voir [`../02-knowdit/docs/RESOLUTIONS_UNSURE.md`](../02-knowdit/docs/RESOLUTIONS_UNSURE.md) — moneyfi, bitty-vaults (LEND revert), rollx, vaultedge, frgmnt, alphagrowth (Permit2 canonique + pas de FoT), origin-arm (proxies initialisés), superreturn, onrail, the-interfold, soulbound, saabfi, skycore, norekt T2, lucid-labs, narausd (Low), forest-road-vault T3 (Low), derive-v3-options (proxy initialisé), origin-ether (saturation uint128 inatteignable), etc.

## Ce qui a été vérifié sans succès (pistes live)

- **SquidMulticall** (`run()` permissionless) : scan exhaustif des `Approval` spenders (mainnet 5 paires toutes SquidRouter solde 0 ; OP 30 ; Base 62 ; Polygon 32 ; Avalanche 22 ; Arbitrum 2) → **0 pullable** ; BSC non scanné (RPC publics bloqués).
- **SquidRouterModule** (`0x1f1d…23ca`, exploit mai 2026 ~3,2 M$ / 86 Safe) : `expressExecuteWithToken` public ; grants `PermissionGranted` mainnet 322 → 66 Safe module activé → 33 Safe avec permission SWAP → **tous vides** (max 0,13 $) ; Base 335 grants → 31 Safe → **0 fonds**.
- **Argent** : replay signatures 2020 → wallets déjà drainés.

## Bilan chiffré

- Vague 1 : **30 distincts → 19 KILL, 11 UNSURE, 0 LIVE**.
- Nuit 28 : **146 findings → 111 KILL, 35 UNSURE** → tous les UNSURE tranchés manuellement → **0 LIVE**.
- Nuit 29 + re-vérif 30 : **~300 findings cumulés** → **0 live-takeable**, **2 latents in-scope** (wildcat, monolith), 1 live mitigé (AtomicQueue), quelques bugs non déployés/sans victime.
- Cause : l'autoloop produit des contre-exemples d'invariants dans un **harness à mocks**, sans raisonner l'état live, les rôles, ni la profitabilité. Le triage + review est l'étage indispensable.

## Leçon pour un ami

1. **Vérifier l'état live avant tout** : proxy déjà initialisé ? owner ? paused ? solde réel du contrat ? holders ?
2. **Rôles** : un `valid_finding` qui exige `onlyOwner`/`onlyRole` sans privesc = KILL.
3. **Mocks** : si le token qui « retourne false » ou « fee-on-transfer » n'existe pas live, c'est un faux positif.
4. **Latent ≠ finding** : un oracle qui *pourrait* devenir stale ou un pool vide qui *pourrait* recevoir un dépôt = à surveiller, pas à soumettre.
5. **PoC fork obligatoire** pour High/Critical : sans `forge test` qui passe avec des assertions de gain, pas de High.
