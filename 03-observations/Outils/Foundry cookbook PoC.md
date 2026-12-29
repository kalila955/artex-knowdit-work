---
tags: [foundry, poc, cookbook]
created: 2026-12-20
---

# Foundry cookbook — PoC fork

## Squelette minimal (vérifié sur cette machine)
```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;
import {Test, console2} from "forge-std/Test.sol";

interface IERC20 {
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
}

contract ExploitTest is Test {
    address constant WETH = 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2;
    address constant TARGET = address(0); // à remplir

    function setUp() public {
        vm.createSelectFork(vm.envString("ETH_RPC_URL"), 26_672_842); // ou --fork-block-number
    }

    function test_exploit() public {
        uint256 before = IERC20(WETH).balanceOf(TARGET);
        // 1. préparation : l'attaquant obtient le capital nécessaire par un chemin légitime
        //    (swap, flash loan réel, dépôt)
        // 2. séquence d'attaque
        // 3. assertions chiffrées
        uint256 afterBal = IERC20(WETH).balanceOf(TARGET);
        assertGt(before, afterBal, "target must lose funds");
        console2.log("loss:", before - afterBal);
    }
}
```
Commande : `ETH_RPC_URL=https://ethereum-rpc.publicnode.com forge test --match-test test_exploit -vvvv`

## Cheatcodes autorisés (état réaliste)
| Cheatcode | Usage |
|---|---|
| `vm.createSelectFork(rpc, block)` | geler la chaîne au bloc de référence |
| `vm.prank(addr)` / `vm.startPrank` | **attaque par un compte non privilégié** (pas admin) |
| `vm.deal(addr, x)` | donner de l'ETH à l'attaquant pour le gas (pas pour fabriquer la vuln) |
| `vm.warp(t)` / `vm.roll(b)` | tester des conditions de temps (cooldown, epoch, deadline) |
| `vm.expectRevert` | vérifier un revert |
| `vm.label(addr, "name")` | lisibilité des traces |
| `vm.snapshotState()` / `vm.revertToState()` | comparer plusieurs scénarios |
| `vm.envString("RPC_URL")` | ne pas hardcoder le RPC |

## Cheatcodes INTERDITS dans un PoC (triche)
- `vm.store(...)` : modifier un slot pour créer l'état vulnérable.
- `deal(token, to, amount)` (de forge-std) pour donner des tokens non obtenus par un chemin réel.
- `vm.prank(owner/admin/keeper/trusted)` : l'attaquant n'a pas ce rôle.
- `vm.mockCall` / `vm.mockCallRevert` pour inventer un prix ou un comportement.
- `vm.etch` d'un contrat non déployé pour simuler un état.
> Exception : un `deal` d'ETH pour le **gas** de l'attaquant, ou un flash loan réellement empruntable (Aave/Balancer/Uniswap) — à documenter dans le rapport.

## Utiliser un flash loan réel (pas un deal)
```solidity
// Option 1 : swapper dans le fork avec un pool existant (Uniswap V3 router réel)
// Option 2 : implémenter IFlashLoanSimpleReceiver (Aave V3) et appeler flashLoanSimple
//   - vérifier que la liquidité du pool au bloc de référence suffit
//   - rembourser dans executeOperation
// Option 3 : Balancer V2 vault.flashLoan (frais 0 sur certains pools)
```

## Pattern invariant stateful (Foundry)
```solidity
contract Handler is Test {
    Vault public vault;
    uint256 public ghostDeposited;
    uint256 public ghostWithdrawn;

    function deposit(uint256 amt) external {
        amt = bound(amt, 1, 1e24);
        // setup : deal d'un token de test OU fonds d'un acteur réaliste
        vault.deposit(amt);
        ghostDeposited += amt;
    }
    function withdraw(uint256 amt) external {
        amt = bound(amt, 0, vault.balanceOf(address(this)));
        vault.withdraw(amt);
        ghostWithdrawn += amt;
    }
}

contract InvariantTest is Test {
    function setUp() public { vm.createSelectFork(vm.envString("ETH_RPC_URL"), BLOCK); targetContract(address(handler)); }
    function invariant_noProfit() public view {
        assertLe(ghostWithdrawn, ghostDeposited);
    }
}
```
Config utile (`foundry.toml`) : `[invariant] runs = 256, depth = 64, fail_on_revert = false`; `[fuzz] runs = 10000`.

## Tester un contrat déployé (sans source)
- Récupérer le code : `cast code <addr> --block <n> > out.hex`, puis décompiler (Dedaub / `heimdall` / panoramix) ou utiliser les ABI vérifiées (Etherscan/Sourcify).
- Attacher une interface : `contract Target is IERC20 { ... }` et `Target(addr).balanceOf(...)`.
- Pour appeler une fonction inconnue : `cast call <addr> "balanceOf(address)(uint256)" <who>` ; pour signer dans un test : `address t = addr; ITarget(t).foo()`.
- Vérifier que l'implémentation du proxy correspond au commit audité : lire le slot EIP-1967 (`0x360894...bbc`).

## Minimiser et prouver
```bash
forge test --match-test test_exploit -vvvv          # trace complète
forge test --match-test test_exploit --gas-report   # coûts
forge snapshot                                      # sauvegarde des gas (optionnel)
```
- Garder le test qui échoue sans le bug (assert) et passe avec l'exploit.
- Ajouter un test de « non-attaque » sur un scénario sain pour montrer la condition.
- Pour rejouer une tx réelle : `cast run <txhash> --rpc-url $ETH_RPC_URL` et/ou reproduire dans DeFiHackLabs.

## Erreurs fréquentes en PoC
- Fork au mauvais bloc (l'exploit réel a eu lieu à un bloc précis ; l'état a changé depuis).
- Pool/contrat à une adresse différente selon la chaîne (vérifier chainId).
- Oublier que le test tourne avec `msg.sender` = contrat de test → `vm.prank` pour l'attaquant EoA.
- Oublier `vm.deal` pour le gas.
- RPC public qui rate (timeout) → relancer ou changer de RPC.
- Une assertion trop faible (`assertTrue(true)`) : toujours chiffrer avant/après.
