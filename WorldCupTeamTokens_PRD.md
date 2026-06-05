# PRD: World Cup Team Tokens on Base

**Product Name:** KickOff (working title)  
**Author:** Octane  
**Date:** June 4, 2026  
**Status:** Draft  
**Timeline:** Launch by June 11, 2026 (World Cup kickoff)

---

## Problem Statement

The 2026 FIFA World Cup is the biggest sporting event on the planet — 48 teams, 104 matches, 39 days, and a global audience of billions. Yet there is no way for crypto-native users to hold a financial position that tracks a team's actual tournament performance in real time. Existing prediction markets (Polymarket) let you bet on individual match outcomes, but you cannot hold a position across the entire tournament or trade it freely. Fantasy products exist in web2 but have no onchain composability, no trustless prize distribution, and no secondary market. The result: billions of dollars of potential speculative and nationalistic demand has nowhere to go onchain.

---

## Goals

1. Launch 48 tradeable team tokens on Base before the first match on June 11, 2026.
2. Generate $500K+ in total trading volume during the tournament (earning $5K–$10K in protocol fees).
3. Acquire 2,000+ unique wallet holders within the first week of the tournament.
4. Achieve organic distribution on Crypto Twitter / Farcaster without paid marketing, driven by match results creating price action.
5. Distribute the grand prize pool trustlessly to winning team holders via smart contract by July 20, 2026.

---

## Non-Goals

- **No fiat on-ramp (v1):** Users need to already have USDC or ETH on Base. Adding a fiat ramp adds compliance complexity and weeks of build time.
- **No mobile app:** Web-first only. A native app is out of scope for a 7-day build.
- **No individual player tokens:** Team-level tokens only. Player tokens introduce data complexity and oracle risks.
- **No in-game live odds integration:** This is not a sportsbook. We do not stream live odds or offer traditional bet types.
- **No governance token:** No protocol token in v1. Revenue goes directly to the deployer wallet.

---

## How It Works

### Token Mechanics

- One ERC-20 token is deployed per national team (48 total), e.g., `$BRA`, `$ARG`, `$ENG`, `$NGA`.
- All tokens trade on a bonding curve. The price rises as more tokens are bought and falls as they are sold. No external liquidity pool or seed capital is required from the deployer.
- A 1.5% fee is charged on every buy and sell transaction. This fee goes to the protocol treasury (deployer wallet).

### Match Result Logic

After each match, a result is submitted to the smart contract (via a trusted admin multisig in v1, upgradeable to a Chainlink oracle in v2):

- **Winning team:** The smart contract executes a buyback on the winning team's token using funds from the result treasury (seeded by a portion of trading fees). Price pumps.
- **Losing team:** A portion of the losing team's token liquidity is extracted and moved to the result treasury for redistribution. Price drops.
- **Eliminated team:** When a team is knocked out of the tournament entirely, their token's remaining liquidity is split between the result treasury and the grand prize pool. The token effectively goes to near-zero.

### Grand Prize Pool

- A portion of every trading fee (0.5% of the 1.5% fee) accumulates in the grand prize pool contract throughout the tournament.
- When the final match ends and the champion is determined, the grand prize pool is distributed pro-rata to all holders of the champion's token at the time of the final whistle.
- Distribution is triggered by the contract automatically — no manual action required from the team.

### Buy/Sell Freedom

Users can buy and sell any token at any time throughout the tournament. There is no lockup. This creates continuous trading incentives: users can front-run match results, take profit after a team wins, or exit a position before a difficult fixture. The only irreversible events are the post-match contract executions.

---

## User Stories

### Speculator
- As a crypto trader, I want to buy a team's token before a big match so that I can profit if they win and the buyback pumps the price.
- As a crypto trader, I want to sell a team's token before a difficult fixture so that I can exit before the post-match penalty hits.
- As a crypto trader, I want to see real-time price charts for all 48 tokens so that I can identify entry and exit points.

### Fan / Nationalistic Buyer
- As a Nigerian fan, I want to buy $NGA before the tournament starts so that I can hold a financial stake in my country's performance.
- As a fan, I want to share my token holdings on social media so that I can show my support and bring others into the product.

### Grand Prize Hunter
- As a user, I want to research which team has the best odds and accumulate their token early so that I can hold until the final and claim a share of the grand prize pool.
- As a holder, I want the prize distribution to happen automatically via smart contract so that I do not need to trust the team to pay me out.

### Casual / First-time Web3 User
- As someone new to crypto, I want to connect my wallet in one click so that I am not blocked by complicated setup.
- As a casual user, I want to understand exactly what happens to my tokens after a match result so that I can make informed decisions.

---

## Requirements

### Must-Have (P0)

| Requirement | Acceptance Criteria |
|---|---|
| Token factory contract deploys 48 ERC-20 tokens on Base | All 48 tokens exist on Base mainnet before June 11. Each has a unique ticker and is verifiable on BaseScan. |
| Bonding curve contract handles all buy/sell transactions | Users can buy and sell any token. Price updates correctly along the curve after each transaction. |
| 1.5% protocol fee on every trade | Fee is deducted automatically. Fee wallet receives correct amount on every transaction. |
| Post-match result execution (admin-triggered) | Admin submits result onchain. Contract executes buyback for winner and liquidity reduction for loser within 30 minutes of final whistle. |
| Grand prize pool accumulates throughout tournament | 0.5% of every trade fee routes to prize pool contract. Balance is publicly viewable. |
| Champion token prize distribution | When champion is set, contract distributes prize pool pro-rata to all holders. No manual claiming required. |
| Frontend: token list with live prices | All 48 tokens shown with current price, % change, and market cap. Updates in real time. |
| Frontend: buy/sell interface | User connects wallet, selects token, enters amount, confirms transaction. Clear price impact shown before confirm. |
| Frontend: wallet connect (MetaMask + Coinbase Wallet) | Supports at minimum MetaMask and Coinbase Wallet via wagmi/RainbowKit. |
| Base mainnet deployment | All contracts deployed to Base mainnet, not testnet, before June 11. |

### Nice-to-Have (P1)

| Requirement | Notes |
|---|---|
| Price charts per token (24h, 7d, all-time) | Helps traders make decisions. Can use a lightweight charting library (lightweight-charts). |
| Tournament bracket visualization | Shows which teams are still alive, upcoming fixtures, and each team's token price. |
| Leaderboard of top holders per token | Social layer — shows the biggest believers per team. Encourages competition. |
| Farcaster frames integration | Let users share their holdings as an interactive Farcaster frame. High distribution value in the Base/Farcaster ecosystem. |
| Email/wallet notifications for match results | Notify holders when their team's match result has been processed. |
| Mobile-responsive design | Most users will check on their phone while watching the match. |

### Future Considerations (P2)

| Requirement | Notes |
|---|---|
| Chainlink oracle for match results | Removes admin trust assumption. Design contracts to be upgradeable to this. |
| Player-level tokens | Much more complex data requirements. Season 2 if v1 succeeds. |
| Multi-tournament support | Reuse the factory contract architecture for future tournaments (Champions League, Copa America, etc.). |
| Governance over treasury | If protocol fees grow large, community governance over how fees are used. |

---

## Success Metrics

### Leading Indicators (Days 1–7)

| Metric | Target |
|---|---|
| Unique wallets that have made at least one trade | 500 by June 14 |
| Total trading volume | $50K by end of first matchday (June 12) |
| Protocol fees earned | $750 in first week |
| Organic social mentions (CT + Farcaster) | 50+ posts mentioning the product |

### Lagging Indicators (Full Tournament)

| Metric | Target |
|---|---|
| Total trading volume (June 11 – July 19) | $500K |
| Total protocol fees earned | $7,500 |
| Unique wallets | 2,000+ |
| Grand prize pool size at final | $5,000+ |
| Zero smart contract exploits | 100% — contracts audited or thoroughly tested before launch |

---

## Open Questions

| Question | Owner | Blocking? |
|---|---|---|
| How is the match result submitted in v1 — single admin wallet or multisig? | Engineering | Yes — determines trust model and attack surface |
| What percentage of losing team liquidity is extracted per loss vs. per elimination? | Product | Yes — core to tokenomics balance |
| What happens if a match ends in a draw (group stage)? Does neither token get a buyback? | Product | Yes — group stage has many draws |
| What is the initial token supply and starting price on the bonding curve? | Engineering/Product | Yes — determines accessibility and early speculation dynamics |
| Does the prize pool distribute automatically at the final whistle or require a holder to trigger? | Engineering | No — can decide during build |
| Is there a minimum hold threshold to receive prize pool distribution (prevent dust wallets from claiming)? | Product | No |

---

## Risks

| Risk | Likelihood | Mitigation |
|---|---|---|
| Smart contract exploit / rug perception | Medium | Open-source contracts, verify on BaseScan, consider a quick Sherlock/Code4rena audit or at minimum a trusted friend review |
| Admin key compromise (match result manipulation) | Medium | Use a multisig (Safe) with 2-of-3 signers, even in v1 |
| Low initial liquidity makes early price manipulation easy | High | Set bonding curve parameters so early price impact is capped; add a max buy per wallet in first 24 hours |
| Regulatory risk (gambling classification) | Low-Medium | Tokens are freely tradeable assets, not bets placed against a house. Consult a lawyer if volume grows significantly |
| Team token launches before ours and captures mindshare | Medium | Ship by June 9 (2 days before first match) to establish first-mover position |

---

## Timeline

| Date | Milestone |
|---|---|
| June 4 | PRD finalized. Smart contract architecture scoped. |
| June 5–6 | Token factory + bonding curve contracts written and tested on Base Sepolia. |
| June 7 | Result execution logic + prize pool contracts written and tested. |
| June 8 | Frontend built: token list, buy/sell interface, wallet connect. |
| June 9 | Contracts deployed to Base mainnet. Frontend connected to mainnet. |
| June 10 | Final testing, social posts, share with communities. Soft launch. |
| June 11 | World Cup starts. First match: Mexico vs South Africa. Product is live. |
| July 19 | World Cup final. Champion determined. Prize pool distributed. |

---

## Tech Stack

| Layer | Choice | Reason |
|---|---|---|
| Blockchain | Base (mainnet) | Low fees, Coinbase user base, strong developer ecosystem |
| Contracts | Solidity + Foundry | Fast testing, Foundry is the standard for Base builders |
| Contract libraries | OpenZeppelin | Battle-tested ERC-20 and access control |
| Frontend | Next.js + Tailwind | Fast to build, easy to deploy |
| Wallet connect | RainbowKit + wagmi | Supports MetaMask, Coinbase Wallet, WalletConnect out of the box |
| Contract interaction | viem | Pairs with wagmi, Base-native |
| Hosting | Vercel | Free tier, instant deploys |
| Block explorer | BaseScan | Contract verification for user trust |

---

## Appendix: Token List (48 Teams)

Group stage teams include: Argentina, Australia, Brazil, Canada, Colombia, Croatia, Denmark, Ecuador, England, France, Germany, Ghana, Iran, Japan, Mexico, Morocco, Netherlands, Nigeria, Poland, Portugal, Saudi Arabia, Senegal, Serbia, South Korea, Spain, Switzerland, Tunisia, United States, Uruguay, Wales, and 18 additional qualified teams.

Each token ticker follows the pattern `$[3-LETTER-FIFA-CODE]`, e.g., `$BRA`, `$ARG`, `$ENG`, `$USA`, `$NGA`.
