# JACKPOT CANDIDATE — wildcat-protocol (2026-12-29)

- [Medium] Withdrawal batch pays every participant at one blended rate, letting an early queuer take assets reserved for later participants
  In scope under the engagement standard's in-scope rule: the path ends in a net transfer of value (not dust) to an unprivileged caller, and the mechanism lives entirely in project code. The blended conversion is implemented in `WildcatMarketWithdrawals._executeWithdrawal` (src/market/WildcatMarketWithdrawals.sol:244) together with the per-batch reservation accumulator in `WildcatMarketBase._applyWithdrawalBatchPayment` (src/market/WildcatMarketBase.sol:665-672), and both are reached through ordinary external entry points (`queueWithdrawal`, `queueFullWithdrawal`, `executeWithdrawal`, `nukeFromO
- valid_finding [Medium]
- valid_finding [Medium]

---

## Suivi 2026-12-30 — vérifié on-chain : LATENT (pas live-takeable)
- 91 marchés enregistrés (ArchController `0xfeb516d9…`), 49 ouverts, ~6 M$ TVL (5,82 M USDC + 140 k USDT + …).
- Dépôts **ouverts** (pull provider `OpenAccessRoleProvider 0x5620…`), contrairement à ce qu'on croyait — mais l'exploit exige un **2ᵉ burn plus tard dans le même batch**, et il n'y en a pas au bloc :
  - 4 batches pending : SLNUSDC (full-burned, taux 1,224427 < sf 1,22470 → rejoindre perd), wmtUSDT / wmtcbBTC expirés uniformes, kPhoenixUSDC burn=0 TA 0,5 $.
  - Aucun holder sanctionné (top-100 de 14 marchés, oracle Chainalysis actif, sentinel unique `0x437e…`) → `nukeFromOrbit` impossible (`BadLaunchCode`).
  - Seuls kPhoenix/HALAL ont des batches mélangés mais TA≈0.
- Détail complet : [[2026-12-30 — Post-nuit : findings perdus, vérifs, fixes pipeline]]
