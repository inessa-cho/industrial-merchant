# Engine Test Report

Engine 0.2.0 (structural rules resolved, see docs/ENGINE_CHANGELOG.md), content dataset v1.0.3, run on 2026-11-18. Tests use only the standard library (`unittest`), so no pytest or hypothesis is needed and the suite runs unchanged on Termux:

```bash
python3 -m unittest discover -s tests -t tests
```

## Result

**94 tests, 0 failures, 0 errors.** The suite took about 12 s on an Apple M1.

| Interpreter | Result |
|---|---|
| arm64, Python 3.15.2 | 94/94 OK |
| arm64, Python 3.13.7 | 94/94 OK |
| arm64, Python 3.11.9 | 94/94 OK |
| arm64, Python 3.9.6 | 94/94 OK |
| x86_64 (Rosetta), Python 3.11.3 | 94/94 OK |
| Content validation, `scripts/validate/validate_data.py` | 79/79 PASS |

## Coverage by module

| Module | Tests | What is checked |
|---|---|---|
| `test_rng.py` | 11 | PCG64 output equals the pcg-c reference vector. Pinned stream derivation. Streams and seeds differ. No built-in `hash()` (AST scan). State round-trip. Distribution ranges and moments. Fisher-Yates permutation. Travel and accidents leave the price, K and inventory streams untouched. Every day consumes a fixed number of draws (24, 108 and 108) in every tier. |
| `test_content.py` | 14 | The approved dataset loads (24/6/108/45/60; 14/17/20/24 unlocked; 30/10/10/10 episodes). Loading never modifies data, prompts or config files (SHA-256 before and after). Edited files are rejected through the manifest. Rejections cover schema violations, unknown references, markets opening before their country, a commodity opening in a single market, a wrong `unlock_tier`, locked news targets, inactive country names, wrong effect counts, direction/sign mismatches, missing episodes, `W[i,i]`, out-of-range weights and renamed countries. Alternative configs apply in memory; invalid overrides and structural overrides are rejected; overrides that break tier rate ranges or the sanity threshold are rejected, never clipped. |
| `test_progression.py` | 9 | All 60 days and no Day 61. Tiers change on days 31, 41 and 51. Active countries and unlocked commodities by day. Open markets equal the `available_from_tier` rule on 8 sample days. Arvenia lithium opens with Dalmora. D, E and F unlock on time. 3 moves a day, with no carry-over. Trading uses no moves. Day 60 trading and travel, then scoring; actions after the end are rejected. News is shuffled within bands only and is reproducible. Day 1 news is applied before trading. |
| `test_economy.py` | 9 | Independent recomputation of all 24 reference prices on all 60 days (exact float equality). With noise removed, every move equals `d + s` exactly, for one-step propagation; indirect-only moves occur, and a second step would have changed results. Negative weights appear only on `complement_demand_drag` edges. Price bounds clamp (forced with tight `L`/`U`). Local price = rounded `P × K` with K inside its band. Country price differences follow the per-pair `K0`. Inventory equals the formula on the `market_inventory` stream and refreshes daily. Buy/sell conservation. Selling into a zero-inventory market. Same-day revisits change nothing. |
| `test_transactions.py` | 22 | Banking in every active country with partial and full repayment; the removed `available_countries` override is rejected. The ship upgrade credit equals the depreciated value (same model as `V_ship`), the cost and the final ship value are recomputed, a rejected upgrade is atomic, and a credit above the price is never paid out. House replacement: `upgrade_house` is unknown, a second purchase is rejected without a draw, sell then buy uses the stream's `a`, the full new price is recorded, and the sale stays committed after save/load. Cars: `sell_car` is unknown and the depreciated car value is in the final report. Rejections with byte-identical state: insufficient cash, capacity, inventory or cargo; locked, unregistered and unknown markets; bad parameters. Every listed valid action succeeds. Daily compound interest (exact Decimal recomputation), interest-first repayment, loan limit and bank availability. Ship upgrades: tier skipping, no downgrade, no sale, insufficient cash, linear depreciation. Accidents with and without insurance (exact loss, premium and compensation). Accident draws match the stream. An unpayable premium blocks the move atomically. House resale (`a` from the stream, value, cannot be undone), upgrade modes, and a final valuation drawn once. Car declining-balance depreciation, sale permission and trade-in. Property-based run: 15 games × up to 300 random valid and invalid actions, checking atomic rejection, cash ≥ 0, cargo ≤ capacity, inventory ≥ 0, non-negative debt, exact cash flow per trade, and `available = generated − bought + sold` for every market. |
| `test_information.py` | 7 | The news object is exactly `{day, headline, body, image}`: no effects, rates, directions, episode IDs or future headlines in the observation or in `end_day` results, and the removed visibility switch is rejected. Observations show only the current country's markets, with no other country's market key and no hidden fields (reference prices, K, schedule, history, RNG). The observation log is dated and limited to visited countries. Inventory in the log reflects trades. `PlayerInterface` exposes exactly the 8 player methods, has no game attribute and accepts no new attributes. `DiagnosticAccess` is separate and returns copies. News visibility modes. News history covers past days only. |
| `test_final.py` | 4 | Cross-country mean valuation recomputed with Fractions; the final country is ignored; no forced liquidation; debt deducted; ship value included; the formula identity holds. A market bought out on Day 60 still counts; unregistered countries are excluded. The report is immutable, returned as a copy, and identical after save/load. A game without house or car scores them at 0. |
| `test_saves_determinism.py` | 14 | Single slot: after each successful action the slot equals the in-memory state and RNG streams; rejected actions leave the file byte-identical; one file only, and a manual save overwrites it. Crash and resume from the autosave equals the uninterrupted game, final report included. A plain `Game` writes no files. Same seed and actions give the same full state and report. Recorded action replay. Different seeds differ. A fresh content load gives an identical game. Save, JSON, load and continue at four cut points equals the uninterrupted game; a mid-day save keeps market state. Slots, autosave after `end_day`, no stray temp files. A failed write leaves the old file intact. Saving inside an action is refused. Incompatible saves are rejected (format, version, RNG, content fingerprint, config fingerprint). Saves record their versions. A scripted CLI session works. |
| `test_portability.py` | 4 | Golden full-state hash and net worth of a scripted game (seed 0), updated for 0.2.0 after verifying that the only cause is the new ship upgrade credit (the first 49 transactions are identical). Golden variate bits. The portable `inv_cdf`, `cdf` and `ln` agree with CPython within 1e-13, 1e-15 and 1e-15. The engine uses no platform `math` functions other than `frexp`, `sqrt` and `isfinite`, and does not import `statistics` or `random`. |

## Not covered or limitations

- Flip-2 / Termux has not been run. `test_portability.py` is the acceptance check to run there first.
- The tests check rules and invariants, not balance. Net worth across seeds varies widely under the scripted driver. That is a Balance Lab question; see the OP-BAL items, which remain open.
- The CLI is covered by one scripted session. Interactive terminal input is not exercised.
