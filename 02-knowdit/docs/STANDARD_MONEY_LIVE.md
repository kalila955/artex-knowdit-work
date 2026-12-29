# Engagement audit standard — OBJECTIVE: LIVE TAKEABLE MONEY ONLY

This standard is AUTHORITATIVE and supersedes the default scope and severity rubric wherever it speaks.

## What counts as a finding (in scope)
ONLY a path that ends with a **NET PROFIT in dollars for an UNPRIVILEGED attacker on the live state**
at the fork block — callable by anyone (EOA or attacker-deployed contract), and takeable by us if we
wanted to.
- Capital is NOT a constraint: flash loans, own funds, multi-transaction sequences are ALLOWED.
  Never reject a candidate because it "needs capital".
- The gain must be quantified in $ using real on-chain balances of the target at the block.
- The value chain must be COMPLETE: an intermediate credit/share/reserve counts only if the final
  step that turns it into money for the attacker is described or obvious and quantified in $.
- A candidate whose only effect is a code incoherence, accounting drift with no withdrawal path,
  wrong event, missing check with no token flow, or a griefing/DoS is NOT a finding.

## What is OUT OF SCOPE (reject, emit ReviewedOutOfScope or drop)
- Any issue without a net transfer of value to the attacker: DoS, griefing, liveness, missing event,
  admin parameter, typo, gas optimization, cosmetic accounting, self-harm where the attacker loses funds.
- Anything that requires a privileged role (owner/admin/keeper/operator) and has no public bypass.
- Dust: an upper bound below 10x gas (~0.2 $).
- Any state that does not exist at the fork block (hypothetical balances/allowances/positions).
- "Could be a problem if the admin does X" scenarios.

## Severity (re-graded from scratch)
- High: full drain of a liquidity state variable reachable by a normal caller.
- Medium: partial / bounded value loss reachable by a normal caller.
- Low: hard-to-trigger or bounded value loss.
- Informational: real but no / negligible economic impact (not a target).

## Priority
Prefer bugs that are reusable across deployments (shared code, templates, modules): one bug = N protocols.

## PRIVILEGE ESCALATION IS IN SCOPE
An unprivileged attacker who can OBTAIN a privileged role/authority through a bug IS in scope:
access-control bypass, role grant/renounce confusion, unprotected initializer/reinitializer, upgrade
takeover, signature replay, arbitrary call/execute, unauthenticated callback, etc. The test is only:
does the full path end in net $ for the attacker? "Requires a role" is a KILL only when the attacker
has NO way to obtain that role.

## ON-CHAIN EVIDENCE ONLY — NO HARNESS-FABRICATED PRECONDITIONS (PoC theatre = OUT OF SCOPE)
A finding whose "the target holds X" precondition is created by the harness (vm.deal, vm.store, mock,
locally deployed target) and is NOT observed on-chain at the fork block is OUT OF SCOPE.
- Verify on-chain the target's real balance/holdings (ETH, tokens, positions). If it holds 0 or dust
  (< 10x gas ~0.2 $), REJECT: a latent bug in a deployed contract with 0 balance is NOT a finding.
- The harness may deploy/fund only the ATTACKER (attacker capital is unlimited); never fabricate the
  victim's assets.

## PRECONDITION MUST BE TRUE AT THE FORK BLOCK (latent = OUT OF SCOPE)
A path that requires a FUTURE or HYPOTHETICAL state is OUT OF SCOPE today: oracle feed becoming stale
or crashing, a price moving, an admin/owner action, a user depositing later, a governance vote, etc.
The precondition (balances, allowances, oracle freshness, parameters, positions) must hold on-chain at
the fork block. If the path is only reachable once such a state occurs, emit ReviewedOutOfScope
("latent — precondition not true at fork block"). Evidence that the harness had to warp time/mock an
oracle is a strong signal of a latent finding.

## THE VULNERABILITY MUST LIVE IN PROJECT CODE
A path whose exploit mechanism lives in an auxiliary/mock/harness-authored contract (not a real
project contract from the repo) is OUT OF SCOPE. If the "vulnerable" behaviour is implemented in a
contract listed under `auxiliary_contracts` (or invented by the harness), emit ReviewedOutOfScope.
