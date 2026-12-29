// SPDX-License-Identifier: MIT
pragma solidity ^0.8.20;

import {Test, console2} from "forge-std/Test.sol";

/// PoC template — remplace TARGET/BLOCK et la séquence par ton hypothèse.
/// Règles : acteurs NON privilégiés, aucun vm.store, aucun deal d'état,
/// aucun prank d'admin. Le capital vient d'un chemin réel (swap, flash loan, dépôt).
contract ExploitTest is Test {
    uint256 constant BLOCK = 26_672_842;
    address constant TARGET = address(0);
    address constant WETH = 0xC02aaA39b223FE8D0A0e5C4F27eAD9083C756Cc2;
    address attacker = makeAddr("attacker");

    function setUp() public {
        vm.createSelectFork(vm.envString("ETH_RPC_URL"), BLOCK);
        vm.deal(attacker, 1 ether); // gas uniquement
        vm.label(TARGET, "TARGET");
        vm.label(WETH, "WETH");
        vm.label(attacker, "attacker");
    }

    function test_exploit() public {
        uint256 targetBefore = IERC20(WETH).balanceOf(TARGET);
        uint256 attackerBefore = IERC20(WETH).balanceOf(attacker);

        // 1. préparation (capital légitime)
        // 2. attaque
        // 3. assertions

        uint256 targetAfter = IERC20(WETH).balanceOf(TARGET);
        uint256 attackerAfter = IERC20(WETH).balanceOf(attacker);
        console2.log("target loss :", targetBefore - targetAfter);
        console2.log("attacker gain:", attackerAfter - attackerBefore);
        assertLt(targetAfter, targetBefore, "target must lose funds");
    }
}

interface IERC20 {
    function balanceOf(address) external view returns (uint256);
    function transfer(address, uint256) external returns (bool);
    function approve(address, uint256) external returns (bool);
}
