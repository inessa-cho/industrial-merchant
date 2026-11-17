# Economic Algorithm

This document specifies the economic model. Structure is confirmed; numeric values are open and live in configuration files. See [OPEN_PARAMETERS.md](OPEN_PARAMETERS.md).

## 1. Notation

| Symbol | Meaning |
|---|---|
| `i, j` | Commodity index |
| `c` | Country index |
| `t` | Day index (1–60) |
| `P[i,t]` | Reference price of commodity `i` on day `t` |
| `P0[i]` | Initial reference price of commodity `i` |
| `d[i,t]` | Direct news effect on commodity `i` on day `t` |
| `s[i,t]` | Indirect supply-chain effect on commodity `i` on day `t` |
| `r[i,t]` | Small random drift for commodity `i` on day `t` |
| `W[i,j]` | Directed supply-chain weight: effect of commodity `j` on commodity `i` |
| `K[i,c,t]` | Market coefficient for the (country `c`, commodity `i`) pair on day `t` |
| `K0[i,c]` | Base market coefficient for the (country, commodity) pair |
| `T(i)` | Set of countries that normally trade commodity `i` |
| `B[i,c]` | Base inventory of commodity `i` in country `c` |
| `u[i,c,t]` | Daily random inventory change rate |
| `Q[i,c,t]` | Market inventory of commodity `i` in country `c` on day `t` |

## 2. Reference Price Update (Confirmed)

```
P[i,t+1] = P[i,t] × (1 + d[i,t] + s[i,t] + r[i,t])
```

- `d[i,t]` comes from the structured effect data of the day's news (see [CONTENT_SPEC.md](CONTENT_SPEC.md)). It is `0` for commodities the news does not directly affect.
- `r[i,t]` is a small seed-based random term. Its distribution and bounds are open: `OP-ECON-01`.

### 2.1 Day indexing and Day 1 (Confirmed, resolves `OP-GAME-03`)

- `P[i,0] = P0[i]` is the pre-game state. No trading happens at `t = 0`.
- `P[i,t]` for `t = 1..60` is the reference price in effect during day `t`.
- The effect terms used to move from `P[i,t]` to `P[i,t+1]` are those of the news revealed at the start of day `t+1`. In particular, Day 1's news, supply-chain effect, and random drift are applied to `P0` to produce `P[i,1]` before the player trades.
- Bounds (§4) and market coefficients (§5) are applied in the same day-start step, every day including Day 1.

## 3. Supply-Chain Effect (Confirmed)

```
s[i,t] = Σ_j W[i,j] × d[j,t]
```

- `W[i,j]` is directed: `W[i,j]` need not equal `W[j,i]`.
- `W[i,i] = 0`. A commodity's own news effect is carried only by `d`.
- **Only one propagation step** is applied in the initial implementation: `s` is computed from direct effects `d` only, never from other `s` values.
- Supply-chain relationships and weights are generated from news and LLM industrial knowledge during the data pipeline (see [DATA_PIPELINE.md](DATA_PIPELINE.md)), then frozen as data. They are not generated at runtime.

Open: `OP-ECON-02` allowed range of `W` values, `OP-ECON-03` maximum number of outgoing edges per commodity.

## 4. Price Bounds (Confirmed structure)

After each update, the reference price is clamped relative to its initial price:

```
P[i,t] = clamp(P[i,t], L × P0[i], U × P0[i])
```

Open: `OP-ECON-04` lower bound multiplier `L`, upper bound multiplier `U`, and whether they are global or per commodity.

## 5. Country Market Coefficient (Confirmed structure)

Country market coefficients create price differences for the same commodity across countries. The local price shown to the player is:

```
P_local[i,c,t] = P[i,t] × K[i,c,t]
```

- `K` is defined **per (country, commodity) pair** (resolves `OP-ECON-05`). It is not a single multiplier applied to a whole country. A country can be cheap for one commodity and expensive for another.
- `K[i,c,t]` exists only where country `c` trades commodity `i`.
- Each pair has a base value `K0[i,c]` derived from that country's production / import profile for that commodity (producers tend lower, importers tend higher).
- `K[i,c,t]` may vary day to day within a limited range around its base.
- The reference price bounds (§4) apply to `P[i,t]`; local prices `P_local` are not separately clamped unless `OP-ECON-04` decides otherwise.

Open: `OP-ECON-06` base `K0[i,c]` values, `OP-ECON-07` daily variation range and whether it is a bounded random walk or independent draws around the base, `OP-ECON-08` price rounding rule.

## 6. Market Inventory (Confirmed)

```
Q[i,c,t] = max(0, round(B[i,c] × (1 + u[i,c,t])))
```

- A fresh inventory is generated every day at day start.
- Revisiting a country on the same day does **not** reset inventory.
- Player purchases reduce `Q` for the rest of the day.
- Player sales increase the current country's `Q` by the quantity sold, for the rest of the day (resolves `OP-ECON-10`).
- Player trades never change prices. Prices change only at the day-start update.
- At the start of the next day, `Q` is regenerated from the formula above. Changes from player trades do not carry over.
- Commodities not sold in a country have no inventory there. (Whether the player can sell such a commodity there at all is `OP-GAME-07`.)

Within a day, for a given (country, commodity):

```
Q_available = Q[i,c,t] − (units bought by player today) + (units sold by player today)
```

Open: `OP-ECON-09` distribution and range of `u`, `OP-ECON-11` whether news affects inventory as well as price.

## 7. Validation (Confirmed)

The engine and data pipeline must reject or flag:

- News effects or supply-chain edges that reference non-existent commodities
- `W` values outside the configured range, or `W[i,i] ≠ 0`
- Multipliers where `1 + d + s + r ≤ 0`
- Single-day price changes beyond a configured sanity threshold (`OP-ECON-12`)
- Prices outside `[L × P0, U × P0]` after clamping (should be impossible; asserts engine correctness)
- Negative inventory
- A commodity that is traded in no country (it could never be valued at final evaluation)
- A market coefficient defined for a (country, commodity) pair the country does not trade

## 8. Randomness (Confirmed)

- All randomness is seed-based and reproducible.
- A single game seed deterministically produces the same news order, prices, inventories, coefficients, accidents, and asset valuations, given the same player actions.

- House resale adjustments and the final house adjustment are each drawn once and stored; they are never redrawn (see `GAME_SPEC.md` §8.1).

Open: `OP-ECON-13` RNG algorithm and sub-stream design. Recommendation for implementation: derive independent sub-streams per system (news order, price drift, market coefficient, inventory, accidents, house valuation) so that a player action in one system does not shift random values in another.

## 9. Price History and Observations (Confirmed)

- The engine stores reference price and per-country local price for every commodity for every elapsed day. This full history is internal: used for final evaluation, the labs, and oracle agents.
- Separately, the engine keeps the **player's observation log**: for each (country, commodity), the local prices and inventory the player saw and the day each was observed. A country is observed when the player is in it on a given day (resolves `OP-GAME-08`).
- The UI price history popup and all standard-agent observations are built from the observation log only.

## 10. Final Cargo Valuation (Confirmed, resolves `OP-EVAL-01`)

```
Pbar[i]  = mean over c ∈ T(i) of P_local[i,c,60]
V_cargo  = Σ_i q_i × Pbar[i]
```

- `T(i)`: countries that normally trade commodity `i`. Non-trading countries are excluded.
- Prices count even if that country's available inventory is zero.
- Unweighted arithmetic mean. The player's current country, maximum, and minimum prices are not used.
- No forced liquidation.

Full definition: `GAME_SPEC.md` §9.1.

## 11. Configuration (Confirmed)

All rates, bounds, and ranges in this document are loaded from configuration files, never hard-coded. The configuration file format and location are decided at engine implementation time.
