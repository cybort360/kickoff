# KickOff — System Architecture

**Version:** 1.0  
**Date:** June 4, 2026  
**Network:** Base Mainnet (Chain ID: 8453)

---

## Overview

KickOff is an onchain trading protocol on Base where users buy and sell national team tokens (ERC-20) that are priced along a bonding curve. Match results trigger automatic contract-level consequences — winning teams receive a buyback, losing teams lose liquidity, eliminated teams go near-zero. The champion team's token holders split a grand prize pool at the end of the tournament.

---

## System Components

```
┌─────────────────────────────────────────────────────────┐
│                        Frontend                          │
│           Next.js 14 (App Router) + Tailwind             │
│           wagmi v2 + viem + RainbowKit                   │
└─────────────────────┬───────────────────────────────────┘
                      │ JSON-RPC / eth_call
┌─────────────────────▼───────────────────────────────────┐
│                     Base Mainnet                         │
│                                                          │
│  ┌──────────────────────────────────────────────────┐   │
│  │              TournamentController                 │   │
│  │  - Owns match result submission                  │   │
│  │  - Triggers buybacks and liquidity extraction    │   │
│  │  - Tracks team status (active / eliminated)      │   │
│  │  - Sets champion and triggers prize distribution │   │
│  └──────┬──────────────────────┬────────────────────┘   │
│         │                      │                         │
│  ┌──────▼──────┐      ┌────────▼────────┐               │
│  │ BondingCurve│      │   PrizePool     │               │
│  │  (per team) │      │  (shared)       │               │
│  │ - Buy/Sell  │      │ - Accumulates   │               │
│  │ - Fee split │      │   0.5% of fees  │               │
│  │ - Price calc│      │ - Distributes   │               │
│  └──────┬──────┘      │   to champion   │               │
│         │             │   holders       │               │
│  ┌──────▼──────┐      └─────────────────┘               │
│  │  TeamToken  │                                         │
│  │  (ERC-20)   │                                         │
│  │ - Mintable  │                                         │
│  │ - Burnable  │                                         │
│  │ - 48 total  │                                         │
│  └─────────────┘                                         │
└─────────────────────────────────────────────────────────┘
                      │
           ┌──────────▼──────────┐
           │   Admin Multisig    │
           │   (Safe, 2-of-3)    │
           │  Submits results    │
           └─────────────────────┘
```

---

## Smart Contracts

### 1. `TeamToken.sol`

Minimal ERC-20. No logic beyond minting and burning. Access-controlled so only its paired BondingCurve can mint or burn.

**Key properties:**
- Standard ERC-20 (OpenZeppelin)
- `mint(address to, uint256 amount)` — only callable by paired BondingCurve
- `burn(address from, uint256 amount)` — only callable by paired BondingCurve
- Immutable: name, symbol, paired curve address set at deploy time, never changeable
- No transfer restrictions — tokens are freely tradeable

**What it does NOT do:**
- No fee on transfer
- No blacklist
- No pause mechanism (would undermine trust)

---

### 2. `BondingCurve.sol`

One deployed per team. Holds all ETH for that team. Handles buy and sell. Calculates price using a linear bonding curve formula.

**Bonding curve formula (linear):**

```
price_per_token = BASE_PRICE + (SLOPE * current_supply)

cost_to_buy(n) = BASE_PRICE * n + SLOPE * (current_supply * n + n² / 2)

proceeds_from_sell(n) = BASE_PRICE * n + SLOPE * ((current_supply * n) - n² / 2)
```

Where:
- `BASE_PRICE` = 0.0001 ETH (starting floor price)
- `SLOPE` = 0.000000001 ETH per token (gradual price increase)
- All arithmetic in wei, using fixed-point integer math (no floats)

**Fee routing (on every buy and sell):**
- 1.0% → `protocolTreasury` (deployer/Safe wallet)
- 0.5% → `PrizePool` contract

**Key functions:**
- `buy(uint256 minTokensOut)` — payable, slippage-protected
- `sell(uint256 tokenAmount, uint256 minEthOut)` — slippage-protected
- `getBuyPrice(uint256 tokenAmount)` — view, returns ETH cost
- `getSellPrice(uint256 tokenAmount)` — view, returns ETH proceeds
- `executeBuyback(uint256 ethAmount)` — only callable by TournamentController
- `extractLiquidity(uint256 bps)` — only callable by TournamentController, takes basis points of ETH reserve
- `currentPrice()` — view, returns spot price

**Security:**
- Reentrancy guard on `buy` and `sell`
- Slippage protection on all trades (`minTokensOut` / `minEthOut`)
- `onlyController` modifier on `executeBuyback` and `extractLiquidity`

---

### 3. `TournamentController.sol`

The admin brain of the protocol. Controlled by the Safe multisig. Submits match results and triggers the consequences on each BondingCurve.

**State it tracks:**
```solidity
enum TeamStatus { Active, Eliminated }

struct Team {
    address curveAddress;
    TeamStatus status;
    uint8 wins;
    uint8 losses;
    uint8 draws;
}

mapping(bytes3 => Team) public teams; // e.g., bytes3("BRA") => Team
address public champion;
bool public tournamentEnded;
```

**Key functions:**
- `registerTeam(bytes3 ticker, address curve)` — owner only, called at setup
- `submitResult(bytes3 winner, bytes3 loser, bool isDraw)` — multisig only
  - If not draw: calls `curve.executeBuyback()` for winner, `curve.extractLiquidity(500)` (5%) for loser
  - If draw: no buyback, no extraction
- `eliminateTeam(bytes3 ticker)` — multisig only, called when team is knocked out
  - Calls `curve.extractLiquidity(10000)` (100% — drains the curve)
  - Sends extracted ETH to PrizePool
- `setChampion(bytes3 ticker)` — multisig only, called after final
  - Sets `champion`, calls `PrizePool.setChampion(championCurveAddress)`
- `endTournament()` — multisig only, triggers final prize distribution

**Access control:**
- `onlyOwner` — the Safe multisig address set at deploy
- No other addresses have any admin rights

---

### 4. `PrizePool.sol`

Receives 0.5% of every trade across all 48 curves. Accumulates ETH throughout the tournament. Distributes to champion token holders at the end.

**Distribution logic:**

At the moment `setChampion` is called, a snapshot is taken of all champion token holders via an event-based indexing approach (frontend reads Transfer events to reconstruct balances). Distribution is pro-rata by balance.

**Implementation detail — push vs. pull:**

Use a pull pattern (claim-based), not a push pattern (auto-send). Pushing to thousands of wallets in one transaction will hit gas limits and can fail.

```solidity
// Users call this after champion is set
function claim() external {
    require(champion != address(0), "No champion set");
    require(!hasClaimed[msg.sender], "Already claimed");
    uint256 balance = IERC20(champion).balanceOf(msg.sender);
    require(balance > 0, "No tokens held");
    uint256 share = (totalPrize * balance) / IERC20(champion).totalSupply();
    hasClaimed[msg.sender] = true;
    (bool ok,) = msg.sender.call{value: share}("");
    require(ok, "Transfer failed");
}
```

**Key functions:**
- `receive()` — accepts ETH from BondingCurves
- `setChampion(address championToken)` — only TournamentController
- `claim()` — any champion token holder, after champion is set
- `totalPrize()` — view, current accumulated ETH
- `claimableAmount(address user)` — view, how much a user can claim

---

## Directory Structure

```
kickoff/
├── contracts/
│   ├── tokens/
│   │   └── TeamToken.sol
│   ├── core/
│   │   ├── BondingCurve.sol
│   │   ├── TournamentController.sol
│   │   └── PrizePool.sol
│   ├── interfaces/
│   │   ├── ITeamToken.sol
│   │   ├── IBondingCurve.sol
│   │   ├── ITournamentController.sol
│   │   └── IPrizePool.sol
│   └── libraries/
│       └── CurveLib.sol          # Pure math: buy/sell price calculations
├── script/
│   ├── Deploy.s.sol              # Deploys all 48 curves + tokens in batch
│   ├── RegisterTeams.s.sol       # Registers all teams in TournamentController
│   └── SubmitResult.s.sol        # Template for admin result submission
├── test/
│   ├── unit/
│   │   ├── BondingCurve.t.sol
│   │   ├── TeamToken.t.sol
│   │   ├── TournamentController.t.sol
│   │   └── PrizePool.t.sol
│   ├── integration/
│   │   ├── FullTournament.t.sol  # Simulates a full 48-team bracket
│   │   └── PrizeDistribution.t.sol
│   └── invariant/
│       └── CurveInvariant.t.sol  # ETH in == ETH out + fees (always)
├── frontend/
│   ├── app/
│   │   ├── layout.tsx
│   │   ├── page.tsx              # Token list / home
│   │   ├── token/[ticker]/
│   │   │   └── page.tsx          # Individual token trade page
│   │   └── leaderboard/
│   │       └── page.tsx
│   ├── components/
│   │   ├── TokenCard.tsx
│   │   ├── BuySellPanel.tsx
│   │   ├── PriceChart.tsx
│   │   ├── TournamentBracket.tsx
│   │   └── WalletButton.tsx
│   ├── hooks/
│   │   ├── useBondingCurve.ts
│   │   ├── useTokenBalance.ts
│   │   └── useTournamentState.ts
│   ├── lib/
│   │   ├── wagmi.ts              # wagmi config
│   │   ├── contracts.ts          # ABI + address constants
│   │   └── curve-math.ts         # Client-side price preview (mirrors Solidity math)
│   └── constants/
│       └── teams.ts              # All 48 teams: ticker, name, flag emoji, curve address
├── .env.example
├── foundry.toml
├── CLAUDE.md
└── ARCHITECTURE.md
```

---

## Data Flow: User Buys $BRA

```
1. User enters ETH amount in BuySellPanel
2. Frontend calls BondingCurve.getBuyPrice(tokenAmount) — view call, no gas
3. Frontend shows expected tokens out and price impact
4. User confirms — wagmi sends tx to BondingCurve.buy(minTokensOut) with ETH value
5. BondingCurve:
   a. Validates ETH sent >= cost + slippage
   b. Calculates fee: 1.5% of ETH
   c. Sends 1.0% to protocolTreasury
   d. Sends 0.5% to PrizePool
   e. Mints tokens to buyer via TeamToken.mint()
   f. Emits Buy(buyer, ethIn, tokensOut, newPrice)
6. Frontend listens for Buy event, updates price display
```

## Data Flow: Match Result Submitted

```
1. Admin (Safe multisig) calls TournamentController.submitResult("BRA", "ARG", false)
2. TournamentController:
   a. Validates both teams are Active
   b. Increments winner's wins, loser's losses
   c. Calls BrazilCurve.executeBuyback(buybackEth) — pulls ETH from resultTreasury
   d. Calls ArgentinaCurve.extractLiquidity(500) — extracts 5% of ETH reserve
   e. Extracted ETH routed to resultTreasury for future buybacks
   f. Emits MatchResult(winner, loser, timestamp)
3. Frontend detects MatchResult event
4. Both token prices update on frontend
5. Crypto Twitter explodes
```

---

## Fee Flow Diagram

```
Every trade (buy or sell):
  Gross ETH
  ├── 98.5% → stays in BondingCurve (backs token value)
  ├── 1.0%  → protocolTreasury (your revenue)
  └── 0.5%  → PrizePool

Post-match (extractLiquidity):
  5% of curve ETH reserve
  └── resultTreasury (used for winner buybacks)

Post-elimination:
  100% of curve ETH reserve
  └── PrizePool (boosts the grand prize)
```

---

## Security Model

| Threat | Mitigation |
|---|---|
| Admin key compromise | Safe multisig (2-of-3). No single key can submit results. |
| Reentrancy on buy/sell | `ReentrancyGuard` on all state-changing curve functions. |
| Price manipulation (sandwich attacks) | Slippage parameters on every trade (`minTokensOut`, `minEthOut`). |
| Integer overflow | Solidity 0.8.x built-in overflow checks. All math reviewed in CurveLib. |
| Incorrect result submission | Results are irreversible once submitted. Double-check before signing. |
| Prize pool claim exploit | Pull pattern with `hasClaimed` mapping. Balance checked at time of claim against champion token. |
| ETH stuck in contract | `receive()` functions on all contracts. No ETH can be permanently locked. |

---

## Environment Variables

```bash
# .env (never commit this)
PRIVATE_KEY=                    # Deployer wallet private key
BASE_RPC_URL=                   # Alchemy Base mainnet RPC
BASE_SEPOLIA_RPC_URL=           # Alchemy Base Sepolia RPC (testnet)
BASESCAN_API_KEY=               # For contract verification
PROTOCOL_TREASURY=              # Address that receives 1% fees
ADMIN_SAFE=                     # Safe multisig address (TournamentController owner)

# Frontend (.env.local)
NEXT_PUBLIC_CHAIN_ID=8453
NEXT_PUBLIC_ALCHEMY_KEY=
NEXT_PUBLIC_TOURNAMENT_CONTROLLER=
NEXT_PUBLIC_PRIZE_POOL=
NEXT_PUBLIC_WALLETCONNECT_PROJECT_ID=
```

---

## Deployment Order

1. Deploy `PrizePool.sol`
2. Deploy `TournamentController.sol` (pass PrizePool address)
3. For each of 48 teams:
   a. Deploy `TeamToken.sol` (pass ticker, name)
   b. Deploy `BondingCurve.sol` (pass token address, treasury address, prize pool address, controller address)
   c. Call `TeamToken.setCurve(curveAddress)` to link them
   d. Call `TournamentController.registerTeam(ticker, curveAddress)`
4. Transfer `TournamentController` ownership to Safe multisig
5. Verify all contracts on BaseScan
6. Deploy frontend to Vercel

All steps 3a–3d should be scripted in `Deploy.s.sol` as a loop — deploying 48 pairs manually is error-prone.

---

## Known Constraints and Trade-offs

**Linear vs. exponential curve:** Linear is chosen for predictability and simple math. Users can calculate their price impact without surprises. The downside is less aggressive price appreciation for early buyers. This is acceptable for v1.

**Admin oracle vs. Chainlink:** Match results are submitted by a Safe multisig in v1. This is a trust assumption — users must trust the admin not to manipulate results. Mitigated by: multisig (not single key), open-source contracts (anyone can verify the result matches the real world), and the ability to upgrade to Chainlink oracle in v2 without changing the token or prize pool contracts.

**Draw handling:** Group stage has many draws. On a draw, no buyback is executed and no liquidity is extracted. Both tokens are unaffected. This is the safest default — it keeps prices stable and avoids perverse incentives.

**Snapshot vs. live balance for prize:** The prize pool uses live balance at time of claim, not a snapshot. This means users who buy the champion token after the final and before claiming are eligible. This is intentional — it creates a trading opportunity around the final result and adds one more reason to trade.
