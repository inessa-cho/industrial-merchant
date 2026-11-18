# Game Specification

This document defines the rules of Industrial Merchant. Numeric values that are not yet decided are referenced by ID from [OPEN_PARAMETERS.md](OPEN_PARAMETERS.md).

## 1. Overview (Confirmed)

- **Title:** Industrial Merchant
- **Genre:** Industrial commodity trading simulation
- **Duration:** 60 in-game days
- **Default language:** English
- **Target platform:** itch.io
- **Visual style:** Retro 8-bit pixel art; news illustrations are editorial cartoon spot illustrations (ASSET_SPEC §2.1)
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
- Day 60 is the last day with all six countries active, so every commodity's full set of trading countries is active at final evaluation.

### 2.1 Progressive Market Opening (Confirmed, resolves `OP-GAME-12`)

- Each registered (country, commodity) market has an `available_from_tier` (1-4, matching the four bands above). A market is open only when its country is active **and** that tier has been reached. Before that, the commodity behaves as unregistered there: no price, no inventory, no trading.
- Countries that are already active can therefore start trading new goods when a later country unlocks. Example: Arvenia registers lithium, but its lithium market opens in tier 2, together with Dalmora.
- A commodity's unlock tier is the first tier in which at least two of its markets are open. No market for it opens earlier, so the player never holds a good that can be bought but sold nowhere else.
- On Day 60 every registered market is open, so `T(i)` for final valuation is the full registered list.

### 2.2 News Targeting (Confirmed, resolves `OP-GAME-01`, `OP-GAME-02`)

- A news episode may directly target only commodities unlocked in its tier (the commodity's unlock tier, §2.1, is at most the episode's tier).
- Country-specific events may refer only to countries active in that tier.
- An unlocked commodity remains eligible even if it is also registered in a country that has not unlocked yet. Only its open markets show the price change to the player; the reference price `P[i,t]` moves for all markets.
- Episodes that break these rules are rejected during dataset validation and when the engine loads content data. The engine never repairs, drops or substitutes an invalid target at runtime.

## 3. Daily Cycle (Confirmed)

At the **start of each day**, exactly once:

1. The day's news event is revealed.
2. Prices are updated (direct news effect, supply-chain effect, random drift, country market coefficients).
3. A fresh market inventory is generated for every active country.

**Day 1 (Confirmed, resolves `OP-GAME-03`):** the game starts from the initial base prices `P0`. Before the player can trade, Day 1's news effects, supply-chain effects, and random variation are applied to `P0`, exactly as on every other day. The player never trades at raw `P0`.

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

### 3.1 Market Visibility (Confirmed, resolves `OP-GAME-08`)

- The player sees current prices and inventory **only for the country they are in**. There is no remote viewing of other countries' current markets.
- To observe a country's current market, the player must travel there. Arriving in a country (including being in a country at the start of the day) counts as observing it for that day.
- Previously observed prices may be kept as historical information. Every retained price is clearly labelled with the **day it was observed**. Stale observations are never presented as current.
- Standard (non-oracle) agents in the labs follow exactly the same constraint.

### 3.2 Day 60 (Confirmed, resolves `OP-GAME-05`)

- Day 60 is a normal playable day. The player may trade, travel up to 3 times, and manage business and personal assets as on any other day.
- Final scoring (§9) happens after the player ends Day 60. There is no Day 61: no further news, price update, or inventory generation.

**Starting country (Confirmed 2026-11-18, resolves `OP-GAME-04`):** the player starts the game in Arvenia (A).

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
- Selling **increases** the current country's available market inventory by the quantity sold (resolves `OP-ECON-10`). Sold units can be bought back later the same day.
- Neither buying nor selling changes prices; prices change only at the start of a day.
- Market inventory is regenerated at the start of the next day; inventory changes from player trades do not carry over.
- Average purchase price is tracked per commodity and updated on each purchase.

**Cargo capacity (Confirmed, resolves `OP-GAME-06`):**

- Capacity is measured in abstract trading units. One unit of any commodity uses exactly one unit of cargo capacity.
- There is no separate physical weight or volume system. Real-world differences in size and weight are absorbed by each commodity's trade unit definition (see [DATA_PIPELINE.md](DATA_PIPELINE.md), Stage 4).

**Registered commodities (Confirmed, resolves `OP-GAME-07`):**

- Each country's market has a fixed list of **registered** (tradable) commodities. Each registered market opens at its `available_from_tier` (§2.1).
- A commodity can be bought or sold in a country only if it is registered there and its market is open. Unregistered commodities cannot be traded there at all.
- Zero available inventory does **not** prevent selling a registered commodity. The sale increases local inventory as above.
- Zero available inventory does prevent buying, as usual.

**News information (Confirmed 2026-11-18, resolves `OP-GAME-09`):** players and standard agents see each day's news headline and body (and its illustration). Direct price-effect rates, the list of affected commodities, future news and internal economic calculations are never shown. Players infer consequences from the news text and their own market observations.

## 6. UI (Confirmed)

- The default trading screen shows: current market price, local inventory, held cargo, and average purchase price.
- Price graphs are **not** shown permanently on the main screen.
- Clicking a commodity opens a popup with that commodity's price history graph.
- The popup shows only prices the player has actually observed, per country, each labelled with its observation day (follows from §3.1). It never reveals unobserved prices.
- The engine stores full price history internally, for the labs and for final evaluation; this full history is not shown to the player.

## 7. Business Systems

### 7.1 Ship (Confirmed rules)

- Upgrading the ship increases cargo capacity.
- Upgrades go to higher tiers only. No downgrades.
- Ships cannot be sold.
- Ships depreciate over time.
- The depreciated current ship value is included in final net worth.
- **Upgrade credit (Confirmed 2026-11-18, resolves `OP-SHIP-05`):** when upgrading, the depreciated value of the current ship is credited toward the new ship's price. The credit uses the same depreciation model as the final ship valuation. A credit larger than the price is never paid out (that would be a sale). The upgrade is a single atomic transaction.

- **Starting ship (Confirmed 2026-11-18, resolves `OP-SHIP-06`):** the player always starts with a Tier 1 ship. Its capacity and value are numeric configuration.

Open (numeric baselines): `OP-SHIP-01` tier count and capacities, `OP-SHIP-02` upgrade costs, `OP-SHIP-03` per-tier asset base value, `OP-SHIP-04` depreciation rate and method.

### 7.2 Bank (Confirmed rules)

- The player can take out loans.
- A loan increases cash and debt by the same amount at the moment it is taken.
- The player can repay loans.
- Interest accrues on outstanding debt.
- Unpaid debt and accrued interest are subtracted from final net worth.
- **Confirmed 2026-11-18 (resolves `OP-BANK-02`, `OP-BANK-04`, `OP-BANK-05`):** banking is available in every active country. Interest compounds daily. Partial and full repayment are permitted.

Open (numeric baselines): `OP-BANK-01` interest rate, `OP-BANK-03` loan limit.

### 7.3 Insurance (Confirmed rules)

- Random cargo loss can occur during transport between countries.
- Insurance compensates part of the loss.
- Premium, accident probability, loss rate, and compensation rate are configuration values.
- **Confirmed 2026-11-18 (resolves the billing part of `OP-INS-01`, the price basis of `OP-INS-04`, and `OP-INS-05`):** the premium is charged for each country move made while insurance is active, and that move is covered. Compensation for lost cargo is based on the average purchase cost of the lost units, multiplied by the configured compensation rate.

- **Premium base (Confirmed 2026-11-18, completes `OP-INS-01`):** the premium is the premium rate × the total purchase-cost basis (quantity × average purchase price) of the cargo carried on that move. Current market value is not used. An empty hold pays no premium.
- **Accident losses (Confirmed 2026-11-18, resolves `OP-INS-03` structure):** an accident removes `floor(quantity × loss_rate)` units of every commodity held. The loss is deterministic per commodity and rounded down to whole units; there is no random choice of which goods are lost. Small positions can therefore lose nothing (Balance Lab item `OP-BAL-06`).

Open (numeric baselines): premium rate (`OP-INS-01`), `OP-INS-02` accident probability per move, `OP-INS-03` loss rate, compensation rate (`OP-INS-04`).

## 8. Personal Assets

Personal assets are **not** an intended source of profit. They are a way to spend trading wealth and raise the player's standard of living.

### 8.1 House (Confirmed rules)

- Houses are bought by tier. A player owns at most one house.
- **Replacement (Confirmed 2026-11-18, resolves `OP-HOUSE-02`):** there is no separate upgrade rule. To move to another house, the player sells the current one under the resale rule below and then buys the new one at its full price.
- Houses can be sold.
- No separate real-estate economy, no rental income, no link to industrial news.
- Repeated buying and selling must not become a viable profit strategy.

**Resale (resolves `OP-HOUSE-04`):**

- The resale value is determined **once**, at the moment the player commits to selling, as the original purchase price multiplied by `(1 + a)`, where `a` is a seeded random adjustment in **[−20%, +20%]**.
- The player commits without knowing `a`. After the value is revealed, the sale cannot be cancelled or rerolled.

**Final valuation (resolves `OP-HOUSE-05`):**

- The house held at the end of Day 60 is valued at its original purchase price multiplied by `(1 + a_final)`, where `a_final` is a **single** seeded random adjustment in the same **[−20%, +20%]** range.
- `a_final` is drawn once and stored. Reopening or re-rendering the final report shows the same value and never rerolls it.
- If no house is held, `V_house = 0`.

Open (numeric baselines): `OP-HOUSE-01` tiers and prices, `OP-HOUSE-03` the random distribution within ±20%, `OP-HOUSE-06` anti-exploit validation (Balance Lab). Reloading a save cannot reroll a value either (§11).

### 8.2 Automobile (Confirmed rules)

- Cars are bought and upgraded by tier.
- **Cars cannot be sold (Confirmed 2026-11-18, part of `OP-CAR-03`).** Their depreciated value is included in final net worth.
- Cars only depreciate. No price increases, no random appreciation.
- Final evaluation uses the depreciated value.

- **Upgrade credit (Confirmed 2026-11-18, resolves `OP-CAR-03`):** upgrading credits the current car's depreciated value, using the same model as the final valuation, toward the new car's price. Excess credit is never paid out, and the upgrade is atomic.

Open (numeric baselines): `OP-CAR-01` tiers and prices, `OP-CAR-02` depreciation rate and method.

## 9. Final Evaluation (Confirmed)

At the end of Day 60:

```
N = C + V_cargo + V_house + V_car + V_ship − D
```

| Term | Meaning |
|---|---|
| `C` | Cash held |
| `V_cargo` | Cargo valuation (§9.1) |
| `V_house` | House valuation (§8.1) |
| `V_car` | Depreciated car value |
| `V_ship` | Depreciated ship value |
| `D` | Outstanding debt, including accrued interest |

### 9.1 Cargo Valuation (Confirmed, resolves `OP-EVAL-01`)

Remaining cargo is valued independently of the player's final country.

```
T(i)      = set of countries where commodity i is registered (normally traded)
Pbar[i]   = (1 / |T(i)|) × Σ_{c ∈ T(i)} P_local[i,c,60]
V_cargo   = Σ_i  q_i × Pbar[i]
```

where `q_i` is the player's remaining quantity of commodity `i`.

- "Normally traded" means the commodity is registered in that country's market (§5; country commodity assignment, `OP-DATA-08`). Countries where it is not registered are excluded.
- A country's Day 60 price is included even if its available inventory is zero.
- Simple arithmetic mean: no weighting by inventory or production volume.
- The player's current country, the maximum price, and the minimum price are **not** used as the valuation basis.
- Cargo is **not** force-sold. Only its valuation is added.
- Final evaluation is a scoring step, not an observation: it uses Day 60 prices of all trading countries regardless of which the player has visited.

Open: `OP-EVAL-02` starting cash, `OP-EVAL-03` win/rank thresholds or leaderboard, if any, `OP-EVAL-04` Day-60 buy-and-hold valuation gap (buying below the mean on Day 60 and holding is valued at the mean). The valuation formula above is confirmed and is not changed by this item. Balance Lab measures the effect's size; a change is proposed only if it materially damages balance.

## 10. Reproducibility (Confirmed)

Every random element (news order, price drift, market coefficients, inventory, transport accidents, house values) is driven by a reproducible seed. Once a random outcome has been revealed to the player (e.g. a house resale value), it is fixed and is not redrawn. RNG design: [ECONOMIC_ALGORITHM.md](ECONOMIC_ALGORITHM.md) §8.

## 11. Save and Load (Confirmed, resolves `OP-GAME-10`)

A save preserves the **complete** game state, including at least:

- Every RNG stream's internal state
- Master seed and RNG implementation / version record
- News schedule (the full shuffled order)
- Current day, current country, remaining moves for the day
- Today's market state per active country (prices, coefficients, available inventory after player trades)
- The player's market observation log
- Cash, cargo (quantities and average purchase prices), ship, insurance, house, car, debt and accrued interest
- Finalized transaction outcomes (e.g. revealed house resale values, transport accident results)
- Final evaluation results, once computed

Rules:

- Loading a state and repeating the same action produces the same result. Reloading cannot reroll any random outcome.
- Reopening the final report reads the stored results; it never recalculates random valuations.

**Save policy (Confirmed 2026-11-18, resolves `OP-GAME-11`):**

- One persistent save slot per game run. A manual save updates that same slot.
- The game is saved automatically after every successfully completed state-changing action, including each day transition.
- Rejected actions and incomplete transactions are never saved.
- There are no historical restore points within a run.
- Persistence is optional for headless batch simulations.
