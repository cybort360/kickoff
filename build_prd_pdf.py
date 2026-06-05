from reportlab.lib.pagesizes import letter
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import inch
from reportlab.lib import colors
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    HRFlowable, PageBreak
)
from reportlab.lib.enums import TA_LEFT, TA_CENTER

OUTPUT = "/sessions/determined-eager-carson/mnt/outputs/WorldCupTeamTokens_PRD.pdf"

doc = SimpleDocTemplate(
    OUTPUT,
    pagesize=letter,
    leftMargin=0.85*inch,
    rightMargin=0.85*inch,
    topMargin=0.9*inch,
    bottomMargin=0.9*inch,
)

# ── Palette ─────────────────────────────────────────────
BLUE       = colors.HexColor("#1A56DB")
DARK       = colors.HexColor("#111827")
MID        = colors.HexColor("#374151")
LIGHT      = colors.HexColor("#6B7280")
BG_LIGHT   = colors.HexColor("#F3F4F6")
BG_BLUE    = colors.HexColor("#EFF6FF")
GREEN      = colors.HexColor("#065F46")
GREEN_BG   = colors.HexColor("#D1FAE5")
RED        = colors.HexColor("#991B1B")
RED_BG     = colors.HexColor("#FEE2E2")
AMBER_BG   = colors.HexColor("#FEF3C7")
AMBER      = colors.HexColor("#92400E")
RULE       = colors.HexColor("#E5E7EB")

base = getSampleStyleSheet()

def S(name, **kw):
    return ParagraphStyle(name, **kw)

sTitle = S("sTitle", fontSize=26, leading=32, textColor=DARK,
           fontName="Helvetica-Bold", spaceAfter=4)
sMeta  = S("sMeta",  fontSize=10, leading=14, textColor=LIGHT,
           fontName="Helvetica", spaceAfter=2)
sH1    = S("sH1",    fontSize=15, leading=20, textColor=BLUE,
           fontName="Helvetica-Bold", spaceBefore=20, spaceAfter=6)
sH2    = S("sH2",    fontSize=12, leading=16, textColor=DARK,
           fontName="Helvetica-Bold", spaceBefore=14, spaceAfter=4)
sBody  = S("sBody",  fontSize=10, leading=15, textColor=MID,
           fontName="Helvetica", spaceAfter=6)
sBullet= S("sBullet",fontSize=10, leading=15, textColor=MID,
           fontName="Helvetica", leftIndent=16, spaceAfter=3,
           bulletIndent=4)
sCode  = S("sCode",  fontSize=9,  leading=13, textColor=DARK,
           fontName="Courier",    backColor=BG_LIGHT,
           borderPadding=(4,6,4,6), spaceAfter=6)
sLabel = S("sLabel", fontSize=8,  leading=10, textColor=BLUE,
           fontName="Helvetica-Bold", spaceAfter=2)
sSmall = S("sSmall", fontSize=8,  leading=11, textColor=MID,
           fontName="Helvetica")

def rule():
    return HRFlowable(width="100%", thickness=1, color=RULE, spaceAfter=8, spaceBefore=4)

def h1(text):
    return Paragraph(text, sH1)

def h2(text):
    return Paragraph(text, sH2)

def body(text):
    return Paragraph(text, sBody)

def bullet(text):
    return Paragraph(f"• {text}", sBullet)

def sp(n=6):
    return Spacer(1, n)

# ── Badge / pill helper ─────────────────────────────────
def badge(text, bg, fg):
    st = S(f"badge_{text}", fontSize=8, fontName="Helvetica-Bold",
           textColor=fg, backColor=bg, borderPadding=(2,6,2,6))
    return Paragraph(text, st)

# ── Table helpers ───────────────────────────────────────
def styled_table(data, col_widths, header_bg=BLUE, row_bg=colors.white, alt_bg=BG_LIGHT):
    t = Table(data, colWidths=col_widths, repeatRows=1)
    style = [
        ("BACKGROUND",  (0,0), (-1,0),  header_bg),
        ("TEXTCOLOR",   (0,0), (-1,0),  colors.white),
        ("FONTNAME",    (0,0), (-1,0),  "Helvetica-Bold"),
        ("FONTSIZE",    (0,0), (-1,0),  9),
        ("BOTTOMPADDING",(0,0),(-1,0),  8),
        ("TOPPADDING",  (0,0), (-1,0),  8),
        ("FONTNAME",    (0,1), (-1,-1), "Helvetica"),
        ("FONTSIZE",    (0,1), (-1,-1), 9),
        ("TOPPADDING",  (0,1), (-1,-1), 6),
        ("BOTTOMPADDING",(0,1),(-1,-1), 6),
        ("LEFTPADDING", (0,0), (-1,-1), 8),
        ("RIGHTPADDING",(0,0), (-1,-1), 8),
        ("GRID",        (0,0), (-1,-1), 0.5, RULE),
        ("ROWBACKGROUNDS",(0,1),(-1,-1),[row_bg, alt_bg]),
        ("VALIGN",      (0,0), (-1,-1), "TOP"),
    ]
    t.setStyle(TableStyle(style))
    return t

# ── Story ───────────────────────────────────────────────
story = []

# Cover block
story.append(sp(10))
story.append(Paragraph("KickOff", sTitle))
story.append(Paragraph("World Cup Team Tokens on Base — Product Requirements Document", sH2))
story.append(sp(4))
story.append(rule())

meta_data = [
    ["Author", "Octane"],
    ["Date",   "June 4, 2026"],
    ["Status", "Draft"],
    ["Launch", "June 11, 2026 (World Cup Kickoff)"],
]
meta_table = Table(meta_data, colWidths=[1.2*inch, 4*inch])
meta_table.setStyle(TableStyle([
    ("FONTNAME",  (0,0), (0,-1), "Helvetica-Bold"),
    ("FONTNAME",  (1,0), (1,-1), "Helvetica"),
    ("FONTSIZE",  (0,0), (-1,-1), 9),
    ("TEXTCOLOR", (0,0), (0,-1), LIGHT),
    ("TEXTCOLOR", (1,0), (1,-1), MID),
    ("TOPPADDING",(0,0),(-1,-1), 3),
    ("BOTTOMPADDING",(0,0),(-1,-1), 3),
    ("LEFTPADDING",(0,0),(-1,-1), 0),
]))
story.append(meta_table)
story.append(sp(20))

# ── 1. Problem Statement ────────────────────────────────
story.append(rule())
story.append(h1("1. Problem Statement"))
story.append(body(
    "The 2026 FIFA World Cup is the biggest sporting event on the planet — 48 teams, 104 matches, "
    "39 days, and a global audience of billions. There is no way for crypto-native users to hold a "
    "financial position that tracks a team's actual tournament performance in real time."
))
story.append(body(
    "Existing prediction markets (Polymarket) let you bet on individual match outcomes, but you "
    "cannot hold a position across the entire tournament or trade it freely. Fantasy products exist "
    "in web2 but have no onchain composability, no trustless prize distribution, and no secondary "
    "market."
))
story.append(body(
    "The result: billions of dollars of speculative and nationalistic demand has nowhere to go onchain."
))

# ── 2. Goals ────────────────────────────────────────────
story.append(rule())
story.append(h1("2. Goals"))
goals = [
    "Launch 48 tradeable team tokens on Base before the first match on June 11, 2026.",
    "Generate $500K+ in total trading volume during the tournament (earning $7.5K+ in protocol fees).",
    "Acquire 2,000+ unique wallet holders within the first week of the tournament.",
    "Achieve organic distribution on Crypto Twitter and Farcaster driven by match results creating price action — no paid marketing.",
    "Distribute the grand prize pool trustlessly to winning team holders via smart contract by July 20, 2026.",
]
for g in goals:
    story.append(bullet(g))

# ── 3. Non-Goals ─────────────────────────────────────────
story.append(rule())
story.append(h1("3. Non-Goals"))
non_goals = [
    ("No fiat on-ramp (v1)", "Users need ETH/USDC on Base. Adding a fiat ramp adds compliance complexity and weeks of build time."),
    ("No mobile app", "Web-first only. A native app is out of scope for a 7-day build."),
    ("No individual player tokens", "Team-level tokens only. Player tokens introduce data complexity and oracle risks."),
    ("No in-game live odds", "This is not a sportsbook. We do not stream live odds or offer traditional bet types."),
    ("No governance token", "No protocol token in v1. Revenue goes directly to the deployer wallet."),
]
for title, desc in non_goals:
    story.append(Paragraph(f"<b>{title}:</b> {desc}", sBody))

# ── 4. How It Works ─────────────────────────────────────
story.append(rule())
story.append(h1("4. How It Works"))

story.append(h2("Token Mechanics"))
story.append(body(
    "One ERC-20 token is deployed per national team (48 total) — e.g. $BRA, $ARG, $ENG, $NGA. "
    "All tokens trade on a bonding curve: the price rises as more tokens are bought and falls as they are sold. "
    "No external liquidity pool or seed capital is required from the deployer. "
    "A 1.5% fee is charged on every buy and sell, going to the protocol treasury."
))

story.append(h2("Match Result Logic"))
story.append(body("After each match, a result is submitted to the smart contract:"))
results = [
    ("Winning team", "The contract executes a buyback on the winning team's token using funds from the result treasury (seeded by trading fees). Price pumps."),
    ("Losing team", "A portion of the losing team's token liquidity is extracted and moved to the result treasury. Price drops."),
    ("Eliminated team", "When knocked out entirely, the token's remaining liquidity splits between the result treasury and the grand prize pool. Token goes to near-zero."),
    ("Draw (group stage)", "Neither team receives a buyback. No liquidity is extracted. Both prices remain stable — this is an open question to resolve during build."),
]
for label, desc in results:
    story.append(Paragraph(f"<b>{label}:</b> {desc}", sBody))

story.append(h2("Grand Prize Pool"))
story.append(body(
    "0.5% of every trading fee accumulates in the grand prize pool contract throughout the tournament. "
    "When the final match ends and the champion is determined, the pool distributes pro-rata to all "
    "holders of the champion's token at the time of the final whistle — automatically, no manual action required."
))

story.append(h2("Buy/Sell Freedom"))
story.append(body(
    "Users can buy and sell any token at any time throughout the tournament. There is no lockup. "
    "Users can front-run match results, take profit after a win, or exit before a difficult fixture. "
    "The only irreversible events are the post-match contract executions."
))

# ── 5. User Stories ──────────────────────────────────────
story.append(rule())
story.append(h1("5. User Stories"))

personas = [
    ("Speculator", [
        "As a crypto trader, I want to buy a team's token before a big match so that I can profit when the buyback pumps the price.",
        "As a crypto trader, I want to sell before a difficult fixture so that I can exit before the post-match penalty hits.",
        "As a crypto trader, I want real-time price charts for all 48 tokens so that I can identify entry and exit points.",
    ]),
    ("Fan / Nationalistic Buyer", [
        "As a Nigerian fan, I want to buy $NGA before the tournament so that I hold a financial stake in my country's performance.",
        "As a fan, I want to share my token holdings on social media to show my support and bring others into the product.",
    ]),
    ("Grand Prize Hunter", [
        "As a user, I want to accumulate a potential champion's token early so that I can claim a share of the grand prize pool.",
        "As a holder, I want the prize distribution to happen automatically via smart contract so that I do not need to trust the team to pay me.",
    ]),
    ("Casual / First-time Web3 User", [
        "As someone new to crypto, I want to connect my wallet in one click so that I am not blocked by complicated setup.",
        "As a casual user, I want to understand exactly what happens to my tokens after a match result.",
    ]),
]
for persona, stories_list in personas:
    story.append(h2(persona))
    for s in stories_list:
        story.append(bullet(s))

# ── 6. Requirements ──────────────────────────────────────
story.append(rule())
story.append(h1("6. Requirements"))

story.append(h2("Must-Have (P0)"))
p0_data = [
    [Paragraph("<b>Requirement</b>", sSmall), Paragraph("<b>Acceptance Criteria</b>", sSmall)],
    [Paragraph("Token factory deploys 48 ERC-20s on Base", sSmall), Paragraph("All 48 tokens exist on Base mainnet before June 11, verifiable on BaseScan.", sSmall)],
    [Paragraph("Bonding curve handles all buy/sell", sSmall), Paragraph("Users can buy and sell any token. Price updates correctly after each transaction.", sSmall)],
    [Paragraph("1.5% protocol fee on every trade", sSmall), Paragraph("Fee deducted automatically. Fee wallet receives correct amount on every tx.", sSmall)],
    [Paragraph("Post-match result execution (admin-triggered)", sSmall), Paragraph("Admin submits result onchain. Contract executes within 30 min of final whistle.", sSmall)],
    [Paragraph("Grand prize pool accumulates throughout tournament", sSmall), Paragraph("0.5% of every fee routes to prize pool contract. Balance publicly viewable.", sSmall)],
    [Paragraph("Champion token prize distribution", sSmall), Paragraph("Contract distributes prize pro-rata to all champion holders. No manual claiming.", sSmall)],
    [Paragraph("Frontend: token list with live prices", sSmall), Paragraph("All 48 tokens shown with current price, % change, and market cap. Real-time.", sSmall)],
    [Paragraph("Frontend: buy/sell interface", sSmall), Paragraph("User connects wallet, selects token, enters amount, sees price impact, confirms.", sSmall)],
    [Paragraph("Wallet connect (MetaMask + Coinbase Wallet)", sSmall), Paragraph("Supports MetaMask and Coinbase Wallet via RainbowKit/wagmi.", sSmall)],
    [Paragraph("Base mainnet deployment", sSmall), Paragraph("All contracts on Base mainnet before June 11. Not testnet.", sSmall)],
]
story.append(styled_table(p0_data, [2.8*inch, 4*inch]))
story.append(sp(10))

story.append(h2("Nice-to-Have (P1)"))
p1_data = [
    [Paragraph("<b>Requirement</b>", sSmall), Paragraph("<b>Notes</b>", sSmall)],
    [Paragraph("Price charts per token (24h / 7d / all-time)", sSmall), Paragraph("lightweight-charts library. Helps traders make decisions.", sSmall)],
    [Paragraph("Tournament bracket visualization", sSmall), Paragraph("Shows alive teams, upcoming fixtures, and each team's token price.", sSmall)],
    [Paragraph("Leaderboard of top holders per token", sSmall), Paragraph("Social layer — encourages competition and visibility.", sSmall)],
    [Paragraph("Farcaster frames integration", sSmall), Paragraph("Let users share holdings as an interactive frame. High distribution value.", sSmall)],
    [Paragraph("Mobile-responsive design", sSmall), Paragraph("Most users check on their phone while watching the match.", sSmall)],
]
story.append(styled_table(p1_data, [2.8*inch, 4*inch], header_bg=MID))
story.append(sp(10))

story.append(h2("Future Considerations (P2)"))
p2_data = [
    [Paragraph("<b>Requirement</b>", sSmall), Paragraph("<b>Notes</b>", sSmall)],
    [Paragraph("Chainlink oracle for match results", sSmall), Paragraph("Removes admin trust assumption. Design contracts to be upgradeable to this.", sSmall)],
    [Paragraph("Player-level tokens", sSmall), Paragraph("Much more complex data requirements. Season 2 if v1 succeeds.", sSmall)],
    [Paragraph("Multi-tournament support", sSmall), Paragraph("Reuse factory architecture for Champions League, Copa America, etc.", sSmall)],
    [Paragraph("Governance over treasury", sSmall), Paragraph("Community governance if protocol fees grow large.", sSmall)],
]
story.append(styled_table(p2_data, [2.8*inch, 4*inch], header_bg=LIGHT))

# ── 7. Success Metrics ───────────────────────────────────
story.append(rule())
story.append(h1("7. Success Metrics"))

story.append(h2("Leading Indicators (Days 1–7)"))
lead_data = [
    [Paragraph("<b>Metric</b>", sSmall), Paragraph("<b>Target</b>", sSmall)],
    [Paragraph("Unique wallets with at least one trade", sSmall), Paragraph("500 by June 14", sSmall)],
    [Paragraph("Total trading volume", sSmall), Paragraph("$50K by end of first matchday (June 12)", sSmall)],
    [Paragraph("Protocol fees earned", sSmall), Paragraph("$750 in first week", sSmall)],
    [Paragraph("Organic social mentions (CT + Farcaster)", sSmall), Paragraph("50+ posts mentioning the product", sSmall)],
]
story.append(styled_table(lead_data, [3.5*inch, 3.3*inch]))
story.append(sp(10))

story.append(h2("Lagging Indicators (Full Tournament)"))
lag_data = [
    [Paragraph("<b>Metric</b>", sSmall), Paragraph("<b>Target</b>", sSmall)],
    [Paragraph("Total trading volume (June 11 – July 19)", sSmall), Paragraph("$500K", sSmall)],
    [Paragraph("Total protocol fees earned", sSmall), Paragraph("$7,500", sSmall)],
    [Paragraph("Unique wallets", sSmall), Paragraph("2,000+", sSmall)],
    [Paragraph("Grand prize pool size at final", sSmall), Paragraph("$5,000+", sSmall)],
    [Paragraph("Smart contract exploits", sSmall), Paragraph("Zero — contracts verified and tested before launch", sSmall)],
]
story.append(styled_table(lag_data, [3.5*inch, 3.3*inch]))

# ── 8. Open Questions ────────────────────────────────────
story.append(rule())
story.append(h1("8. Open Questions"))
oq_data = [
    [Paragraph("<b>Question</b>", sSmall), Paragraph("<b>Owner</b>", sSmall), Paragraph("<b>Blocking?</b>", sSmall)],
    [Paragraph("Match result submission — single admin wallet or multisig?", sSmall), Paragraph("Engineering", sSmall), Paragraph("Yes", sSmall)],
    [Paragraph("What % of losing team liquidity is extracted per loss vs. per elimination?", sSmall), Paragraph("Product", sSmall), Paragraph("Yes", sSmall)],
    [Paragraph("What happens on a draw (group stage)? Does neither token get a buyback?", sSmall), Paragraph("Product", sSmall), Paragraph("Yes", sSmall)],
    [Paragraph("What is the initial token supply and starting price on the bonding curve?", sSmall), Paragraph("Engineering", sSmall), Paragraph("Yes", sSmall)],
    [Paragraph("Does prize pool distribute automatically or require a holder to trigger?", sSmall), Paragraph("Engineering", sSmall), Paragraph("No", sSmall)],
    [Paragraph("Minimum hold threshold to receive prize distribution (prevent dust wallets)?", sSmall), Paragraph("Product", sSmall), Paragraph("No", sSmall)],
]
story.append(styled_table(oq_data, [3.5*inch, 1.2*inch, 1.1*inch]))

# ── 9. Risks ────────────────────────────────────────────
story.append(rule())
story.append(h1("9. Risks"))
risk_data = [
    [Paragraph("<b>Risk</b>", sSmall), Paragraph("<b>Likelihood</b>", sSmall), Paragraph("<b>Mitigation</b>", sSmall)],
    [Paragraph("Smart contract exploit / rug perception", sSmall), Paragraph("Medium", sSmall), Paragraph("Open-source contracts, verify on BaseScan, trusted peer review before launch.", sSmall)],
    [Paragraph("Admin key compromise (match result manipulation)", sSmall), Paragraph("Medium", sSmall), Paragraph("Use a Safe multisig (2-of-3 signers) in v1.", sSmall)],
    [Paragraph("Low initial liquidity makes early price manipulation easy", sSmall), Paragraph("High", sSmall), Paragraph("Cap price impact for early buyers. Add max buy per wallet in first 24 hours.", sSmall)],
    [Paragraph("Regulatory risk (gambling classification)", sSmall), Paragraph("Low–Medium", sSmall), Paragraph("Tokens are freely tradeable assets, not bets against a house. Consult a lawyer if volume grows.", sSmall)],
    [Paragraph("A competitor launches before us and captures mindshare", sSmall), Paragraph("Medium", sSmall), Paragraph("Ship by June 9 (2 days before first match) to establish first-mover position.", sSmall)],
]
story.append(styled_table(risk_data, [2.2*inch, 1.1*inch, 3.5*inch]))

# ── 10. Timeline ────────────────────────────────────────
story.append(rule())
story.append(h1("10. Build Timeline"))
tl_data = [
    [Paragraph("<b>Date</b>", sSmall), Paragraph("<b>Milestone</b>", sSmall)],
    [Paragraph("June 4", sSmall), Paragraph("PRD finalized. Smart contract architecture scoped.", sSmall)],
    [Paragraph("June 5–6", sSmall), Paragraph("Token factory + bonding curve contracts written and tested on Base Sepolia.", sSmall)],
    [Paragraph("June 7", sSmall), Paragraph("Result execution logic + prize pool contracts written and tested.", sSmall)],
    [Paragraph("June 8", sSmall), Paragraph("Frontend: token list, buy/sell interface, wallet connect.", sSmall)],
    [Paragraph("June 9", sSmall), Paragraph("Contracts deployed to Base mainnet. Frontend connected to mainnet.", sSmall)],
    [Paragraph("June 10", sSmall), Paragraph("Final testing, social posts, community outreach. Soft launch.", sSmall)],
    [Paragraph("June 11", sSmall), Paragraph("World Cup starts. First match: Mexico vs South Africa. Product is live.", sSmall)],
    [Paragraph("July 19", sSmall), Paragraph("World Cup final. Champion determined. Prize pool distributed.", sSmall)],
]
story.append(styled_table(tl_data, [1.2*inch, 5.6*inch]))

# ── 11. Tech Stack ──────────────────────────────────────
story.append(rule())
story.append(h1("11. Tech Stack"))
ts_data = [
    [Paragraph("<b>Layer</b>", sSmall), Paragraph("<b>Choice</b>", sSmall), Paragraph("<b>Reason</b>", sSmall)],
    [Paragraph("Blockchain", sSmall), Paragraph("Base mainnet", sSmall), Paragraph("Low fees, Coinbase user base, strong ecosystem.", sSmall)],
    [Paragraph("Contracts", sSmall), Paragraph("Solidity + Foundry", sSmall), Paragraph("Fast testing, Foundry is the standard for Base builders.", sSmall)],
    [Paragraph("Libraries", sSmall), Paragraph("OpenZeppelin", sSmall), Paragraph("Battle-tested ERC-20 and access control.", sSmall)],
    [Paragraph("Frontend", sSmall), Paragraph("Next.js + Tailwind", sSmall), Paragraph("Fast to build, easy to deploy on Vercel.", sSmall)],
    [Paragraph("Wallet connect", sSmall), Paragraph("RainbowKit + wagmi", sSmall), Paragraph("Supports MetaMask, Coinbase Wallet, WalletConnect.", sSmall)],
    [Paragraph("Contract interaction", sSmall), Paragraph("viem", sSmall), Paragraph("Pairs with wagmi, Base-native.", sSmall)],
    [Paragraph("Hosting", sSmall), Paragraph("Vercel (free tier)", sSmall), Paragraph("Instant deploys, no cost.", sSmall)],
    [Paragraph("Explorer", sSmall), Paragraph("BaseScan", sSmall), Paragraph("Contract verification for user trust.", sSmall)],
]
story.append(styled_table(ts_data, [1.3*inch, 1.8*inch, 3.7*inch]))
story.append(sp(20))

# Footer note
story.append(rule())
story.append(Paragraph(
    "This document is a working draft. All metrics, percentages, and tokenomics parameters "
    "should be treated as starting points and adjusted based on technical constraints during build.",
    sSmall
))

doc.build(story)
print("PDF written to", OUTPUT)
