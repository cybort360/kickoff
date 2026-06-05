# CLAUDE.md — KickOff Protocol

This file is your single source of truth before writing any code. Read it fully before touching a single file.

---

## What We Are Building

KickOff is an onchain World Cup trading protocol on Base. 48 national team ERC-20 tokens trade on individual bonding curves. Match results trigger automatic buybacks and liquidity extractions. The champion team's token holders split a grand prize pool.

**Hard deadline: June 11, 2026.** Every decision you make must serve that deadline. Do not over-engineer. Do not gold-plate. Ship a correct, secure v1.

Full context is in `ARCHITECTURE.md`. Read it before writing contracts.

---

## Tech Stack — Exact Versions

**Contracts**
- Solidity: `^0.8.24`
- Foundry (latest stable)
- OpenZeppelin Contracts: `v5.x` (install via `forge install OpenZeppelin/openzeppelin-contracts`)
- No other contract dependencies unless explicitly approved

**Frontend**
- Node: `>=20`
- Next.js: `14.x` (App Router only — no Pages Router)
- React: `18.x`
- wagmi: `v2.x`
- viem: `v2.x`
- RainbowKit: `v2.x`
- Tailwind CSS: `v3.x`
- TypeScript: strict mode, no `any`

---

## Project Initialization

Before writing code, run these in order:

```bash
# 1. Create project root
mkdir kickoff && cd kickoff

# 2. Initialize Foundry
forge init --no-git
forge install OpenZeppelin/openzeppelin-contracts

# 3. Configure foundry.toml
# See foundry.toml section below

# 4. Initialize frontend
mkdir frontend && cd frontend
npx create-next-app@14 . --typescript --tailwind --app --no-src-dir
npm install wagmi viem @rainbow-me/rainbowkit @tanstack/react-query
cd ..

# 5. Set up environment
cp .env.example .env
# Fill in all values before running any scripts
```

**foundry.toml (required configuration):**
```toml
[profile.default]
src = "contracts"
out = "out"
libs = ["lib"]
solc = "0.8.24"
optimizer = true
optimizer_runs = 200
via_ir = false

[profile.default.fuzz]
runs = 1000

[profile.default.invariant]
runs = 500
depth = 100

[rpc_endpoints]
base = "${BASE_RPC_URL}"
base_sepolia = "${BASE_SEPOLIA_RPC_URL}"

[etherscan]
base = { key = "${BASESCAN_API_KEY}", url = "https://api.basescan.org/api" }
```

---

## Contract Code Standards

### Solidity Style

Every contract file must follow this structure, in order:

```solidity
// SPDX-License-Identifier: MIT
pragma solidity ^0.8.24;

// 1. OpenZeppelin imports (alphabetical)
// 2. Local interface imports (alphabetical)
// 3. Local library imports

contract ContractName is Dependencies {
    // 1. Custom errors
    // 2. Events
    // 3. Constants
    // 4. Immutables
    // 5. State variables
    // 6. Constructor
    // 7. External functions
    // 8. Public functions
    // 9. Internal functions
    // 10. Private functions
    // 11. View/pure functions (at the bottom)
}
```

### NatSpec — Required on Everything

Every `external` and `public` function must have NatSpec. No exceptions.

```solidity
/// @notice Buys team tokens with ETH along the bonding curve.
/// @dev Reverts if ETH sent is insufficient or slippage exceeded.
/// @param minTokensOut Minimum tokens to receive. Reverts if output is less.
/// @return tokensOut Actual number of tokens minted to the caller.
function buy(uint256 minTokensOut) external payable returns (uint256 tokensOut) {
```

State variables and events need at least a `@notice` tag.

### Custom Errors — Always, No Require Strings

Never use `require(condition, "string message")`. Always use custom errors. They are cheaper and more informative.

```solidity
// WRONG
require(msg.value > 0, "Must send ETH");

// CORRECT
error InsufficientETH(uint256 sent, uint256 required);
if (msg.value == 0) revert InsufficientETH(msg.value, minRequired);
```

Define all custom errors at the top of the contract before events.

### No Magic Numbers

Never hardcode a raw number in logic. Every constant needs a name.

```solidity
// WRONG
uint256 fee = amount * 150 / 10000;

// CORRECT
uint256 public constant TOTAL_FEE_BPS = 150;        // 1.5%
uint256 public constant PROTOCOL_FEE_BPS = 100;     // 1.0%
uint256 public constant PRIZE_FEE_BPS = 50;          // 0.5%
uint256 public constant BPS_DENOMINATOR = 10_000;

uint256 protocolFee = (amount * PROTOCOL_FEE_BPS) / BPS_DENOMINATOR;
```

### Integer Math Rules

- All arithmetic is in wei (uint256). Never divide before multiplying.
- Multiply first, divide last to preserve precision.
- Use `mulDiv` pattern for intermediate calculations that could overflow.
- Document the expected range of every variable that does arithmetic.

```solidity
// WRONG — division truncates before multiplication
uint256 fee = (amount / 10000) * 150;

// CORRECT
uint256 fee = (amount * 150) / 10000;
```

### Access Control

- Never use raw `msg.sender == owner` checks in function bodies.
- Use OpenZeppelin `Ownable` for owner-only functions.
- Define a specific `onlyController` modifier for TournamentController access.
- Every privileged function must have a modifier. Never inline the check.

```solidity
modifier onlyController() {
    if (msg.sender != controller) revert Unauthorized(msg.sender);
    _;
}
```

### Reentrancy

- Import and inherit `ReentrancyGuard` from OpenZeppelin on every contract that sends ETH.
- Apply `nonReentrant` to every `external` function that transfers ETH.
- Follow checks-effects-interactions strictly: update all state before any external call.

```solidity
function sell(uint256 tokenAmount, uint256 minEthOut) external nonReentrant {
    // 1. CHECKS
    if (tokenAmount == 0) revert ZeroAmount();
    uint256 proceeds = getSellPrice(tokenAmount);
    if (proceeds < minEthOut) revert SlippageExceeded(proceeds, minEthOut);

    // 2. EFFECTS
    totalSupply -= tokenAmount;
    // update all state here

    // 3. INTERACTIONS
    token.burn(msg.sender, tokenAmount);
    (bool ok,) = msg.sender.call{value: netProceeds}("");
    if (!ok) revert ETHTransferFailed();
}
```

### ETH Transfer

Never use `.transfer()` or `.send()`. Always use `.call{value: amount}("")`.

```solidity
// WRONG
payable(recipient).transfer(amount);

// CORRECT
(bool ok,) = recipient.call{value: amount}("");
if (!ok) revert ETHTransferFailed();
```

---

## Testing Standards

### Coverage Requirements

Before deployment, every contract must meet these minimums:

| Contract | Line Coverage | Branch Coverage |
|---|---|---|
| BondingCurve.sol | 100% | 100% |
| TeamToken.sol | 100% | 100% |
| TournamentController.sol | 100% | 95% |
| PrizePool.sol | 100% | 100% |
| CurveLib.sol | 100% | 100% |

Run coverage: `forge coverage --report lcov`

### What to Test

Every test file must cover:

**Happy paths** — the function works correctly under normal conditions.

**Revert paths** — every `revert` and `require` in the function is hit by at least one test. Name these tests `test_RevertIf_*`.

**Edge cases** — zero values, max values, single token, single wei.

**Access control** — every privileged function is called by an unauthorized address and reverts correctly. Name these `test_RevertIf_Unauthorized_*`.

**Events** — every emitted event is checked with `vm.expectEmit`.

**Example structure:**
```solidity
contract BondingCurveTest is Test {
    // ── Happy path ──────────────────────────────
    function test_Buy_MintsCorrectAmount() public {}
    function test_Sell_ReturnsCorrectETH() public {}
    function test_Fee_RoutedCorrectly() public {}

    // ── Reverts ─────────────────────────────────
    function test_RevertIf_Buy_InsufficientETH() public {}
    function test_RevertIf_Sell_SlippageExceeded() public {}
    function test_RevertIf_Sell_InsufficientBalance() public {}

    // ── Access control ───────────────────────────
    function test_RevertIf_Unauthorized_ExecuteBuyback() public {}
    function test_RevertIf_Unauthorized_ExtractLiquidity() public {}

    // ── Edge cases ───────────────────────────────
    function test_Buy_SingleWei() public {}
    function test_Sell_EntireSupply() public {}
}
```

### Invariant Tests

`CurveInvariant.t.sol` must prove: **at all times, the ETH held by a BondingCurve equals the mathematical area under the bonding curve for the current token supply (minus fees sent out).**

This is the most important invariant. If this breaks, users cannot sell.

### Integration Test

`FullTournament.t.sol` must simulate:
- 48 teams registered
- Group stage (6 rounds of matches, including draws)
- Round of 32 through to the final
- Champion set and prize distributed
- Multiple users claiming their prize share

Run all tests: `forge test -vvv`

---

## Error Handling

### Contract Layer

- Every external call that can fail must check the return value.
- Every ETH transfer must check `ok`.
- Every error must tell the caller exactly what went wrong and what values caused the failure.
- Never silently swallow errors.

```solidity
// WRONG
(bool ok,) = recipient.call{value: amount}("");
// not checking ok

// CORRECT
(bool ok,) = recipient.call{value: amount}("");
if (!ok) revert ETHTransferFailed(recipient, amount);
```

### Frontend Layer

Every wagmi hook call that writes to the chain must handle three states explicitly:

1. **Pending** — transaction is being signed/submitted. Show a loading state. Disable the button.
2. **Success** — transaction confirmed. Update UI, show confirmation.
3. **Error** — transaction failed or rejected. Show a human-readable error message. Log the raw error to console.

Never let an error state result in a silent UI freeze. The user must always know what happened.

```typescript
const { writeContract, isPending, isSuccess, error } = useWriteContract();

// Handle all three states in the component
if (isPending) return <Button disabled>Confirming...</Button>;
if (error) return <ErrorMessage message={parseContractError(error)} />;
```

Write a `parseContractError(error)` utility in `lib/errors.ts` that maps known custom error signatures to human-readable strings.

---

## Build and Deploy Process

### Before Every Deployment (Testnet or Mainnet)

Run this checklist in order. Do not skip steps.

```bash
# 1. All tests pass
forge test

# 2. Coverage meets minimums
forge coverage

# 3. No compiler warnings
forge build 2>&1 | grep -i warning
# Output must be empty

# 4. Gas snapshot taken (for awareness)
forge snapshot

# 5. Static analysis (if slither is installed)
slither contracts/ --exclude-dependencies
```

### Testnet Deployment (Base Sepolia)

```bash
forge script script/Deploy.s.sol \
  --rpc-url base_sepolia \
  --private-key $PRIVATE_KEY \
  --broadcast \
  --verify \
  -vvvv
```

After deploying to testnet:
- Verify all 48 tokens and curves are registered on the controller
- Run `RegisterTeams.s.sol` to confirm all teams are in the system
- Test a buy and sell on at least 3 different curves
- Test `submitResult` on the controller
- Test `eliminateTeam` and confirm prize pool receives ETH
- Test `claim` on PrizePool

Only move to mainnet after all of the above pass on testnet.

### Mainnet Deployment

```bash
forge script script/Deploy.s.sol \
  --rpc-url base \
  --private-key $PRIVATE_KEY \
  --broadcast \
  --verify \
  -vvvv
```

After mainnet deploy:
- Immediately transfer TournamentController ownership to the Safe multisig
- Verify the transfer was successful before announcing anything
- Verify all contracts on BaseScan
- Do NOT announce or share the frontend URL until all contracts are verified

---

## Frontend Standards

### TypeScript

- `strict: true` in tsconfig.json. No exceptions.
- No `any`. If you don't know the type, figure it out or use `unknown` and narrow it.
- All contract ABIs typed via wagmi's `useReadContract` / `useWriteContract` with explicit ABI types.

### Component Rules

- Every component that fetches onchain data must handle loading and error states.
- No `console.log` in production code. Use a logger utility if needed.
- All prices and ETH amounts displayed to users must be formatted via `viem`'s `formatEther` — never raw wei.
- All token amounts displayed must account for decimals (18 for ERC-20).

### Wallet Connection

- Support MetaMask and Coinbase Wallet at minimum.
- If no wallet is connected, show a connect prompt instead of crashing.
- If the user is on the wrong network, show a "Switch to Base" button — do not throw an unhandled error.

```typescript
// Always check chain before writing
const { chain } = useAccount();
if (chain?.id !== base.id) {
    return <SwitchNetworkButton />;
}
```

### Price Display

Never show a raw bonding curve price without also showing the price impact for the user's specific trade size. Users must know their impact before they confirm.

---

## What Claude Must NOT Do

**Do not use upgradeable proxy patterns.** The added complexity is not worth it for a 7-day build. If the oracle needs upgrading, deploy a new contract and update the controller's reference.

**Do not use `SafeMath`.** Solidity 0.8.x has built-in overflow protection. `SafeMath` is obsolete and adds noise.

**Do not use `.transfer()` or `.send()`.** Gas stipend issues. Always use `.call{}`.

**Do not write a frontend before all contracts are tested.** Contracts first, always.

**Do not deploy to mainnet without testnet validation.** No exceptions, even under deadline pressure.

**Do not store match results off-chain.** All results must be recorded onchain via events. The contract is the source of truth.

**Do not create admin functions that can withdraw user funds arbitrarily.** The protocol treasury only receives the fee portion it is entitled to. No function should allow draining user liquidity outside of the match result logic.

**Do not hardcode addresses in contracts.** Pass all addresses via constructor. This makes testing clean and deployment flexible.

**Do not skip NatSpec to save time.** It takes 2 minutes per function and prevents misunderstandings that cost hours.

**Do not write monolithic contracts.** If a contract is over 300 lines, it probably has too many responsibilities. Split it.

**Do not assume ETH transfers succeed.** Always check the return value.

---

## Git Discipline

Commit after every working unit of work. A working unit means: code compiles, relevant tests pass.

Commit message format:
```
feat(curve): implement linear bonding curve buy/sell
test(curve): add full coverage for buy, sell, and fee routing
fix(controller): revert if team already eliminated
deploy(sepolia): initial deployment of all 48 curves
```

Never commit `.env`. It is in `.gitignore` already — verify this before the first commit.

---

## Definition of Done

A feature is not done until:

- [ ] Code compiles with zero warnings
- [ ] All tests pass (`forge test`)
- [ ] Coverage meets the minimums above
- [ ] NatSpec is complete on all public/external functions
- [ ] Custom errors used (no require strings)
- [ ] Checks-effects-interactions pattern followed
- [ ] ETH transfers checked
- [ ] Tested on Base Sepolia
- [ ] Contracts verified on BaseScan

If any item is unchecked, the feature is not done.
