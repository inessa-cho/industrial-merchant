# Open Parameters and Undecided Rules

Every item here is **not yet decided**. Specs reference these IDs instead of inventing values. When an item is decided, move it to the **Resolved** section with the decision, date, and source (design decision or Balance Lab round ID), and update the relevant spec.

Status legend: **Blocking** = must be decided before engine implementation. **Balance** = decided through Balance Lab experiments. **Design** = design decision, not primarily numeric.

## Game rules

| ID | Item | Type |
|---|---|---|
| OP-GAME-01 | Can news target commodities of countries not yet active? | Design |
| OP-GAME-02 | Behaviour when news targets a commodity sold in no active country | Design |
| OP-GAME-03 | Does Day 1 start at base prices or after Day 1 news is applied? | Blocking |
| OP-GAME-04 | Starting country | Design |
| OP-GAME-05 | Can the player act on Day 60 before evaluation? (assumed yes) | Blocking |
| OP-GAME-06 | Cargo capacity in plain units or per-commodity volume weights | Blocking |
| OP-GAME-07 | Can a commodity be sold in a country that does not list it? | Blocking |
| OP-GAME-08 | Can the player see prices / inventory of countries other than the current one? | Blocking |
| OP-GAME-09 | How much of a news event's effect data (affected commodities, direction, size) is shown to the player | Design |

## Economy

| ID | Item | Type |
|---|---|---|
| OP-ECON-01 | Random drift `r` distribution and bounds | Balance |
| OP-ECON-02 | Allowed range of supply-chain weights `W` | Balance |
| OP-ECON-03 | Max outgoing supply-chain edges per commodity | Design |
| OP-ECON-04 | Price bound multipliers `L`, `U`; global or per commodity | Balance |
| OP-ECON-05 | Market coefficient `K` per country or per (country, commodity) | Blocking |
| OP-ECON-06 | Base `K` values | Balance |
| OP-ECON-07 | Daily `K` variation range and process | Balance |
| OP-ECON-08 | Price rounding rule | Design |
| OP-ECON-09 | Inventory variation `u` distribution and range | Balance |
| OP-ECON-10 | Effect of player sales on market inventory (and price, if any) | Blocking |
| OP-ECON-11 | Does news affect inventory as well as price? | Design |
| OP-ECON-12 | Single-day price change sanity threshold | Balance |
| OP-ECON-13 | RNG algorithm and sub-stream design | Blocking |

## Ship

| ID | Item | Type |
|---|---|---|
| OP-SHIP-01 | Tier count and cargo capacity per tier | Balance |
| OP-SHIP-02 | Upgrade cost per tier | Balance |
| OP-SHIP-03 | Asset base value per tier | Balance |
| OP-SHIP-04 | Depreciation rate and method | Balance |
| OP-SHIP-05 | Treatment of old ship value on upgrade | Design |
| OP-SHIP-06 | Starting ship tier | Design |

## Bank

| ID | Item | Type |
|---|---|---|
| OP-BANK-01 | Interest rate | Balance |
| OP-BANK-02 | Accrual frequency and compounding | Design |
| OP-BANK-03 | Loan limit | Balance |
| OP-BANK-04 | Partial repayment rules | Design |
| OP-BANK-05 | Bank available in every country? | Design |

## Insurance

| ID | Item | Type |
|---|---|---|
| OP-INS-01 | Premium and billing model | Balance |
| OP-INS-02 | Accident probability per move | Balance |
| OP-INS-03 | Loss rate when an accident occurs | Balance |
| OP-INS-04 | Compensation rate and price basis | Balance |
| OP-INS-05 | Coverage duration | Design |

## House

| ID | Item | Type |
|---|---|---|
| OP-HOUSE-01 | Tiers and prices | Balance |
| OP-HOUSE-02 | Upgrade treatment of current house | Design |
| OP-HOUSE-03 | Distribution within the ±20% range | Balance |
| OP-HOUSE-04 | When the sale value is drawn; visible before committing? | Blocking |
| OP-HOUSE-05 | Final evaluation reuses a drawn value or draws new | Blocking |
| OP-HOUSE-06 | Anti-exploit mechanism for repeated buy/sell | Balance |

## Car

| ID | Item | Type |
|---|---|---|
| OP-CAR-01 | Tiers and prices | Balance |
| OP-CAR-02 | Depreciation rate and method | Balance |
| OP-CAR-03 | Can cars be sold; upgrade treatment | Design |

## Evaluation

| ID | Item | Type |
|---|---|---|
| OP-EVAL-01 | Price basis for final cargo valuation | Blocking |
| OP-EVAL-02 | Starting cash | Balance |
| OP-EVAL-03 | Win / rank thresholds or leaderboard | Design |

## Data and content

| ID | Item | Type |
|---|---|---|
| OP-DATA-01 | News source list | Design |
| OP-DATA-02 | News collection period | Design |
| OP-DATA-03 | Collection method | Design |
| OP-DATA-04 | Number of commodities | Design |
| OP-DATA-05 | Final commodity list | Design |
| OP-DATA-06 | Trade unit per commodity | Design |
| OP-DATA-07 | Fictional country names and themes | Design |
| OP-DATA-08 | Commodity-to-country assignment | Design |
| OP-DATA-09 | Data file format and layout | Blocking |
| OP-CONTENT-01 | Direct change-rate range per band | Balance |
| OP-CONTENT-02 | Must news effects target active-country commodities? | Design |
| OP-CONTENT-03 | Minimum up/down mix per episode | Design |

## Assets

| ID | Item | Type |
|---|---|---|
| OP-ASSET-01 | News image resolution and aspect ratio | Design |
| OP-ASSET-02 | Image file format | Design |
| OP-ASSET-03 | Palette constraints | Design |
| OP-ASSET-04 | Post-processing of Midjourney output | Design |
| OP-ASSET-05 | Non-news asset list and sources | Design |
| OP-ASSET-06 | Audio scope | Design |
| OP-ASSET-07 | Include image prompt suggestions in episode data? | Design |

## Repository

| ID | Item | Type |
|---|---|---|
| OP-REPO-01 | Lab-to-engine pinning mechanism | Blocking |
| OP-REPO-02 | License | Design |

## Resolved

_None yet._
