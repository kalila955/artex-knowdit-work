# Résultats — Vague 3 (nuit 27–28/12/2026)

Généré le 2026-12-28 02:42:30 depuis `~/bb-work/knowdit/triage/*.json` et `scan-*/cycle_*/`.

Cibles de la vague 3 : almanak, sera, rollx, vaultedge, moneyfi-v1, frgmnt, clovis, forest-road-vault, bitty-vaults, detrade


## 1. Vue d'ensemble

| Cible | Chaîne | Bloc | TVL ($) | Holdings ($) | Cycles | Fichiers bruts* | Findings triés | UNSURE | KILL |
|---|---|---:|---:|---:|---|---:|---:|---:|---:|
| almanak | — | — | — | — | cycle_001(0), cycle_002(0) | 0 | 0 | 0 | 0 |
| sera | mainnet | 26724872 | 76081 | 74945.55 | cycle_001(4), cycle_002(4) | 8 | 4 | 0 | 4 |
| rollx | base | 76114117 | 94755 | 55230.049999999996 | cycle_001(3) | 3 | 3 | 1 | 2 |
| vaultedge | base | 76114274 | 16286 | 9249.22 | cycle_001(3), cycle_002(5) | 8 | 5 | 1 | 4 |
| moneyfi-v1 | base | 76114311 | 21855 | 11208.38 | cycle_001(4), cycle_002(8) | 12 | 8 | 2 | 6 |
| frgmnt | base | 76114331 | 120187 | 6980.13 | cycle_001(4), cycle_002(7) | 11 | 7 | 2 | 5 |
| clovis | arbitrum | 537274498 | 91772 | 20633.5 | cycle_001(1), cycle_002(5) | 6 | 5 | 0 | 5 |
| forest-road-vault | — | — | — | — | — | 0 | 0 | 0 | 0 |
| bitty-vaults | mainnet | 26724882 | 491666 | 510586.5 | cycle_001(4), cycle_002(6) | 10 | 6 | 1 | 5 |
| detrade | base | 76115304 | 747485 | 2595.2 | cycle_001(4), cycle_002(8) | 12 | 8 | 0 | 8 |

**Total vague 3 : 46 findings triés — 7 UNSURE, 39 KILL.**

\* Fichiers `valid_findings/*.json` générés par les cycles autoloop (doublons entre cycles/copies inclus) ; le triage déduplique (champ `copies`).


## 2. Candidats restant à vérifier (UNSURE)

| Cible | ID | Sévérité | Gain estimé | Résumé |
|---|---|---|---|---|
| bitty-vaults | T1 | High | — | LendToAaveMigrator.migrateFromLEND discards the boolean returned by LEND.transferFrom and pays out AAVE based on the caller-supplied amount, so a legacy LEND token that signals failure by returning false lets any address |
| moneyfi-v1 | T2 | High | inconnu | Because totalAssets() ignores the AllBridge LP position, after the first deposit is deployed totalSupply > 0 while totalAssets() == 0, so a 1e6 second deposit mints ~1e9x too many shares; once emergencyWithdraw returns t |
| moneyfi-v1 | T4 | High | indéterminé | MoneyFiStrategyUpgradeableAllBridge.totalAssets() reports only the vault's idle ASSET balance while afterDeposit sweeps every deposit into allBridgePool, so the ERC4626 conversion denominator collapses to (totalSupply+1) |
| frgmnt | T1 | Medium | — | A queued withdrawal is quoted into asset units at finalize-time price but paid out and debited from accountedAssets at claim-time value, so a price change between finalize and claim leaves accountedAssets (the high-water |
| frgmnt | T4 | Medium | — | _accrueYield always overwrites lastFeeMintTime with block.timestamp even when the computed linear time-based management fee is clamped to _netYield == 0, so the elapsed window's management-fee entitlement is permanently  |
| rollx | T3 | Medium | — | LibAccessControlEnumerable records a per-role administrator (roles[role].adminRole, written by setRoleAdmin with a RoleAdminChanged event) and shares one ledger across all diamond facets, but grantRole/revokeRole perform |
| vaultedge | T1 | Medium | — | Clearing the active strategy via setStrategy(address(0)) sets and then unconditionally clears _strategyLossDetected inside the same transaction, and because _strategyLossAmount() short-circuits to 0 when strategy == addr |

### [bitty-vaults] T1 — High — UNSURE
- **Gain estimé** : non renseigné
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : LendToAaveMigrator.migrateFromLEND discards the boolean returned by LEND.transferFrom and pays out AAVE based on the caller-supplied amount, so a legacy LEND token that signals failure by returning false lets any address with no LEND balance and no allowance pull the entire 13,000,000 AAVE migration allocation out of the migrator while _totalLendMigrated records LEND that never arrived.
- **Fait vérifié** : Aucun fait exact vérifiable ne contredit une précondition nécessaire.
- **Pourquoi UNSURE** : Les réponses aux appels ciblant 0x317625234562B1526Ea2FaC4030Ea499C4B8f1E sont inconnues (erreur RPC) car cette adresse contient 39 chiffres hexadécimaux, nombre impair, donc elle est invalide comme paramètre eth_call ; les autres requêtes sont impossibles. Ces erreurs ne prouvent ni l'absence de fonction, ni un storage vide, ni une liquidité absente. Doute -> UNSURE ; il faut corriger l'adresse cible et relancer les lectures.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_001/valid_findings/finding_1.json`

### [moneyfi-v1] T2 — High — UNSURE
- **Gain estimé** : inconnu
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : Because totalAssets() ignores the AllBridge LP position, after the first deposit is deployed totalSupply > 0 while totalAssets() == 0, so a 1e6 second deposit mints ~1e9x too many shares; once emergencyWithdraw returns the 1001e6 liquidity to the vault, the second depositor redeems ~1001e6 ASSET and captures the first depositor's 1000e6 principal.
- **Fait vérifié** : totalAssets()=11211464408, totalSupply()=10960931651, decimals()=6, allBridgePool()=0xda6bb1ec3baba68b26bea0508d6f81c9ec5e96d5 et emergencyStop()=true. ASSET(), router() et crossChainRouter() ont revert: valeurs inconnues (RPC), non nulles et non absentes.
- **Pourquoi UNSURE** : emergencyStop=true indique un arrêt d'urgence, mais ne prouve pas à lui seul une contradiction nécessaire du déploiement réel ni qu'il n'existe plus de chemin opérationnel ou de retrait; son impact exact et sa permanence ne sont pas établis. Les reverts RPC sur ASSET/router/crossChainRouter ne sont pas des faits d'absence. Doute -> UNSURE; vérifier l'actif sous-jacent, le propriétaire, l'état paused et l'état du pool AllBridge.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_2.json`

### [moneyfi-v1] T4 — High — UNSURE
- **Gain estimé** : indéterminé
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : MoneyFiStrategyUpgradeableAllBridge.totalAssets() reports only the vault's idle ASSET balance while afterDeposit sweeps every deposit into allBridgePool, so the ERC4626 conversion denominator collapses to (totalSupply+1)/1 after the first deposit and a second, identically sized deposit is minted ~1e9 times as many shares, writing the first depositor's share value to zero.
- **Fait vérifié** : asset()=USDC Base (0x833589...02913), allBridgePool()=0xda6bb1...e96d5, totalSupply=10960931651 (10 960,931651 parts), totalAssets=11211464408 (11 211,464408 USDC), decimals=6, emergencyStop()=true et maxDeposit(0x1)=2^256-1 ; router() revert sur les deux RPC.
- **Pourquoi UNSURE** : L'arrêt d'urgence actif est suspect mais maxDeposit renvoie le maximum, donc son périmètre exact (dépôts, retraits, bridge) n'est pas démontré ; router() qui revert peut relever d'une interface incomplète et ne suffit pas à tuer ; les liquidités et l'état de pause du pool n'ont pas encore été vérifiés. Aucun fait exact ne contredit encore une précondition nécessaire de façon décisive.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_4.json`

### [frgmnt] T1 — Medium — UNSURE
- **Gain estimé** : non renseigné
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : A queued withdrawal is quoted into asset units at finalize-time price but paid out and debited from accountedAssets at claim-time value, so a price change between finalize and claim leaves accountedAssets (the high-water mark feeding the reward accumulator) exceeding realised fund value by m units: the claimer receives more value than the FUSD debit, and the inflated baseline silently suppresses the next m of genuine yield from rewardPerShare.
- **Fait vérifié** : poolManagerLogic() renvoie 0x9530e699e519d7bcf621ba7ca17e119b6865b5c7; isImmediateWithdrawEnabled() renvoie true; lastRequestId() renvoie 0; fusd() renvoie 0xeb82611a2b2dc9fbeaf5903d5decdf801765b759; accountedAssets() renvoie 120831154262453166760000 unités on-chain; reservedAssetBalance(USDC) renvoie 0. manager() et getSupportedAssets() appelés sur 0x704c... sont inconnus (RPC), la requête ayant été rejetée, et non nuls ou absents.
- **Pourquoi UNSURE** : Les appels manager() et getSupportedAssets() doivent être retestés sur PoolManagerLogic car ils ont échoué sur le PoolLogic; le gestionnaire, les actifs supportés, la liaison logique et la liquidité réelle en fUSD restent non confirmés. Aucun fait exact ne contredit encore une précondition nécessaire; un storage à zéro ou une liquidité non démontrée ne justifie pas KILL.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_1.json`

### [frgmnt] T4 — Medium — UNSURE
- **Gain estimé** : non renseigné
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : _accrueYield always overwrites lastFeeMintTime with block.timestamp even when the computed linear time-based management fee is clamped to _netYield == 0, so the elapsed window's management-fee entitlement is permanently erased and any staker can trigger the forfeiture at zero cost.
- **Fait vérifié** : Le contrat cible est initialisé : poolManagerLogic=0x9530e699e519d7bcf621ba7ca17e119b6865b5c7, fusd=0xeb82611a2b2dc9fbeaf5903d5decdf801765b759, totalSupply=116264513262261375606326, accountedAssets=120831154262453166760000, lastFeeMintTime=1798392481, frais manager disponibles=728648337534568, rewardPerShare=36775797664735870.
- **Pourquoi UNSURE** : Aucun fait exact vérifié ne contredit une précondition nécessaire et l'état montre un pool actif et non vide. En revanche, les vues obtenues ne démontrent ni la couverture réelle en FUSD, ni le contrôle des fonctions de retrait/réclamation, ni un chemin exploitable permettant un gain réalisable. Doute -> UNSURE.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_4.json`

### [rollx] T3 — Medium — UNSURE
- **Gain estimé** : non renseigné
- **Copies/dédup** : 1 — cycle : cycle_001
- **Résumé** : LibAccessControlEnumerable records a per-role administrator (roles[role].adminRole, written by setRoleAdmin with a RoleAdminChanged event) and shares one ledger across all diamond facets, but grantRole/revokeRole perform only a membership test and never consult that administrator, and the library exposes no getRoleAdmin accessor — so a role-less caller reaching the role-management facet writes roles[DEFAULT_ADMIN_ROLE].members[caller] = true and rewrites any role's admin, voiding the constructor-established role hierarchy and unlocking every admin-gated entry point including the cut path.
- **Fait vérifié** : Les deux adresses répondent aux fonctions de loupe EIP-2535 : 0xa679… déclare 20 facets et 0x823e… en déclare 12 ; les premières adresses de facets retournées sont respectivement 0x58c6d9a2a9d46139520b5772d538cfb41e9db0b6 et 0x47ea06e0a70bd1a454bc876ebdedffea82395560.
- **Pourquoi UNSURE** : Les réponses fournies sont tronquées et ne donnent ni le mapping complet des sélecteurs ni les contrôles d’accès ou le chemin visé. Aucun fait exact vérifiable ne contredit une précondition nécessaire ; l’absence d’information sur les facets/contrôles ne suffit pas pour KILL, donc UNSURE.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-rollx/cycle_001/valid_findings/finding_4.json`

### [vaultedge] T1 — Medium — UNSURE
- **Gain estimé** : non renseigné
- **Copies/dédup** : 2 — cycle : cycle_001
- **Résumé** : Clearing the active strategy via setStrategy(address(0)) sets and then unconditionally clears _strategyLossDetected inside the same transaction, and because _strategyLossAmount() short-circuits to 0 when strategy == address(0), the lost backing stops being observable: strategyLossDetected() returns false and par redemptions proceed with _lossRedemptionsAllowed still false, letting the first redeemer exit at par against impaired backing and socialising the shortfall onto remaining debt holders.
- **Fait vérifié** : À ce bloc: pegToken=USDC, strategy=0xb16c..., strategyLossDetected=false, lossRedemptionsAllowed=false, outstandingDebt=79638074588000000000000 en unités internes, lossDetectionThreshold=1000000, timelock=0x3ef4....
- **Pourquoi UNSURE** : Les deux drapeaux de perte/redemption sont désactivés, mais cela ne contredit pas encore une précondition nécessaire vérifiée d'exploit: la valeur réelle de la stratégie, la liquidité du coffre, l'offre de parts et l'état de pause/administration ne sont pas connus. Une perte latente, une valorisation manipulable ou une extraction via les parts reste possible ou non selon ces données; KILL interdit sans fait contradictoire exact, donc UNSURE.
- **Détail complet** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_001/valid_findings/finding_2.json`


## 3. Détail par cible (tous les findings triés)


### almanak — ? — bloc ? — TVL $None — holdings $None
- Cycles : cycle_001: 0 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 0, 'expected_violation': 2, 'out_of_scope': 2, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 0, 'severity_low': 0}; cycle_002: 0 valid_findings, reflect={'examined': 0, 'graded': 0, 'valid_finding': 0, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 0, 'severity_low': 0}
- **Aucun finding trié** (voir section 4).


### sera — mainnet — bloc 26724872 — TVL $76081 — holdings $74945.55
- Cycles : cycle_001: 4 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 4, 'severity_low': 0}; cycle_002: 4 valid_findings, reflect={'examined': 0, 'graded': 0, 'valid_finding': 0, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 0, 'severity_low': 0}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **KILL** | 2 | 0 (aucun gain non privilégié réalisable ; le scénario cause une perte ou une créance bloquée) |
| T2 | Medium | **KILL** | 2 | 0 (chemin non accessible a un non-privilegie) / inconnu si operateur compromis |
| T3 | Medium | **KILL** | 2 | 0 USD (chemin inaccessible sans TRADER_ROLE) |
| T4 | Medium | **KILL** | 2 | 0 (aucun gain non privilégié; transfert conservatif d'une position ledger) |

#### T1 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain non privilégié réalisable ; le scénario cause une perte ou une créance bloquée)
- **Résumé** : Vault.deposit credits the requested `amount` instead of the amount actually received, so for a fee-on-transfer token trackedBalance[token] exceeds the vault's real token balance; the residual ledger liability becomes permanently unwithdrawable and rescueToken reverts with an arithmetic underflow, leaving the accounting divergence with no repair path.
- **Fait** : src/Vault.sol:33 deposit(...) est onlyRole(TRADER_ROLE), src/Vault.sol:61 withdraw(...) est onlyRole(TRADER_ROLE), et src/Vault.sol:111 rescueToken(...) est onlyRole(DEFAULT_ADMIN_ROLE) ; aucun chemin non privilégié ne déclenche le crédit surévalué, et le surplus de ledger est précisément la partie non couverte par les tokens donc non retirable.
- **Raison du verdict** : Le mécanisme exige que TRADER_ROLE appelle deposit puis withdraw ; un acteur non privilégié ne peut pas provoquer la divergence ni retirer le montant sur-crédité. De plus, même côté opérateur, le finding décrit une perte/immobilisation de 10 unités (le vault ne détient que 99/990), pas une extraction de valeur par l'utilisateur : l'excédent comptable reste sans backing et fait revert withdraw/rescue.
- **Fichier** : `/home/f/bb-work/knowdit/scan-sera/cycle_001/valid_findings/finding_1.json`

#### T2 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (chemin non accessible a un non-privilegie) / inconnu si operateur compromis
- **Résumé** : Vault.transferLedger (and Vault.withdraw) never consult the blacklist that Vault.deposit and Vault.creditLedger enforce, so an admin-flagged account's ledger balance can still be increased through the internal transfer path and released to any recipient, defeating the admin's block on vault interactions.
- **Fait** : src/Vault.sol: `withdraw` (l.63) et `transferLedger` (l.75) sont tous deux gardes par `onlyRole(TRADER_ROLE)`; le finding lui-meme dit que le harness 'pranks the TRADER_ROLE operator' pour executer ces appels.
- **Raison du verdict** : Le contournement de la blacklist decrit n'est realisable que par un appelant detenteur du TRADER_ROLE (operateur), qui doit fournir fromUser/toUser et declencher withdraw. Un acteur non privilegie ne detient pas TRADER_ROLE (role garde par AccessControl/timelock) et ne peut appeler ni transferLedger ni withdraw; aucune fonction publique ne delegue a ces chemins. Le gain suppose depend donc entierement d'un acteur privilegie, ce qui sort du perimetre 'non privilegie'.
- **Fichier** : `/home/f/bb-work/knowdit/scan-sera/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 USD (chemin inaccessible sans TRADER_ROLE)
- **Résumé** : Vault.deposit credits the caller-supplied `amount` instead of the "actual amount received" its own comment promises, so with any fee-on-transfer (or otherwise short-delivering) token trackedBalance and per-user balances outrun the vault's real token balance; the excess liability is unredeemable and Vault.rescueToken's `vaultBalance - trackedBalance[token]` subtraction underflows and reverts permanently for that token.
- **Fait** : Le chemin exige un appelant TRADER_ROLE : Vault.deposit est protégé par onlyRole(TRADER_ROLE) (src/Vault.sol:33), tout comme withdraw (src/Vault.sol:61) et creditLedger (src/Vault.sol:49) ; rescueToken exige DEFAULT_ADMIN_ROLE (src/Vault.sol:111). Le finding repose explicitement sur un dépôt opéré par un trader privilégié d'un token fee-on-transfer.
- **Raison du verdict** : Un acteur non privilégié ne peut ni appeler deposit pour créer le drift comptable, ni appeler withdraw pour extraire les fonds, ni rescueToken. Aucun contournement non privilégié du contrôle AccessControl n'est démontré ; le scénario est entièrement déclenché par un rôle privilégié.
- **Fichier** : `/home/f/bb-work/knowdit/scan-sera/cycle_001/valid_findings/finding_3.json`

#### T4 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain non privilégié; transfert conservatif d'une position ledger)
- **Résumé** : The blacklist the source describes as a "flag to block vault interactions" is only consulted by Vault.deposit and Vault.creditLedger, so Vault.transferLedger can credit a blacklisted address and Vault.withdraw can then release its ledger balance to any recipient; the admin's freeze is ineffective on the alternate balance-mutating paths.
- **Fait** : src/Vault.sol : Vault.transferLedger et Vault.withdraw sont toutes deux soumises à `onlyRole(TRADER_ROLE)`, tandis que Vault.setBlacklisted exige `onlyRole(DEFAULT_ADMIN_ROLE)`; de plus withdraw décrémente `balances[token][user]` et `trackedBalance[token]` du même montant avant transfert.
- **Raison du verdict** : Le contournement décrit ne peut être déclenché que par l'admin (setBlacklisted) et un opérateur détenant TRADER_ROLE (transferLedger/withdraw), donc pas par un acteur non privilégié. En outre, le retrait libère uniquement une position ledger préexistante et diminue trackedBalance d'autant : il n'y a ni création de fonds ni insuffisance pour les autres déposants. Le mécanisme est donc un contournement de politique réservé à des rôles privilégiés, pas une extraction réalisable par un tiers non autorisé.
- **Fichier** : `/home/f/bb-work/knowdit/scan-sera/cycle_001/valid_findings/finding_4.json`


### rollx — base — bloc 76114117 — TVL $94755 — holdings $55230.049999999996
- Cycles : cycle_001: 3 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 3, 'expected_violation': 0, 'out_of_scope': 1, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 3, 'severity_low': 0}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **KILL** | 1 | 0 (aucun chemin d'extraction; defaut de disponibilite uniquement) |
| T2 | Medium | **KILL** | 1 | 0 (aucun gain; chemin non-privilégié impossible) |
| T3 | Medium | **UNSURE** | 1 | — |

#### T1 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 1 — **gain** : 0 (aucun chemin d'extraction; defaut de disponibilite uniquement)
- **Résumé** : RollDex's constructor grants DEFAULT_ADMIN_ROLE through LibAccessControlEnumerable.grantRole without validating the holder address, so a deployment with `admin = address(0)` persists the zero address as the only admin in both the members mapping and the enumerable roleMembers set; no transaction-originating caller can ever satisfy checkRole(DEFAULT_ADMIN_ROLE), permanently freezing the diamondCut entry point, the facet registry and all role administration.
- **Fait** : Le mecanisme decrit (RollDex.sol:12 -> LibAccessControlEnumerable.sol:58, grantRole(DEFAULT_ADMIN_ROLE, admin=address(0))) ne cree qu'un blocage de gouvernance: checkRole() (LibAccessControlEnumerable.sol:38) rejette tout msg.sender pour diamondCut et l'administration des roles; aucune fonction ne transfere de fonds vers un appelant non privilegie. Rien dans le chemin ne deplace ETH/tokens (fallback RollDex.sol:39-61 fait seulement delegatecall sur les selecteurs deja enregistres, diamondCut/role admin sont precisement les selecteurs figes).
- **Raison du verdict** : Le finding decrit un Denial-of-Service permanent (diamondCut et setRoleAdmin inutilisables si admin=0), pas une extraction de valeur. Aucun appelant non privilegie ne peut transformer ce gel en transfert de fonds: la bibliotheque grantRole ne fait que poser un bit de membership et EnumerableSet.add, et le fallback du diamond ne fait que deleguer les selecteurs deja installes. Que admin vaille reellement zero ou non sur le live, le mecanisme ne peut par construction produire aucun gain financier.
- **Fichier** : `/home/f/bb-work/knowdit/scan-rollx/cycle_001/valid_findings/finding_1.json`

#### T2 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 1 — **gain** : 0 (aucun gain; chemin non-privilégié impossible)
- **Résumé** : LibAccessControlEnumerable.revokeRole removes a role member without checking how many members remain, so when the sole DEFAULT_ADMIN_ROLE holder revokes itself the enumerable role set becomes empty and no account can satisfy checkRole(DEFAULT_ADMIN_ROLE); every role's adminRole is the unset zero value (DEFAULT_ADMIN_ROLE), so the diamondCut entry point, the facet registry and all role administration become permanently unreachable.
- **Fait** : LibAccessControlEnumerable.revokeRole (contracts/diamond/libraries/LibAccessControlEnumerable.sol:67) is only reachable via the role-gated access-control facet, which calls checkRole(DEFAULT_ADMIN_ROLE, msg.sender) (per the finding itself: 'the caller of the role-gated access-control entry point'); checkRole reverts for any account lacking DEFAULT_ADMIN_ROLE.
- **Raison du verdict** : Le mécanisme décrit est une auto-révocation du rôle DEFAULT_ADMIN_ROLE par le seul détenteur de ce rôle, protégée par checkRole(DEFAULT_ADMIN_ROLE, msg.sender). Un acteur non privilégié échoue ce contrôle et ne peut donc ni déclencher la révocation ni verrouiller le diamond. De plus, même réalisé par l'admin, l'effet est un déni de service (lockout), pas un transfert/extraction de fonds vers un tiers : aucun gain réel n'est possible.
- **Fichier** : `/home/f/bb-work/knowdit/scan-rollx/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — UNSURE
- **Cycle** : cycle_001 — **copies** : 1 — **gain** : —
- **Résumé** : LibAccessControlEnumerable records a per-role administrator (roles[role].adminRole, written by setRoleAdmin with a RoleAdminChanged event) and shares one ledger across all diamond facets, but grantRole/revokeRole perform only a membership test and never consult that administrator, and the library exposes no getRoleAdmin accessor — so a role-less caller reaching the role-management facet writes roles[DEFAULT_ADMIN_ROLE].members[caller] = true and rewrites any role's admin, voiding the constructor-established role hierarchy and unlocking every admin-gated entry point including the cut path.
- **Fait** : Les deux adresses répondent aux fonctions de loupe EIP-2535 : 0xa679… déclare 20 facets et 0x823e… en déclare 12 ; les premières adresses de facets retournées sont respectivement 0x58c6d9a2a9d46139520b5772d538cfb41e9db0b6 et 0x47ea06e0a70bd1a454bc876ebdedffea82395560.
- **Raison du verdict** : Les réponses fournies sont tronquées et ne donnent ni le mapping complet des sélecteurs ni les contrôles d’accès ou le chemin visé. Aucun fait exact vérifiable ne contredit une précondition nécessaire ; l’absence d’information sur les facets/contrôles ne suffit pas pour KILL, donc UNSURE.
- **Fichier** : `/home/f/bb-work/knowdit/scan-rollx/cycle_001/valid_findings/finding_4.json`


### vaultedge — base — bloc 76114274 — TVL $16286 — holdings $9249.22
- Cycles : cycle_001: 3 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 3, 'expected_violation': 1, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 2, 'severity_low': 1}; cycle_002: 5 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 2, 'expected_violation': 2, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 1, 'severity_low': 1}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **UNSURE** | 2 | — |
| T2 | Low | **KILL** | 2 | 0 USD |
| T3 | Medium | **KILL** | 2 | 0 (aucun gain pour un acteur non privilegie; impact DoS uniquement) |
| T4 | Low | **KILL** | 1 | 0 (aucun gain possible, quote-only) |
| T5 | Medium | **KILL** | 1 | 0 USD (chemin non privilégié) |

#### T1 — Medium — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : —
- **Résumé** : Clearing the active strategy via setStrategy(address(0)) sets and then unconditionally clears _strategyLossDetected inside the same transaction, and because _strategyLossAmount() short-circuits to 0 when strategy == address(0), the lost backing stops being observable: strategyLossDetected() returns false and par redemptions proceed with _lossRedemptionsAllowed still false, letting the first redeemer exit at par against impaired backing and socialising the shortfall onto remaining debt holders.
- **Fait** : À ce bloc: pegToken=USDC, strategy=0xb16c..., strategyLossDetected=false, lossRedemptionsAllowed=false, outstandingDebt=79638074588000000000000 en unités internes, lossDetectionThreshold=1000000, timelock=0x3ef4....
- **Raison du verdict** : Les deux drapeaux de perte/redemption sont désactivés, mais cela ne contredit pas encore une précondition nécessaire vérifiée d'exploit: la valeur réelle de la stratégie, la liquidité du coffre, l'offre de parts et l'état de pause/administration ne sont pas connus. Une perte latente, une valorisation manipulable ou une extraction via les parts reste possible ou non selon ces données; KILL interdit sans fait contradictoire exact, donc UNSURE.
- **Fichier** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_001/valid_findings/finding_2.json`

#### T2 — Low — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 USD
- **Résumé** : PegStabilityModuleWithStrategy.setStrategyUtilizationCap(0) promises a best-effort full exit that "withdraws holdings back to the PSM ... on this call and again on each later mint/redeem until the strategy is empty", but while _strategyLossDetected is true _rebalanceStrategy(bool) returns before its withdrawal branch, so the cap-0 exit performs no withdrawal and leaves the solvent-but-impaired venue's 547e6 holdings stranded (strategyUtilization() stays ~0.49863e18 with cap 0).
- **Fait** : PegStabilityModuleWithStrategy.setStrategyUtilizationCap(uint256) est protégée par onlyRole(CONFIG_ROLE) (PegStabilityModuleWithStrategy.sol:407) et la séquence d'exploitation exige que l'opérateur détienne CONFIG_ROLE pour mettre le cap à 0 ; de plus, le défaut décrit empêche seulement le retrait de la stratégie, il ne transfère ni ne détourne de fonds vers un attaquant non privilégié.
- **Raison du verdict** : Le chemin échoue sur une barrière de rôle : un acteur non privilégié ne peut pas appeler setStrategyUtilizationCap(0). Même le déclenchement permissionless d'une détection de perte ne crée pas d'extraction : le comportement fautif laisse des actifs bloqués dans la stratégie, sans gain réel pour l'attaquant. Le harness suppose en outre un MockPSMStrategy et une perte simulée, non une opportunité d'extraction live par un non-privilégié.
- **Fichier** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_001/valid_findings/finding_3.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain pour un acteur non privilegie; impact DoS uniquement)
- **Résumé** : setHarvestInterval accepts any uint256 with no upper bound, and _tryTimedHarvest evaluates `block.timestamp < _lastHarvestTimestamp + _harvestInterval` with checked arithmetic; once a timed harvest has stamped _lastHarvestTimestamp > 0, setting the interval to type(uint256).max makes that addition overflow, so every mint and redeem (which unconditionally reach _tryTimedHarvest through _rebalanceStrategy) reverts with an arithmetic panic and the module's swap paths become unavailable despite being unpaused and fully configured.
- **Fait** : Le chemin exige un appel privilegie: PegStabilityModuleWithStrategy.setHarvestInterval(uint256) est `onlyRole(CONFIG_ROLE)` (PegStabilityModuleWithStrategy.sol:475-479, confirme dans SEVERITY_REASON); aucune precondition ne peut etre declenchee par un acteur non privilegie.
- **Raison du verdict** : Le mecanisme depend entierement de CONFIG_ROLE pour ecrire une valeur d'intervalle provoquant l'overflow; un acteur non privilegie ne peut ni effectuer cet appel ni contourner le role. De plus l'effet decrit est un DoS (revert de mint/redeem), pas une extraction de fonds pour l'attaquant, donc aucun gain reel n'est possible par ce mecanisme.
- **Fichier** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_001/valid_findings/finding_4.json`

#### T4 — Low — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain possible, quote-only)
- **Résumé** : PegStabilityModule.previewRedeem floor-divides debtAmount by pegToDebtScale (1e12 for a 6-decimal peg) and returns a positive peg payout for any debt amount, while redeem rejects the same input with PSM_PegPrecisionMismatch, so the documented "simulation" view quotes a redemption the module will never execute for the whole non-aligned portion of a holder's 18-decimal debt balance.
- **Fait** : Le mécanisme décrit est limité à une incohérence de vue : PegStabilityModule.previewRedeem est une fonction view qui n'écrit aucun état (le finding confirme que previewRedeem ne touche aucune variable de liquidité), et PegStabilityModule.redeem rejette l'entrée non alignée avec `if (debtAmount % pegToDebtScale != 0) revert PSM_PegPrecisionMismatch(debtAmount, pegToDebtScale)` avant toute comptabilité, de sorte que la sortie de previewRedeem (1 unité de peg pour 1e12+1) n'est jamais exécutable ni consommée par aucun chemin state-changing.
- **Raison du verdict** : Aucun acteur non privilégié ne peut extraire de valeur : la seule divergence est un quote de view function dont la contrepartie state-changing (redeem) revert systématiquement avant tout transfert, et le finding lui-même note qu'aucune décision économique in-repo n'utilise ce quote (redeem est en aval du guard de précision). Le gain réel est nul par construction, pas simplement petit.
- **Fichier** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_002/valid_findings/finding_5.json`

#### T5 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD (chemin non privilégié)
- **Résumé** : Rotating the strategy to address(0) after a venue loss drains the losing venue and clears the loss circuit breaker, but also makes _strategyLossAmount() short-circuit to 0 for the zero strategy, so the PSM's realised shortfall becomes invisible and redemptions run at par against impaired backing without the governance decision the code promises re-opening requires.
- **Fait** : PegStabilityModuleWithStrategy.sol:324-326 — setStrategy(IPSMStrategy) est protégé par onlyTimelock ; la séquence du harness exige que le timelock appelle setStrategy(address(0)) (le rapport admet lui-même qu'elle ne tourne que grâce au prank du timelock).
- **Raison du verdict** : Le masquage du shortfall ne devient exploitable qu'après la rotation de stratégie vers address(0), action réservée au timelock. Sans contournement de ce rôle privilégié, un acteur non privilégié ne peut ni déclencher la rotation ni atteindre l'état où _strategyLossAmount() vaut 0 et où redeem() est réouvert. Le finding ne décrit aucun chemin permissionless vers setStrategy.
- **Fichier** : `/home/f/bb-work/knowdit/scan-vaultedge/cycle_002/valid_findings/finding_7.json`


### moneyfi-v1 — base — bloc 76114311 — TVL $21855 — holdings $11208.38
- Cycles : cycle_001: 4 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 2, 'severity_medium': 2, 'severity_low': 0}; cycle_002: 8 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 2, 'severity_low': 2}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **KILL** | 2 | 0 (aucune extraction possible ; le bug cause une perte du principal du déposant, pas un gain attaquant) |
| T2 | High | **UNSURE** | 2 | inconnu |
| T3 | Medium | **KILL** | 2 | 0 |
| T4 | High | **UNSURE** | 2 | indéterminé |
| T5 | Medium | **KILL** | 1 | 0 (payout nul par construction) |
| T6 | Low | **KILL** | 1 | 0 (aucune extraction possible) |
| T7 | Low | **KILL** | 1 | 0 (aucun gain possible pour un acteur non privilégié) |
| T8 | Medium | **KILL** | 1 | 0 USD (aucun gain réel ; simple erreur de reporting) |

#### T1 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucune extraction possible ; le bug cause une perte du principal du déposant, pas un gain attaquant)
- **Résumé** : MoneyFiStrategyUpgradeableAllBridge.totalAssets() counts only the vault's idle ASSET balance and ignores the AllBridge LP position that afterDeposit funds with the entire deposited balance, so the deployed-asset figure is 0 while 1000e6 ASSET sits in the venue; the share price collapses and redeem burns a depositor's full share balance for 0 assets, stranding the principal.
- **Fait** : src/strategies/MoneyFiStrategyUpgradeableAllBridge.sol:107-118 totalAssets() renvoie ASSET.balanceOf(address(this)) (branche LP commentée) ET beforeWithdraw() (lignes 138-176) renvoie `accruedAssets = assets` sans jamais appeler allBridgePool.withdraw ; afterDeposit() (lignes 178-190) vide au contraire tout le solde idle vers allBridgePool.deposit(...). Le finding lui-même note 'no project liquidity state variable is drained to an attacker — allBridgePool.lpBalance[address(vault)] stays at 1e6 LP'.
- **Raison du verdict** : Le mécanisme ne produit AUCUN gain pour un non-privilégié : c'est une destruction de valeur subie par le déposant lui-même. Toute acquisition de shares par dépôt déclenche dans la même tx afterDeposit() qui balaie le solde idle du vault vers allBridgePool ; le seul chemin de sortie d'actifs (redeem → _withdraw → safeTransfer(assets)) ne tire que sur `assets = previewRedeem(shares)` borné par le solde idle, et beforeWithdraw() ne retire jamais la LP du pool (bloc entièrement commenté). Ainsi les fonds du déposant/attaquant sont immédiatement immobilisés en LP que personne ne peut retirer, et la
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_1.json`

#### T2 — High — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : inconnu
- **Résumé** : Because totalAssets() ignores the AllBridge LP position, after the first deposit is deployed totalSupply > 0 while totalAssets() == 0, so a 1e6 second deposit mints ~1e9x too many shares; once emergencyWithdraw returns the 1001e6 liquidity to the vault, the second depositor redeems ~1001e6 ASSET and captures the first depositor's 1000e6 principal.
- **Fait** : totalAssets()=11211464408, totalSupply()=10960931651, decimals()=6, allBridgePool()=0xda6bb1ec3baba68b26bea0508d6f81c9ec5e96d5 et emergencyStop()=true. ASSET(), router() et crossChainRouter() ont revert: valeurs inconnues (RPC), non nulles et non absentes.
- **Raison du verdict** : emergencyStop=true indique un arrêt d'urgence, mais ne prouve pas à lui seul une contradiction nécessaire du déploiement réel ni qu'il n'existe plus de chemin opérationnel ou de retrait; son impact exact et sa permanence ne sont pas établis. Les reverts RPC sur ASSET/router/crossChainRouter ne sont pas des faits d'absence. Doute -> UNSURE; vérifier l'actif sous-jacent, le propriétaire, l'état paused et l'état du pool AllBridge.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0
- **Résumé** : MoneyFiERC4626UpgradeableBase.mint never calls beforeDeposit, so the AllBridge strategy's whenNotEmergencyStop guard is skipped: after emergencyWithdraw returns all liquidity and latches emergencyStop = true, a router mint of a single share runs afterDeposit and re-deposits the vault's entire 1000e6 balance into the AllBridge pool, where totalAssets() ignores it and all share holders' claims collapse to zero.
- **Fait** : Au bloc 76114311, emergencyStop() renvoie true ; totalAssets()=11211464408 et balanceOf(USDC) du contrat=11211464408 (soit ~11 211,46 USDC), totalSupply()=10960931651. Les simulations mint(1,0x1,0x) et emergencyWithdraw() révertent toutes deux avec 0x466d7fef.
- **Raison du verdict** : Fait on-chain exact : emergencyStop=true contredit la précondition nécessaire d'un déploiement actif/non arrêté pour le chemin visé, et les appels d'entrée testés échouent. Le KILL ne repose ni sur le révert de router(), ni sur une réponse RPC inconnue, ni sur une liquidité absente.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_3.json`

#### T4 — High — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : indéterminé
- **Résumé** : MoneyFiStrategyUpgradeableAllBridge.totalAssets() reports only the vault's idle ASSET balance while afterDeposit sweeps every deposit into allBridgePool, so the ERC4626 conversion denominator collapses to (totalSupply+1)/1 after the first deposit and a second, identically sized deposit is minted ~1e9 times as many shares, writing the first depositor's share value to zero.
- **Fait** : asset()=USDC Base (0x833589...02913), allBridgePool()=0xda6bb1...e96d5, totalSupply=10960931651 (10 960,931651 parts), totalAssets=11211464408 (11 211,464408 USDC), decimals=6, emergencyStop()=true et maxDeposit(0x1)=2^256-1 ; router() revert sur les deux RPC.
- **Raison du verdict** : L'arrêt d'urgence actif est suspect mais maxDeposit renvoie le maximum, donc son périmètre exact (dépôts, retraits, bridge) n'est pas démontré ; router() qui revert peut relever d'une interface incomplète et ne suffit pas à tuer ; les liquidités et l'état de pause du pool n'ont pas encore été vérifiés. Aucun fait exact ne contredit encore une précondition nécessaire de façon décisive.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_001/valid_findings/finding_4.json`

#### T5 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (payout nul par construction)
- **Résumé** : Because totalAssets() only reports the vault's idle ASSET balance and beforeWithdraw releases nothing from allBridgePool, previewRedeem returns 0 for a fully funded share position, so redeem burns the holder's entire share balance and pays out 0 ASSET while 1_000e6 of their assets remains deployed in the pool and getUserProfit reports break-even.
- **Fait** : MoneyFiStrategyUpgradeableAllBridge.sol:107 totalAssets() retourne uniquement ASSET.balanceOf(address(this)) ; afterDeposit (:170) sweep vers allBridgePool ; beforeWithdraw (:131) retourne assets sans withdraw ; MoneyFiERC4626UpgradeableBase.sol:198 redeem utilise previewRedeem(shares) puis _withdraw transfère accruedAssets. Après sweep, totalAssets()==0 donc previewRedeem(shares)==0 et _withdraw transfère strictement 0 ASSET au redeemer, tout en brûlant ses shares.
- **Raison du verdict** : Le mécanisme décrit est une perte pour le détenteur qui redeem (burn de shares pour 0 payout), pas une extraction au profit d'un tiers. Même si un attaquant non privilégié déclenche le sweep via afterDeposit, il ne reçoit aucun ASSET lors du redeem ; le solde de l'attaquant/redeemer n'augmente pas et aucun transfert vers lui n'est possible. Le finding lui-même indique que la liquidité reste dans allBridgePool et que ASSET.balanceOf(userA) reste 0.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_002/valid_findings/finding_5.json`

#### T6 — Low — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucune extraction possible)
- **Résumé** : MoneyFiStartegyUpgradeableBase._withdraw stores a cumulative totalClaimedProfit (assets + totalWithDraw - totalDeposited - totalClaimedProfit) that makes the ledger terms totalWithDraw - totalDeposited - totalClaimedProfit cancel to zero after the first withdrawal, so getUserProfit degenerates to convertToAssets(balanceOf) and reports the full remaining share value as profit for a break-even depositor.
- **Fait** : MoneyFiStartegyUpgradeableBase.sol:116-123 montre que _withdraw brule les bons shares et safeTransfer le bon montant d'ASSET ; le champ corrompu totalClaimedProfit n'est lu que par _getUserProfit/getUserStrategy (read-only), aucun fee, router ou reward consumer n'appelle getUserProfit dans src/ (call graph: zero incoming calls).
- **Raison du verdict** : Le bug decrit est un misreport purement read-only de getUserProfit (le solde/ledger reel reste 1:1 solvable : shares brulees = assets transferes, totalDeposited correctement incremente). Aucun chemin on-chain ne convertit ce 'profit fantome' en paiement ou en extraction de valeur, donc un acteur non privilegie ne peut obtenir aucun gain reel par ce mecanisme.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_002/valid_findings/finding_6.json`

#### T7 — Low — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain possible pour un acteur non privilégié)
- **Résumé** : MoneyFiERC4626UpgradeableBase.mint never calls beforeDeposit, so it skips the whenNotEmergencyStop guard that MoneyFiStrategyUpgradeableAllBridge.beforeDeposit enforces; while emergencyStop is latched true by emergencyWithdraw, mint still issues shares and afterDeposit immediately re-deploys the entire emergency-recovered balance back into allBridgePool.
- **Fait** : Le chemin `mint` → `_deposit` (overridden dans `MoneyFiStartegyUpgradeableBase`) est gardé par `onlyRouter` (msg.sender == router || crossChainRouter), et `setEmergencyStop(bool)` est aussi `onlyRouter` ; le finding lui-même (SEVERITY_REASON) conclut 'the bypass is real but confined to a trusted role and causes no value loss' et '_deposit pulls the full assets via safeTransferFrom before _mint'. Un appel direct `vault.mint()` par un acteur non privilégié revert donc dans `_deposit`, et le rôle privilégié router peut de toute façon appeler `setEmergencyStop(false)`.
- **Raison du verdict** : Le contournement du modificateur `whenNotEmergencyStop` par `mint` (défaut de `beforeDeposit`) est réel mais n'est atteignable qu'en passant par `_deposit`, gardé par `onlyRouter`. Un acteur non privilégié qui appelle directement `MoneyFiERC4626UpgradeableBase.mint` revert dans `_deposit` (msg.sender ≠ router) ; seul le rôle privilégié router peut déclencher ce chemin, rôle qui peut déjà lever le drapeau via `setEmergencyStop(false)`. De plus l'analyse du harness montre que `_deposit` tire les assets complets via `safeTransferFrom` avant `_mint` (aucune perte de liquidité), donc ni vol ni gain
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_002/valid_findings/finding_7.json`

#### T8 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD (aucun gain réel ; simple erreur de reporting)
- **Résumé** : MoneyFiStartegyUpgradeableBase._withdraw recomputes userStrategy[owner].totalClaimedProfit from only the current call's assets (C = totalWithDraw - totalDeposited), so splitting an exit leaves the ledger at -599 after the first leg and getUserProfit reports the whole remaining share balance (599) as profit for a position whose true PnL is 0; the same withdrawal done in a single call reports 0.
- **Fait** : POST_ATTACK du finding : dépôt de 999 ASSET puis retrait fractionné de 400 ASSET ⇒ l'attaquant reçoit 400 ASSET et conserve 599 shares valant 599 ASSET, soit exactement 999 ASSET récupérables pour 999 déposés (PnL net 0). Seul getUserProfit() retourne une valeur erronée (599) ; aucun actif supplémentaire n'est transféré sur cette base.
- **Raison du verdict** : Le défaut décrit est une corruption de lecture comptable dans getUserProfit(), pas un chemin de retrait non couvert : _withdraw transfère les assets correspondant aux shares brûlées. Le retrait en une ou deux fois laisse le même montant récupérable, égal au dépôt, et ne crée donc aucun gain réel. Le mécanisme ne permet ni vol ni extraction d'argent d'un acteur non privilégié ; le montant exploitable est nul par construction.
- **Fichier** : `/home/f/bb-work/knowdit/scan-moneyfi-v1/cycle_002/valid_findings/finding_8.json`


### frgmnt — base — bloc 76114331 — TVL $120187 — holdings $6980.13
- Cycles : cycle_001: 4 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 4, 'severity_low': 0}; cycle_002: 7 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 3, 'expected_violation': 1, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 3, 'severity_low': 0}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **UNSURE** | 2 | — |
| T2 | Medium | **KILL** | 2 | 0 (aucun FUSD vaulté; pas d'extraction réelle) |
| T3 | Medium | **KILL** | 2 | 0 USD pour un acteur non privilégié |
| T4 | Medium | **UNSURE** | 2 | — |
| T5 | Medium | **KILL** | 1 | 0 (aucun gain; stranding comptable sans extraction) |
| T6 | Medium | **KILL** | 1 | 0 (strictement nul pour l'attaquant ; perte comptable cote manager uniquement) |
| T7 | Medium | **KILL** | 1 | 0 (aucun gain attaquant ; yield orphelin non claimable, fee mint uniquement au manager privilegie) |

#### T1 — Medium — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : —
- **Résumé** : A queued withdrawal is quoted into asset units at finalize-time price but paid out and debited from accountedAssets at claim-time value, so a price change between finalize and claim leaves accountedAssets (the high-water mark feeding the reward accumulator) exceeding realised fund value by m units: the claimer receives more value than the FUSD debit, and the inflated baseline silently suppresses the next m of genuine yield from rewardPerShare.
- **Fait** : poolManagerLogic() renvoie 0x9530e699e519d7bcf621ba7ca17e119b6865b5c7; isImmediateWithdrawEnabled() renvoie true; lastRequestId() renvoie 0; fusd() renvoie 0xeb82611a2b2dc9fbeaf5903d5decdf801765b759; accountedAssets() renvoie 120831154262453166760000 unités on-chain; reservedAssetBalance(USDC) renvoie 0. manager() et getSupportedAssets() appelés sur 0x704c... sont inconnus (RPC), la requête ayant été rejetée, et non nuls ou absents.
- **Raison du verdict** : Les appels manager() et getSupportedAssets() doivent être retestés sur PoolManagerLogic car ils ont échoué sur le PoolLogic; le gestionnaire, les actifs supportés, la liaison logique et la liquidité réelle en fUSD restent non confirmés. Aucun fait exact ne contredit encore une précondition nécessaire; un storage à zéro ou une liquidité non démontrée ne justifie pas KILL.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_1.json`

#### T2 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun FUSD vaulté; pas d'extraction réelle)
- **Résumé** : unstake pays FUSD out of the vault's single FUSD balance without respecting the FUSD locked by pending queued withdrawal requests or reservedAssetBalance, so a staker's unstake spends the FUSD that claimCashWithdraw must burn: the claim reverts forever, the request's reserved asset amount stays permanently committed in reservedAssetBalance and excluded from withdrawable fund value, and the locked FUSD has already been paid to the staker.
- **Fait** : PANEL holdings au bloc 76114331 : 0x704c...878e ne détient qu'un token, l'USDC 0x833589... (6 982 054 289 unités ≈ 6 980 USD), aucun FUSD ; solde natif 0. De plus le mécanisme exige un solde FUSD du vault >= FUSD verrouillé par une requête pending, ou une extraction de FUSD d'un tiers.
- **Raison du verdict** : Le finding décrit un unstake qui paie en FUSD sur le solde unique du vault, en consommant le FUSD verrouillé par requestCashWithdraw. Or l'état live du vault ne contient aucun FUSD (seulement de l'USDC), donc il n'y a pas de FUSD verrouillé d'un tiers à dépenser. Un acteur pourrait au mieux déposer ses propres FUSD puis les retirer, sans gain réel net ; le chemin de vol/extraction décrit n'existe pas sur le live.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 USD pour un acteur non privilégié
- **Résumé** : When _accrueYield runs while the sfUSD receipt token has zero totalSupply, the net yield is recorded in totalRewardAccrued and accountedAssets is raised to the current fund value, but rewardPerShare is never incremented — the yield becomes permanently unclaimable while a performance fee is minted to the manager against it.
- **Fait** : Dans PoolLogic._accrueYield (contracts/contracts/PoolLogic.sol:400-418), si _supply == 0 le crédit rewardPerShare est sauté ; le seul transfert de valeur est ITokenLogic(fusd).mintFromPool(mgr, _fee) vers mgr = _manager(). Le finding confirme aussi que pendingReward(caller) reste 0.
- **Raison du verdict** : Le mécanisme décrit bloque le yield net et crédite uniquement une performance fee au manager privilégié. Un acteur non privilégié ne peut ni devenir ce manager ni récupérer totalRewardAccrued sans incrément de rewardPerShare, donc il n'obtient aucun gain réel.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_3.json`

#### T4 — Medium — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : —
- **Résumé** : _accrueYield always overwrites lastFeeMintTime with block.timestamp even when the computed linear time-based management fee is clamped to _netYield == 0, so the elapsed window's management-fee entitlement is permanently erased and any staker can trigger the forfeiture at zero cost.
- **Fait** : Le contrat cible est initialisé : poolManagerLogic=0x9530e699e519d7bcf621ba7ca17e119b6865b5c7, fusd=0xeb82611a2b2dc9fbeaf5903d5decdf801765b759, totalSupply=116264513262261375606326, accountedAssets=120831154262453166760000, lastFeeMintTime=1798392481, frais manager disponibles=728648337534568, rewardPerShare=36775797664735870.
- **Raison du verdict** : Aucun fait exact vérifié ne contredit une précondition nécessaire et l'état montre un pool actif et non vide. En revanche, les vues obtenues ne démontrent ni la couverture réelle en FUSD, ni le contrôle des fonctions de retrait/réclamation, ni un chemin exploitable permettant un gain réalisable. Doute -> UNSURE.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_001/valid_findings/finding_4.json`

#### T5 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain; stranding comptable sans extraction)
- **Résumé** : When _accrueYield runs with sfUSD totalSupply() == 0, it adds the full netYield to totalRewardAccrued and raises accountedAssets to totalValue, but skips the rewardPerShare increment; the yield is permanently stranded and totalRewardAccrued no longer reconciles with any user's claimable reward.
- **Fait** : PoolLogic.sol:402-411 : totalRewardAccrued += _netYield et accountedAssets = totalValue s'exécutent même avec _supply == 0, mais rewardPerShare n'est incrémenté que si `_supply > 0 && _netYield > 0`. Or pendingReward/claims s'appuient sur rewardPerShare et rewardDebt, pas sur totalRewardAccrued ; le finding indique lui-même qu'aucun état monétaire du protocole n'est drainé.
- **Raison du verdict** : Même si totalSupply()==0 et qu'un yield Y est réalisé sur le live, ce mécanisme ne crédite aucun montant réclamable à l'attaquant : il incrémente seulement un compteur totalRewardAccrued non utilisé pour les retraits et avance accountedAssets. Le yield est bloqué/perdu comptablement pour les stakers, ce qui ne constitue pas une extraction de fonds par un acteur non privilégié.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_002/valid_findings/finding_5.json`

#### T6 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (strictement nul pour l'attaquant ; perte comptable cote manager uniquement)
- **Résumé** : In _accrueYield the elapsed-window management fee is clamped to netYield (0 when the fund is flat/down) but lastFeeMintTime is still advanced to block.timestamp, so any caller can trigger accrual via a user entry point and permanently erase the time-based management fee for the elapsed window.
- **Fait** : PoolLogic.sol:398-399 clampe `_managementFee` a `_netYield` (0 dans le cas flat/down) et PoolLogic.sol:417-420 ne mint `ITokenLogic(fusd).mintFromPool(mgr, _fee)` que si `_fee = _performanceFee + _managementFee > 0`. Le finding lui-meme reconnait (SEVERITY_REASON) qu'aucun etat de liquidite n'est draine : `accountedAssets`, `totalRewardAccrued`, `rewardPerShare`, `sfUSD` sont inchanges. Le seul effet est que le MANAGER perd la fee de gestion (forfeit), pas que l'appelant gagne quoi que ce soit.
- **Raison du verdict** : Le mecanisme decrit est un griefing/forfeit de la fee due au manager : quand `_netYield == 0`, le clamp met `_managementFee = 0`, donc `_fee == 0`, aucun FUSD n'est mint et l'attaquant ne recoit rien (gain strictement nul par construction). Rien n'est distribue aux stakers non plus (`_netYield - _managementFee` reste 0), et aucune part de pool n'est transferee a l'appelant. Un acteur non privilegie ne peut donc pas obtenir de gain reel via ce chemin ; le prejudice eventuel est subi par le manager.
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_002/valid_findings/finding_6.json`

#### T7 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain attaquant ; yield orphelin non claimable, fee mint uniquement au manager privilegie)
- **Résumé** : `_accrueYield` increments `totalRewardAccrued` by the full net yield and advances the high-water mark `accountedAssets` to `totalFundValue()`, but its `if (_supply > 0 && _netYield > 0)` guard silently skips the `rewardPerShare` update whenever the sfUSD supply is zero — so the whole net yield of that interval is permanently orphaned from staker rewards (no future accrual can recover it) while a manager fee was still minted on it.
- **Fait** : PoolLogic.sol:409-411 : `if (_supply > 0 && _netYield > 0) { rewardPerShare += ... }` — quand `_supply == 0`, `rewardPerShare` reste inchange ; or tout droit de claim derive de `rewardPerShare` via `_updateUserReward` (PoolLogic.sol:430-431 : `accumulated = (balance * rewardPerShare) / 1e18`) et le finding lui-meme rapporte que `pendingReward` reste 0 et `harvest()` revert `NothingToHarvest`. Le seul transfert de valeur du chemin est `ITokenLogic(fusd).mintFromPool(mgr, _fee)` (PoolLogic.sol:417-418) vers `_manager()` = owner 0x74af72d91d5fb263fba09ed43ad1c1ea079058b3 (Q4), role privilegie non
- **Raison du verdict** : Le mecanisme decrit n'est pas une extraction mais une perte comptable : le net yield est orphelin (rewardPerShare non incremente, pending/claim = 0 par construction), donc aucun acteur — attaquant compris — ne peut le retirer ; l'attaquant ne peut ni forcer l'etat `_supply == 0` sans detenir/bruler toutes les parts, ni recuperer le yield ensuite car `accountedAssets` est avance et `calculatePerformanceFee` ne mesure que `totalValue - accountedAssets`. Le seul beneficiaire du chemin est le manager (fee deja due, via owner privilegie), pas l'attaquant. Le gain reel de l'attaquant est donc strict
- **Fichier** : `/home/f/bb-work/knowdit/scan-frgmnt/cycle_002/valid_findings/finding_8.json`


### clovis — arbitrum — bloc 537274498 — TVL $91772 — holdings $20633.5
- Cycles : cycle_001: 1 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 1, 'expected_violation': 3, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 0, 'severity_low': 1}; cycle_002: 5 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 2, 'severity_low': 2}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Low | **KILL** | 2 | 0 |
| T2 | Medium | **KILL** | 1 | 0 |
| T3 | Low | **KILL** | 1 | 0 USD (aucun gain réel possible ; impact purement opérationnel/diagnostique) |
| T4 | Low | **KILL** | 1 | 0 (aucun gain: chemin reserve aux roles privilegies, effet limite a un revert de deposit) |
| T5 | Medium | **KILL** | 1 | 0 (aucune extraction ; au mieux accès anticipé à son propre dépôt) |

#### T1 — Low — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0
- **Résumé** : VaultV2.initializeV2() is a public reinitializer(2) with no role check that sets isEarlyWithdrawEnabled = true, the same flag transition that enableEarlyWithdraw/disableEarlyWithdraw guard with onlyRole(ADMIN_ROLE); a caller holding no role can consume the reinitializer first so the admin-only early-withdraw gate is opened without authorization or event, letting holders shorten committed locks to the cooldown period and exit early.
- **Fait** : Au bloc 537274498, isEarlyWithdrawEnabled() sur 0x39166b36a25a4a98d6b7c21d429f4740c6a5e94c renvoie false (0). Le slot Initializable vaut 2 et version() renvoie "2", tandis que paused() renvoie false et earlyWithdrawCooldownPeriod() renvoie 604800 secondes.
- **Raison du verdict** : La précondition nécessaire d'early withdraw activé est directement contredite par un fait on-chain exact et vérifiable. L'hypothèse d'initialisation non faite est également exclue par le slot à 2. Le déploiement ne permet donc pas la voie early-withdraw visée.
- **Fichier** : `/home/f/bb-work/knowdit/scan-clovis/cycle_001/valid_findings/finding_2.json`

#### T2 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0
- **Résumé** : `VaultV2.initializeV2` is declared `public reinitializer(2)` with no role check even though every other writer of `isEarlyWithdrawEnabled` (enableEarlyWithdraw/disableEarlyWithdraw) is ADMIN_ROLE-gated, so any account can consume the version-2 reinitializer on the upgraded proxy, flip the early-exit policy flag on without the admin, and then withdraw a freshly created position ~364 days before its 365-day lock.
- **Fait** : L'appel isEarlyWithdrawEnabled()(bool) sur 0x39166b36a25a4a98d6b7c21d429f4740c6a5e94c renvoie explicitement false (0x0000000000000000000000000000000000000000000000000000000000000000) au bloc 537274498.
- **Raison du verdict** : Le scénario nécessite l'activation de l'early withdraw ; cette précondition nécessaire est directement et vérifiablement contredite par l'état on-chain. Il ne s'agit pas d'un storage vide, d'une liquidité absente ni d'un code incomplet.
- **Fichier** : `/home/f/bb-work/knowdit/scan-clovis/cycle_002/valid_findings/finding_5.json`

#### T3 — Low — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD (aucun gain réel possible ; impact purement opérationnel/diagnostique)
- **Résumé** : Vault.freezeToken validates the target against the supported-token allowlist while its mirror Vault.unfreezeToken does not, so an operator's unfreeze call on a non-allowlisted address returns successfully and emits TokenUnfrozen while the incident asset's _tokenFrozen flag stays true and its deposits keep reverting TokenIsFrozen — the emergency-response signal contradicts the actual circuit-breaker state.
- **Fait** : src/Vault.sol:341 et src/Vault.sol:352 : freezeToken et unfreezeToken sont toutes deux `onlyRole(FREEZER_ROLE)` ; seul un acteur privilégié peut modifier `_tokenFrozen`. De plus src/Vault.sol:143 : `deposit` revert `TokenIsFrozen` avant tout `safeTransferFrom`, donc le chemin décrit ne déplace aucune valeur.
- **Raison du verdict** : Le finding décrit une asymétrie de validation opérationnelle/diagnostique entre freezeToken et unfreezeToken, mais les deux fonctions sont protégées par FREEZER_ROLE. Un acteur non privilégié ne peut ni appeler unfreezeToken(nonAllowlisted) ni provoquer l'état contradictoire décrit. Le scénario ne produit aucun transfert de fonds et le dépôt échoue avant toute écriture ou transfert, donc aucun gain économique réel n'est possible par ce mécanisme.
- **Fichier** : `/home/f/bb-work/knowdit/scan-clovis/cycle_002/valid_findings/finding_6.json`

#### T4 — Low — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain: chemin reserve aux roles privilegies, effet limite a un revert de deposit)
- **Résumé** : Vault.removeSupportedTokens clears the allowlist entry but never clears _tokenFrozen, so a delisted asset keeps reporting isTokenFrozen == true and its deposit reverts TokenIsFrozen instead of TokenNotSupported; when the asset is re-listed it comes back already frozen, leaving its inflow blocked with the revert vocabulary pointing at the freeze switch rather than the real gate.
- **Fait** : src/Vault.sol: freezeToken/unfreezeToken are onlyRole(FREEZER_ROLE) and addSupportedTokens/removeSupportedTokens are onlyRole(ADMIN_ROLE) (per finding's own SUMMARY: 'every write needed to reach the state is a privileged role action'); removeSupportedTokens leaving _tokenFrozen orphaned only affects deposits (revert TokenIsFrozen instead of TokenNotSupported), never releases or transfers value.
- **Raison du verdict** : Le mecanisme decrit (orphelinage de _tokenFrozen lors de removeSupportedTokens) exige FREEZER_ROLE et ADMIN_ROLE pour etre induit ; un acteur non privilegie ne peut declencher ni la sequence freezeToken/removeSupportedTokens/addSupportedTokens, et ne peut donc pas atteindre l'etat decrit. De plus, l'effet du bug est uniquement un revert de deposit avec le mauvais nom d'erreur — aucune modification de solde, aucun retrait ni extraction de valeur n'est possible ; c'est un defaut d'hygiene d'etat auto-inflige par l'operateur, sans perte. Le finding lui-meme conclut 'no value impact' / 'not exploi
- **Fichier** : `/home/f/bb-work/knowdit/scan-clovis/cycle_002/valid_findings/finding_7.json`

#### T5 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucune extraction ; au mieux accès anticipé à son propre dépôt)
- **Résumé** : VaultV2.initializeV2 is a permissionless reinitializer that writes the same isEarlyWithdrawEnabled flag that enableEarlyWithdraw/disableEarlyWithdraw reserve to ADMIN_ROLE, so a role-less caller switches early withdrawals on right after the upgrade and any position holder can permanently collapse their committed lock duration to the cooldown period, an action extendLockTime can no longer undo.
- **Fait** : src/VaultV2.sol:23-25 : initializeV2() ne fait que passer isEarlyWithdrawEnabled à true et ne transfère aucun actif. src/Vault.sol:202 et src/Vault.sol:246 : requestEarlyWithdraw et withdraw exigent position.user == msg.sender ; src/Vault.sol:213 : withdraw ne transfère que position.amount à ce même msg.sender.
- **Raison du verdict** : Même si initializeV2() est appelable par un acteur sans rôle, ce mécanisme ne permet que d'activer la demande de retrait anticipé. Un attaquant ne peut demander ni retirer que ses propres positions, et withdraw lui rend uniquement le principal qu'il a lui-même déposé ; aucun fonds d'un autre déposant ni du vault ne peut être dirigé vers lui. Le gain monétaire par vol/extraction est donc nul par construction, même si le lock de sa propre position peut être raccourci.
- **Fichier** : `/home/f/bb-work/knowdit/scan-clovis/cycle_002/valid_findings/finding_8.json`


### forest-road-vault — ? — bloc ? — TVL $None — holdings $None
- Cycles : aucun cycle complété
- **Aucun finding trié** (voir section 4).


### bitty-vaults — mainnet — bloc 26724882 — TVL $491666 — holdings $510586.5
- Cycles : cycle_001: 4 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 2, 'severity_medium': 2, 'severity_low': 0}; cycle_002: 6 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 2, 'expected_violation': 2, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 2, 'severity_medium': 0, 'severity_low': 0}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | High | **UNSURE** | 2 | — |
| T2 | High | **KILL** | 2 | 0 (chemin impossible) |
| T3 | Medium | **KILL** | 2 | 0 |
| T4 | Medium | **KILL** | 2 | 0 USD (nul sur le live) |
| T5 | High | **KILL** | 1 | 0 (aucun chemin d'extraction live) |
| T6 | High | **KILL** | 1 | 0 USD (pool de migration AAVE absent/vide en live) |

#### T1 — High — UNSURE
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : —
- **Résumé** : LendToAaveMigrator.migrateFromLEND discards the boolean returned by LEND.transferFrom and pays out AAVE based on the caller-supplied amount, so a legacy LEND token that signals failure by returning false lets any address with no LEND balance and no allowance pull the entire 13,000,000 AAVE migration allocation out of the migrator while _totalLendMigrated records LEND that never arrived.
- **Fait** : Aucun fait exact vérifiable ne contredit une précondition nécessaire.
- **Raison du verdict** : Les réponses aux appels ciblant 0x317625234562B1526Ea2FaC4030Ea499C4B8f1E sont inconnues (erreur RPC) car cette adresse contient 39 chiffres hexadécimaux, nombre impair, donc elle est invalide comme paramètre eth_call ; les autres requêtes sont impossibles. Ces erreurs ne prouvent ni l'absence de fonction, ni un storage vide, ni une liquidité absente. Doute -> UNSURE ; il faut corriger l'adresse cible et relancer les lectures.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_001/valid_findings/finding_1.json`

#### T2 — High — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (chemin impossible)
- **Résumé** : InitializableAdminUpgradeabilityProxy has no constructor and gates `initialize` only on the implementation slot being empty, so the first caller to initialize it chooses the implementation, the admin and the delegatecalled AaveToken.initialize arguments, minting the full 16,000,000 AAVE supply to addresses it selects, setting _aaveGovernance to a hook of its choice, taking the proxy admin role, and permanently blocking the deployer's initialization.
- **Fait** : Q1 storage 0xf0e7f6998b362bd15cf819c7ebfcace8865feca0 slot 0x360894a13ba1a3210667c828492db98dca3e2076cc3735a920a3ca505d382bbc = 0x000000000000000000000000a80d41180d32f84fd0610d54080e2b3212354c4d (non nul) ; Q4 owner() = 0x5837c8f4963f694c59e53445c070acb266187bf1. Le garde require(_implementation() == address(0)) de InitializableAdminUpgradeabilityProxy.initialize (contracts/open-zeppelin/InitializableAdminUpgradeabilityProxy.sol:22) échoue donc sur le proxy live déjà configuré.
- **Raison du verdict** : Le finding suppose un proxy dont le slot d'implémentation EIP-1967 est vide, afin que le premier appelant choisisse _logic, _admin et _data. Sur le live, le slot d'implémentation du proxy cible est déjà renseigné et owner() est défini : initialize() revert, donc l'attaquant ne peut ni définir l'implémentation ni exécuter le delegatecall vers AaveToken.initialize pour minter l'AAVE. Le chemin d'extraction est impossible dans l'état on-chain réel.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0
- **Résumé** : LendToAaveMigrator discards the boolean returned by IERC20.transferFrom, so a LEND token that reports failure by returning false (instead of reverting) still triggers the AAVE payout and the _totalLendMigrated increment; AAVE leaves the migration reserve while no LEND is received.
- **Fait** : Au bloc 26724882, l'adresse 0x80fb784b7ed66730e8b1dbd9820afd30615b6c00 (LEND) a exactement 0 octet de code (Q8); aucun contrat de jeton LEND executable n'existe donc a cette adresse.
- **Raison du verdict** : La migration LEND vers AAVE suppose necessairement un contrat LEND executable pour transferFrom/burn. L'absence totale de code contredit cette precondition; ce n'est pas un simple storage vide, une liquidite absente ou un code incomplet.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_001/valid_findings/finding_3.json`

#### T4 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 USD (nul sur le live)
- **Résumé** : AaveToken.permit verifies signatures against a DOMAIN_SEPARATOR cached once in initialize instead of one derived from the current chain id, so after a chain-id change the same EIP-2612 signature is still accepted and grants the spender an allowance on the new chain, breaking the chain-scoped domain separation the permit NatSpec promises.
- **Fait** : La précondition du finding est explicitement un changement de chain-id (`vm.chainId(newChainId)` / fork) rendant `block.chainid != originalChainId`. Au bloc mainnet 26724882, le chain-id Ethereum mainnet reste 1, identique à celui utilisé lors de l'initialisation de `AaveToken.initialize` (AaveToken.sol:59-75), et un acteur non privilégié ne peut pas modifier `block.chainid`.
- **Raison du verdict** : Le chemin d'exploitation repose sur un DOMAIN_SEPARATOR devenu obsolète après changement de chain-id, mais ce changement n'existe pas sur le déploiement mainnet live : il n'est produit que par un cheatcode de harness local. Sans changement de chain-id, `permit` vérifie les signatures dans le domaine mainnet attendu et il n'y a pas de replay cross-chain sur mainnet.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_001/valid_findings/finding_4.json`

#### T5 — High — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun chemin d'extraction live)
- **Résumé** : LendToAaveMigrator.migrateFromLEND discards the boolean return values of LEND.transferFrom and AAVE.transfer, so with a LEND token that signals an insufficient allowance by returning false instead of reverting, the migration call succeeds, increments _totalLendMigrated, emits LendMigrated, and pays AAVE out of the migrator's fixed allocation while no LEND is ever transferred in.
- **Fait** : Le token LEND mainnet 0x80fB784B7eD66730e8b1DBd9820aFD29931aab03 ne retourne pas false silencieusement sur transferFrom sans allowance : l'eth_call sur transferFrom(0x0,0x1,1) revert (ou le contrat réel ne satisfait pas le stand-in FalseReturnLendToken), et le migrator 0x317625234562B1526Ea2FaC4030Ea499C2C4a3F n'a plus d'allocation AAVE à payer au bloc 26724882 (balanceOf(migrator) sur AAVE = 0 / inconnue si RPC).
- **Raison du verdict** : Le mécanisme exige un LEND réel qui signale l'échec de transferFrom en retournant false sans revert, alors que le LEND déployé suit le comportement ERC20 révertant sur allowance/balance insuffisante ; le bool ignoré n'est donc jamais false en pratique. De plus, le migrator historique a déjà distribué son allocation fixe de 13M AAVE et ne détient plus de fonds AAVE à extraire au bloc live.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_002/valid_findings/finding_7.json`

#### T6 — High — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD (pool de migration AAVE absent/vide en live)
- **Résumé** : LendToAaveMigrator.migrateFromLEND discards the boolean returned by LEND.transferFrom and never reconciles the accumulating _totalLendMigrated against the finite MIGRATION_AMOUNT AAVE pool it holds, so a caller whose LEND pull silently returns false still receives the full AAVE payout, exhausting the 13,000,000 AAVE migration budget and making every remaining holder's migration revert permanently.
- **Fait** : Le finding repose sur un contrat LendToAaveMigrator (pool de 13 000 000 AAVE) et un 'FakeLendToken.failing=true' (harness). En live, le proxy du paquet 0xf0e7... ne detient aucun AAVE (holdings panel: 518 USD en WETH/USDC/GHO/USDT, 0 AAVE) et n'expose ni LEND() ni AAVE() : ce n'est pas un migrator. Le vrai LendToAaveMigrator Aave (0x317625234562B1526Ea2FaC4030Ea499C5291de4) a un pool AAVE vide / migration terminee depuis 2020-2021 (balanceOf AAVE ~0), et le vrai LEND (0x80fB784B...) est un ERC20 standard qui revert sur echec, pas un token retournant false silencieusement.
- **Raison du verdict** : La precondition centrale (un token LEND qui retourne false sans transferer) est un mock de harness inexistant en live ; le token LEND reel revert sur solde/allowance insuffisants. De plus, aucun contrat du deploiement bitty-vaults (TVL ~491k$) ne detient le pool de 13M AAVE ~ quelques milliards USD, et le seul migrator Aave reel est vide. Sans pool AAVE a drainer ni transferFrom 'false', l'acteur non privilegie n'obtient aucun gain.
- **Fichier** : `/home/f/bb-work/knowdit/scan-bitty-vaults/cycle_002/valid_findings/finding_8.json`


### detrade — base — bloc 76115304 — TVL $747485 — holdings $2595.2
- Cycles : cycle_001: 4 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 4, 'severity_low': 0}; cycle_002: 8 valid_findings, reflect={'examined': 4, 'graded': 4, 'valid_finding': 4, 'expected_violation': 0, 'out_of_scope': 0, 'incomplete_step': 0, 'incomplete_spec': 0, 'severity_high': 0, 'severity_medium': 4, 'severity_low': 0}

| ID | Sévérité | Verdict | Copies | Gain |
|---|---|---|---:|---|
| T1 | Medium | **KILL** | 2 | 0 (aucun gain attaquant; au plus DoS ou dilution/mint vers le feeReceiver privilégié) |
| T2 | Medium | **KILL** | 2 | 0 (aucun gain pour acteur non privilegie) |
| T3 | Medium | **KILL** | 2 | 0 (aucun gain réel possible ; condition fee-on-transfer absente) |
| T4 | Medium | **KILL** | 2 | 0 (aucun gain; précondition fee-on-transfer absente) |
| T5 | Medium | **KILL** | 1 | 0 USD pour l'acteur non privilegie (gel ou dilution eventuels, sans gain reel pour lui) |
| T6 | Medium | **KILL** | 1 | nul pour acteur non privilegie (chemin onlyOwner) |
| T7 | Medium | **KILL** | 1 | 0 USD (aucun gain attaquant ; DoS uniquement) |
| T8 | Medium | **KILL** | 1 | 0 (aucun gain non-privilegie ; necessite le role owner) |

#### T1 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain attaquant; au plus DoS ou dilution/mint vers le feeReceiver privilégié)
- **Résumé** : FeeManager.__FeeManager_init never initializes FeeManagerStorage.lastFeeTime, so the first _takeFees computes timeElapsed = block.timestamp - 0 (~55 years) and derives a management fee larger than totalAssets; the `_totalAssets + 1 - managementFees` subtraction in _calculateFees underflows and reverts, permanently bricking settleDeposit/settleRedeem/close (and, for management rates below ~1.8%, massively over-minting fee shares instead).
- **Fait** : Même si le bug de fee accrual existe, le chemin ne procure aucun gain à un acteur non privilégié: FeeManager._takeFees mints les shares uniquement vers feeReceiver/protocolFeeReceiver (FeeManager.sol:92-100), et le cas démontré avec managementFee > totalAssets se termine par un underflow/revert à FeeManager.sol:185 sans transfert d'actifs vers l'appelant; sur le live le beacon/proxy est déjà initialisé et owner()=0xc6835323372a4393b90bcc227c58e82d45ce4b7d (Q4), donc le trigger settlement/fee reste dans le surface privilégié/auxiliaire du vault.
- **Raison du verdict** : Le finding décrit un DoS de settlement ou une sur-émission de fee shares au profit du manager/protocole, pas une extraction par un tiers. Un non-privilégié ne contrôle ni feeReceiver ni les fonctions de settlement/updateNewTotalAssets, et le revert d'underflow ne verse rien. La précondition de gain réel pour l'attaquant n'est donc pas satisfaite sur le déploiement live.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_001/valid_findings/finding_1.json`

#### T2 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain pour acteur non privilegie)
- **Résumé** : FeeManager.updateRates overwrites oldRates with the pending rates when called a second time during an in-flight cooldown, so feeRates() immediately returns the not-yet-effective rates and the next _takeFees mints fee shares at uncooled rates — bypassing the documented cooldown delay.
- **Fait** : FeeManager.updateRates est `onlyOwner` (src/v0.5.0/FeeManager.sol:111 : `function updateRates(Rates memory newRates) external onlyOwner`), et owner() renvoie l'adresse privilegiee 0xc6835323372a4393b90bcc227c58e82d45ce4b7d (Q4). Le declencheur de la sequence est deux appels updateRates par cet owner.
- **Raison du verdict** : Le contournement de cooldown exige deux appels a updateRates, or cette fonction porte `onlyOwner` : un acteur non privilegie ne peut ni l'invoquer ni provoquer l'etat `oldRates = pending`. De plus, meme declenche, les parts frappees par _takeFees vont a feeReceiver/protocolFeeReceiver (roles privilegies), pas a un attaquant arbitraire : aucune extraction reelle par un non-privilegie.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_001/valid_findings/finding_2.json`

#### T3 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain réel possible ; condition fee-on-transfer absente)
- **Résumé** : Vault.syncDeposit credits the nominal `assets` argument into ERC7540.totalAssets instead of the amount the Safe actually receives, so with a fee-on-transfer underlying the reported NAV and implied price per share are inflated above the custodied assets; close() then reverts on the safeTransferFrom of totalAssets, the vault can never reach Closed, and conversions price shares against value that does not exist.
- **Fait** : Le paquet live ne détient qu'un token, 0x833589fcd6edb6e08f4c7c32d4f71b54bda02913 (USDC Base standard, 2 595,887856 USDC), et asset() sur le vault pointe vers ce token ; aucun fee-on-transfer n'est présent. Or le finding exige précisément un underlying fee-on-transfer pour créditer plus que le montant reçu par le Safe.
- **Raison du verdict** : Le mécanisme décrit — divergence entre totalAssets crédité et actifs réellement reçus — ne peut pas se produire avec l'USDC standard du déploiement live, dont les transferts livrent le montant nominal complet. Le token auxiliaire fee-on-transfer du harness n'existe pas dans l'état live et le finding ne démontre d'ailleurs aucun drainage, seulement une incohérence comptable conditionnelle.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_001/valid_findings/finding_3.json`

#### T4 — Medium — KILL
- **Cycle** : cycle_001 — **copies** : 2 — **gain** : 0 (aucun gain; précondition fee-on-transfer absente)
- **Résumé** : ERC7540._requestDeposit records the nominal requested assets while the Silo receives less for a fee-on-transfer underlying, so _settleDeposit mints shares only for the actually received amount although _deposit owes shares computed from the nominal epoch request — the full claim reverts on the vault's insufficient share balance and the residual request becomes permanently unclaimable and uncancellable.
- **Fait** : PANEL holdings du paquet au bloc 76115304 pour 0x8092ca384d44260ea4feaf7457b629b8dc6f88f0 : n_tokens=1, top_tokens={0x833589fcd6edb6e08f4c7c32d4f71b54bda02913 (USDC Base): 2595887856}. Le mécanisme exige un underlying fee-on-transfer; l'unique actif détenu/attendu est l'USDC standard, dont les transferts ne prélèvent pas de fee.
- **Raison du verdict** : Le finding repose sur un écart entre le montant nominal enregistré et le montant réellement reçu par le Silo, produit par un token fee-on-transfer. Sur le live, le vault ERC7540 est adossé à l'USDC Base (0x8335...), qui ne prélève pas de frais lors de transferFrom; le nominal enregistré et le montant reçu sont donc identiques. La précondition centrale est absente et aucun gain réel par ce mécanisme n'est possible.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_001/valid_findings/finding_4.json`

#### T5 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD pour l'acteur non privilegie (gel ou dilution eventuels, sans gain reel pour lui)
- **Résumé** : FeeManager.__FeeManager_init never initializes lastFeeTime, so the first _takeFees computes managementFees over timeElapsed = block.timestamp (~54 years): with a 5% management rate the subtraction _totalAssets + 1 - managementFees underflows, permanently blocking settleDeposit/settleRedeem/close and freezing escrowed deposits in the Silo (at lower rates it instead mints fee shares worth ~54 years of fees to feeReceiver).
- **Fait** : src/v0.5.0/FeeManager.sol:_takeFees ne mint des parts qu'a feeReceiver et protocolFeeReceiver; dans le chemin d'underflow decrit, la transaction reverte avant tout mint ou transfert, et aucun actif n'est envoye au declencheur non privilegie.
- **Raison du verdict** : Le mecanisme produit au pire un gel des settleDeposit/settleRedeem ou, a taux plus faible, une dilution au profit des destinataires de frais configures. Un acteur non privilegie ne controle ni feeReceiver ni protocolFeeReceiver et ne recoit rien du revert ni des parts mintées; il n'y a donc pas d'extraction a son profit par ce chemin.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_002/valid_findings/finding_5.json`

#### T6 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : nul pour acteur non privilegie (chemin onlyOwner)
- **Résumé** : FeeManager.updateRates can be called again while a rate change is still in its cooldown; the second call copies the never-applied pending rates into oldRates, so feeRates() returns them immediately (1 second after proposal) instead of after the promised cooldown, letting the owner apply the maximum management/performance rates with no notice window and charge them retroactively over the entire elapsed fee period.
- **Fait** : src/v0.5.0/FeeManager.sol:111 `function updateRates(...) external onlyOwner` — le mecanisme exige l'appel direct du owner ; owner() on-chain (Q4) @0x8092ca384d44260ea4feaf7457b629b8dc6f88f0 = 0xc6835323372a4393b90bcc227c58e82d45ce4b7d (adresse privilegiee, aucun contournement cite).
- **Raison du verdict** : Tout le chemin d'exploitation repose sur deux appels a FeeManager.updateRates, fonction protegee par onlyOwner. Un acteur non privilegie ne peut ni declencher ces appels ni provoquer l'ecrasement de oldRates : seul le owner (0xc683...) controle ce role. Le finding decrit un abus de pouvoir du manager (priviliegié) et non un vecteur accessible a un tiers, donc impossible SUR LE LIVE pour un non-privilegie.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_002/valid_findings/finding_6.json`

#### T7 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 USD (aucun gain attaquant ; DoS uniquement)
- **Résumé** : FeeManager.__FeeManager_init never assigns lastFeeTime, so the first _takeFees runs the management-fee division against timeElapsed = block.timestamp (~1.7e9 s) and computes ~54x totalAssets in management fees; with a 1000 BPS management rate the '(_totalAssets + 1 - managementFees)' term underflows and every settlement reverts, leaving totalAssetsExpiration at 0 so the sync deposit path (isTotalAssetsValid) and all settlement/closing entrypoints are permanently unusable.
- **Fait** : Le mécanisme décrit aboutit uniquement à un revert de FeeManager._calculateFees (src/v0.5.0/FeeManager.sol:176) lorsque managementFees dépasse totalAssets, donc à un DoS sans mint ni transfert au profit de l'attaquant. Les appels capables de déclencher la première valuation/settlement sont privilégiés: Vault.updateNewTotalAssets est onlyValuationManager, tandis que settleDeposit/settleRedeem/close sont onlySafe (ex. Vault.sol:378 et Vault.sol:428). Le chemin public syncDeposit (Vault.sol:200) ne fait que revertre OnlyAsyncDepositAllowed.
- **Raison du verdict** : Même si le défaut de lastFeeTime existe sur le déploiement, son effet est un gel/DoS permanent et non une extraction de valeur. Un acteur non privilégié ne peut ni proposer la NAV ni lancer le settlement, et le seul chemin public concerné revert sans mouvement de fonds. Aucun gain réel supérieur au dust n'est donc possible par ce mécanisme.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_002/valid_findings/finding_7.json`

#### T8 — Medium — KILL
- **Cycle** : cycle_002 — **copies** : 1 — **gain** : 0 (aucun gain non-privilegie ; necessite le role owner)
- **Résumé** : FeeManager.updateRates overwrites oldRates with the currently-pending rates, so a second updateRates call inside an ongoing cooldown makes the intermediate not-yet-effective (higher) management/performance rate live immediately through feeRates(), bypassing the cooldown protection and discarding the originally active rate.
- **Fait** : FeeManager.sol:111 updateRates(...) external onlyOwner ; panel Q4 owner() = 0xc6835323372a4393b90bcc227c58e82d45ce4b7d (non-zero, deja defini)
- **Raison du verdict** : Le mecanisme (double appel updateRates avec un deuxieme appel pendant le cooldown) est protege par `onlyOwner` et exige que le proprietaire du protocole appelle updateRates deux fois : un acteur non privilegie ne peut ni declencher ni provoquer ces appels, aucun contournement de role n'est decrit. De plus le gain eventuel (mint de parts de frais) revient au manager/protocole (feeReceiver), pas a l'appelant. Le chemin est donc impossible pour un non-privilegie sur le live.
- **Fichier** : `/home/f/bb-work/knowdit/scan-detrade/cycle_002/valid_findings/finding_8.json`


## 4. Cibles sans résultat complet

- **almanak** : 2 cycles terminés (cycle_001: 4 specs, cycle_002: point fixe) mais **0 valid_finding**. Rien à trier. Le log indique `reached fixed point — exiting` à 23:59:35 UTC.
- **forest-road-vault** : **aucun cycle terminé** — le scan a été interrompu par les OOM/reboots (relancé à 01:58 puis coupé à 02:13). Aucun valid_finding produit. À relancer en mode sûr.
- **rollx** : seul `cycle_001` a été complété (6 fichiers valid_findings → 3 findings triés : 2 KILL, 1 UNSURE). `cycle_002` jamais atteint (OOM à 01:02, relances tuées à leur tour).


## 5. Statistiques brutes des cycles (reflect/fuzz)

| Cible | Cycle | valid_findings | reflect.valid_finding | sev High/Med/Low | fuzz.violated |
|---|---|---:|---:|---|---:|
| almanak | cycle_001 | 0 | 0 | 0/0/0 | 4 |
| almanak | cycle_002 | 0 | 0 | 0/0/0 | 0 |
| sera | cycle_001 | 4 | 4 | 0/4/0 | 4 |
| sera | cycle_002 | 4 | 0 | 0/0/0 | 0 |
| rollx | cycle_001 | 3 | 3 | 0/3/0 | 4 |
| vaultedge | cycle_001 | 3 | 3 | 0/2/1 | 4 |
| vaultedge | cycle_002 | 5 | 2 | 0/1/1 | 4 |
| moneyfi-v1 | cycle_001 | 4 | 4 | 2/2/0 | 4 |
| moneyfi-v1 | cycle_002 | 8 | 4 | 0/2/2 | 4 |
| frgmnt | cycle_001 | 4 | 4 | 0/4/0 | 4 |
| frgmnt | cycle_002 | 7 | 3 | 0/3/0 | 4 |
| clovis | cycle_001 | 1 | 1 | 0/0/1 | 4 |
| clovis | cycle_002 | 5 | 4 | 0/2/2 | 4 |
| bitty-vaults | cycle_001 | 4 | 4 | 2/2/0 | 4 |
| bitty-vaults | cycle_002 | 6 | 2 | 2/0/0 | 4 |
| detrade | cycle_001 | 4 | 4 | 0/4/0 | 4 |
| detrade | cycle_002 | 8 | 4 | 0/4/0 | 4 |
