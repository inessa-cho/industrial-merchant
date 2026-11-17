# Game Specification

This document defines the rules of Industrial Merchant. Numeric values that are not yet decided are referenced by ID from [OPEN_PARAMETERS.md](OPEN_PARAMETERS.md).

## 1. Overview (Confirmed)

- **Title:** Industrial Merchant
- **Genre:** Industrial commodity trading simulation
- **Duration:** 60 in-game days
- **Default language:** English
- **Target platform:** itch.io
- **Visual style:** Retro 8-bit pixel art
- **Structural reference:** Dope Wars–style games built around markets, inventory, and travel between locations
- **Traded objects:** Physical industrial goods that are bought, shipped, and sold. This is not a stock-trading game.
- **Runtime:** The finished game runs fully offline with no LLM dependency.

## 2. Progression (Confirmed)

| Days | Active countries | Commodities directly affected per news event |
|---|---|---|
| 1–30 | A, B, C | 3 |
| 31–40 | A, B, C, D | 4 |
| 41–50 | A, B, C, D, E | 5 |
| 51–60 | A, B, C, D, E, F | 6 |

- One news event occurs per day; 60 news events in total.
- News events are shuffled randomly **within** each difficulty band (days 1–30, 31–40, 41–50, 51–60). Events never move between bands.
- The shuffle is seed-based and reproducible.

Open: `OP-GAME-01` (whether a newly unlocked country's commodities can be the target of news before that country is active), `OP-GAME-02` (behaviour when news targets a commodity not sold in any active country).

## 3. Daily Cycle (Confirmed)

At the **start of each day**, exactly once:

1. The day's news event is revealed.
2. Prices are updated (direct news effect, supply-chain effect, random drift, country market coefficients).
3. A fresh market inventory is generated for every active country.

During the day, the player may freely:

- Buy and sell goods in the current country
- Inspect goods and price history
- Manage assets (ship, bank, insurance, house, car)
- Travel between countries, up to **3 moves per day**

Rules for movement:

- Buying, selling, inspecting goods, and managing assets **do not** consume moves.
- Unused moves **do not** carry over to the next day.
- The player may end the day with moves remaining.
- There are **no** transaction fees and **no** travel costs.
- Prices do **not** change during the day; travelling does not trigger a price update.
- Market inventory does **not** reset when revisiting a country on the same day.

Open: `OP-GAME-03` (whether Day 1 starts from base prices or from prices already updated by Day 1 news), `OP-GAME-04` (starting country), `OP-GAME-05` (whether the player may act on Day 60 before final evaluation — assumed yes, to be confirmed).

## 4. Player State (Confirmed)

The player manages:

- Cash
- Cargo inventory (quantity per commodity and average purchase price per commodity)
- Ship cargo capacity
- Current country
- Remaining moves for the day
- Outstanding debt and accrued interest
- Insurance status
- Owned house and car (if any)

## 5. Trading (Confirmed)

**Buying** a quantity `q` of commodity `i` in country `c` is limited by all of:

- Available cash: `q × price ≤ cash`
- Local market inventory: `q ≤ Q[i,c,t]` (remaining today)
- Remaining cargo capacity

**Selling** is limited by the quantity of that commodity held in cargo.

- Buying reduces the local market inventory.
- Average purchase price is tracked per commodity and updated on each purchase.
- How player **sales** affect local market inventory is undecided: `OP-ECON-10`. This must be fixed before engine implementation.

Open: `OP-GAME-06` (cargo capacity measured in units, or weighted by a per-commodity volume), `OP-GAME-07` (whether a commodity can be sold in a country that does not list it for sale), `OP-GAME-08` (whether other countries' prices and inventory are visible without travelling), `OP-GAME-09` (how much of a news event's effect data is shown to the player).

## 6. UI (Confirmed)

- The default trading screen shows: current market price, local inventory, held cargo, and average purchase price.
- Price graphs are **not** shown permanently on the main screen.
- Clicking a commodity opens a popup with that commodity's price history graph.
- The engine stores full price history internally.

## 7. Business Systems

### 7.1 Ship (Confirmed rules)

- Upgrading the ship increases cargo capacity.
- Upgrades go to higher tiers only. No downgrades.
- Ships cannot be sold.
- Ships depreciate over time.
- The depreciated current ship value is included in final net worth.

Open: `OP-SHIP-01` tier count and capacities, `OP-SHIP-02` upgrade costs, `OP-SHIP-03` per-tier asset base value, `OP-SHIP-04` depreciation rate and method, `OP-SHIP-05` how the old ship's value is treated when upgrading (trade-in credit or none), `OP-SHIP-06` starting ship tier.

### 7.2 Bank (Confirmed rules)

- The player can take out loans.
- A loan increases cash and debt by the same amount at the moment it is taken.
- The player can repay loans.
- Interest accrues on outstanding debt.
- Unpaid debt and accrued interest are subtracted from final net worth.

Open: `OP-BANK-01` interest rate, `OP-BANK-02` accrual frequency and compounding, `OP-BANK-03` loan limit, `OP-BANK-04` partial repayment rules, `OP-BANK-05` whether banking is available in every country.

### 7.3 Insurance (Confirmed rules)

- Random cargo loss can occur during transport between countries.
- Insurance compensates part of the loss.
- Premium, accident probability, loss rate, and compensation rate are configuration values.

Open: `OP-INS-01` premium and billing model, `OP-INS-02` accident probability per move, `OP-INS-03` loss rate, `OP-INS-04` compensation rate and the price basis for compensation, `OP-INS-05` coverage duration.

## 8. Personal Assets

Personal assets are **not** an intended source of profit. They are a way to spend trading wealth and raise the player's standard of living.

### 8.1 House (Confirmed rules)

- Houses are bought and upgraded by tier.
- Houses can be sold.
- Sale price is a random value between **−20% and +20%** of the original purchase price.
- No separate real-estate economy, no rental income, no link to industrial news.
- Repeated buying and selling must not become a viable profit strategy.
- At final evaluation, house value is also a value in the **±20%** range of purchase price.

Open: `OP-HOUSE-01` tiers and prices, `OP-HOUSE-02` how upgrading treats the current house, `OP-HOUSE-03` the random distribution within ±20%, `OP-HOUSE-04` when the sale value is drawn and whether the player sees it before committing, `OP-HOUSE-05` whether final evaluation reuses a previously drawn value or draws a new one, `OP-HOUSE-06` anti-exploit mechanism (to be validated in Balance Lab).

### 8.2 Automobile (Confirmed rules)

- Cars are bought and upgraded by tier.
- Cars only depreciate. No price increases, no random appreciation.
- Final evaluation uses the depreciated value.

Open: `OP-CAR-01` tiers and prices, `OP-CAR-02` depreciation rate and method, `OP-CAR-03` whether cars can be sold and how upgrading treats the current car.

## 9. Final Evaluation (Confirmed)

At the end of Day 60:

```
N = C + V_cargo + V_house + V_car + V_ship − D
```

| Term | Meaning |
|---|---|
| `C` | Cash held |
| `V_cargo` | Held cargo valued at final-day market prices |
| `V_house` | House value within ±20% of purchase price |
| `V_car` | Depreciated car value |
| `V_ship` | Depreciated ship value |
| `D` | Unpaid debt plus accrued interest |

- Held cargo is **not** force-sold. Only its valuation is added.

Open: `OP-EVAL-01` which country's price is used for `V_cargo` (current country, best active country, or an average), `OP-EVAL-02` starting cash, `OP-EVAL-03` win/rank thresholds or leaderboard, if any.

## 10. Reproducibility (Confirmed)

Every random element (news order, price drift, market coefficients, inventory, transport accidents, house values) is driven by a reproducible seed.
