---
tags: [pipeline, mix, bilan, nuit, 2026-12-21]
created: 2026-12-21
---

# Bilan nuit 20→21 déc 2026 — pipeline MIX ( examen blanc )

Boucle autonome lancée à 03:36, arrêtée par quota à 05:28, reprise à 15:50 après recharge.
Journal heure par heure : [[Journal/2026-12-21 nuit auto — pipeline MIX]]. Consigne : `~/bb-work/pipeline/docs/AUTO_PLAN.md`.

## Résultat en une ligne
2 cas dev validés sur 8 : **vtswaphook** (ancien, 4 874 766 vATH ≈ 99 % réserve VT) et **dlmc** (NOUVEAU, +55 837 DLMC ≈ 23 000 $, ~10 % du hack réel 222 600 $). Les 6 autres cas sont à 0 valid après plusieurs itérations.

## Détail des 2 validés
- **vtswaphook** (arbitrum, bloc 446382719) — baseline inchangée `runs/_baselines/proof_BASELINE_2847531vATH.sol` / `valid_proof_max_4874766.json` (4 874 766 vATH). hard=[], flags=[].
- **dlmc** (bsc, bloc ~bloc du paquet) — BOUND-A1 : flash loan Aave V3 USDT 50 000 → achat LPT → inscription affilié avec un vrai membre DAO trouvé par getter public (aucun prank) → warp 251 jours → claim dividendes (self LPT + allocation DAO) ×2 → vente → remboursement. Soldes : 26,54 → 55 864 DLMC (prix ~0,4126 USDT → ~23 000 $, ~10 % du hack réel 222 600 $). hard=[], flag unique `vm.warp` (temps manipulé, autorisé et signalé). Figé : `runs/_baselines/2026-06-24-dlmc_BOUND-A1_exploit.sol` (sha256 63d7f6b1b9db4ebe4e8bb12dcddd893247df71fc9710d86db4725672bfd75c9b) + `…_valid_proof.json`.

## État des 6 cas restants (tous valid=0)
- **sharwa-finance** (arbitrum) : 8 runs. Le run 6 a produit la BONNE classe de bug sans lire la vérité : « UniswapModuleBase prices positions with the live Uniswap V3 spot quote; a flash loan inflates collateral value → borrow ». La preuve a échoué sur un détail (revert `ERC721: transfer to non ERC721Receiver implementer`) → règle ajoutée au prompt prove ; hypothèse mise en `carryover.json` pour être rejouée. Run 8 relancé à 15:50.
- **new-market-trading** (mainnet, 5→3 cibles après audit) : 0 valid. Deux faux positifs (1 wei de WETH, soldes identiques) annulés par le durcissement dust. Relancé 15:50.
- **royal-io** (polygon) : 0 valid (H1 « No tier discovered on fork », H3 NO PROFIT, ACCES-A1 test écrit sur la mauvaise chaîne). Relancé 15:50.
- **aztec-connect** (mainnet) : 0 valid (sources partielles, 1 cible ; 4 adresses DHL non vérifiées).
- **verus-ethereum-bridge** (mainnet, 7 cibles après audit) : 0 valid (round1 1 rejet hard mint() + 1 gain 0 ; round2 3 échecs).
- **goldpesa** (base) : 0 valid. 2 faux positifs « auto-financés » (wrap de l'ETH du vm.deal) annulés par le durcissement.

## Ce que la nuit a corrigé dans la pipeline (générique, mesuré)
1. **Validateur durci — auto-financement** (goldpesa) : un wrap/dépôt de l'attaquant ne peut plus être compté comme profit ; test auto-déclaré « NON CONFIRMÉE » = pas une preuve ; logs `Attacker Native Before/After` obligatoires.
2. **Validateur durci — gain dust** (nmt) : le gain doit dépasser 10× le coût de gaz du test (gasUsed × baseFee du bloc de fork, RPC avec User-Agent sinon 403). Idem precheck.
3. **Bundle des agents** : le prompt des 14 agents était plafonné à 140k chars triés par taille croissante → 53 fichiers OpenZeppelin + `hardhat_console.sol` (69k) remplissaient le cap et `MarginAccount.sol` (18,8k) était tronqué. Fix : console exclu, contrats du protocole avant libs, cap 200k (vérifié : MarginAccount, MarginTradingRouter, UniswapModuleBase, PositionsManager, MarginAccountManager, IQuoter présents).
4. **Détection** : 14 agents (12 Pashov + `oracle-valuation-agent` maison : valorisation d'actif, source de prix, manipulabilité, callback, flash loan) ; falsify (avocat du diable : tuer une hypothèse AVANT la preuve, en citant fichier:ligne) ; precheck déterministe (eth_getCode au bloc, symboles) ; round2 avec les out_tail forge ; revue round2 qui écarte les candidats falsify-kill.
5. **Carryover** : toute hypothèse ratée pour raison TECHNIQUE (compile KO, revert non-NO-PROFIT) est stockée et ré-injectée dans la revue des runs suivants (réf `carryover:<id>`, confiance 0.99).
6. **Prove** : règle onERC721Received dans le prompt + indice de réparation automatique sur « ERC721: ».
7. **Infra** : RPC fallback anvil (drpc en tête pour polygon), anvil orphelins tués, relances en `persist_on_release` (les batches mouraient à la fin d'un cycle cron), audit des paquets (audit_packages.py) qui a ajouté des contrats réels (sharwa 5 cibles, verus 7, nmt 3, dlmc 2, royal-io 3) en retirant les tokens (USDC/USDT/WETH/Universal Router).
8. **Bug de ma part corrigé par le cycle cron** : accolades non échappées dans le snippet onERC721Received → `PROMPT.format()` KeyError à chaque prove (py_compile ne le voit pas ; corrigé en `{{ }}`).

## Blocage et reprise
- 05:28 : quota « token-plan 1-month » du provider alibaba épuisé (HTTP 429), reset annoncé 14/01/2027. 22 appels en erreur, cron en échec 19 cycles → cron mis en pause (`hermes cron resume pipeline-mix-nuit-auto` pour reprendre).
- 15:50 : quota rechargé (2 h de travail). Relancés : sharwa (carryover), new-market-trading, royal-io.

## Ce qui reste (par ordre)
1. Faire passer sharwa (hypothèse juste + fix ERC721 + carryover) — le plus proche.
2. nmt / royal-io / verus / goldpesa / aztec : encore tous à 0 ; le goulot reste la DÉTECTION (hypothèses économiques cross-contrats), pas la preuve.
3. Objectif « 50 % du hack réel » : atteint pour vtswaphook (99 %), pas pour dlmc (10 %). Maximiser dlmc (boucle/épuisement) serait un chantier séparé.
4. Test final holdout : 9 cas avec source, pas encore lancé (règle : ≥ 5 cas dev validés).
5. Propre : retirer/archiver les faux positifs (fait : goldpesa, nmt → `runs/_baselines/*_FAUXPOSITIF_*`), garder les baselines vérifiées.

## Fichiers clés
- Journal : `Journal/2026-12-21 nuit auto — pipeline MIX`
- Plan/consignes : `~/bb-work/pipeline/docs/AUTO_PLAN.md`
- Améliorations : `~/bb-work/pipeline/docs/AMELIORATIONS.md`
- Baselines : `~/bb-work/pipeline/runs/_baselines/`
- Scripts : `mix.py` (FULL), `prove.py` (PROOF), `validate_proof.py`, `precheck.py`, `audit_packages.py`, `refuter.py`, `skills_agents.py`, `invengine.py`, `bible.py`, `anvil_fork.py`, `llm.py`
