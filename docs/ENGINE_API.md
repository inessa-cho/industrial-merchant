# Engine API

Engine package: `industrial_merchant/` (Python ≥ 3.9, standard library only). Engine version `0.2.0` (changes: [ENGINE_CHANGELOG.md](ENGINE_CHANGELOG.md)). This is the concrete API asked for by `industrial-merchant-agent-lab/docs/ENGINE_INTERFACE.md`; it resolves that lab's `OP-IFACE-01` as **an in-process Python library**, with JSON-compatible inputs and outputs.

## 1. Layers

| Module | Role |
|---|---|
| `rules.py` | Structural rules from GAME_SPEC: 60 days, 3 moves per day, tier day bands, effects per tier, country unlock tiers and names, 24 commodities. Not configurable. |
| `config.py` | Tunable numbers. Economy parameters come from `data/economy/initial_parameters.json`; game-system parameters come from `config/game_config.json`; overrides are optional. Validated against `config/engine_config.schema.json`. |
| `content.py` | Loads and validates the approved dataset. Invalid content raises `ContentError`. |
| `rng.py` | PCG64 with seven named streams (§6). |
| `engine.py` | `Game`: all state and rules, the day-start economics, actions and final evaluation. |
| `interface.py` | `PlayerInterface`: the only object a standard agent should receive. |
| `privileged.py` | `DiagnosticAccess`: hidden state, for oracle agents, Balance Lab and tests. |
| `saves.py` | Atomic save files; `RunSave`, the single slot of a run, with per-action autosave. |
| `cli.py` | Development CLI (`python3 -m industrial_merchant`). |

## 2. Creating a game

```python
from industrial_merchant import Game, Config, Content, PlayerInterface

game = Game.new(master_seed=42)                       # approved dataset + default config
game = Game.new(42, overrides="params.json")          # Balance Lab parameter set (dict or JSON path)

cfg = Config.load(overrides={"bank": {"interest_rate_per_day": 0.004}})
content = Content.load(cfg)                           # load and validate once (about 8 ms)...
games = [Game(seed, cfg, content) for seed in range(1000)]   # ...then reuse it for each new game (about 0.4 ms)
```

- `master_seed` is a non-negative integer.
- Construction runs Day 1's start: the news is revealed and prices, coefficients and inventory are generated before any action (OP-GAME-03).
- `Content.load(cfg, content_dir=None, verify_manifest=True)` checks the SHA-256 of every file it loads against `data/manifests/content_manifest.json`. An edited or incompatible dataset is rejected unless `verify_manifest=False`, which tests use.
- Overrides are deep-merged (lists replace wholesale) and validated. Unknown keys are rejected.
- `content_overrides` can retune baseline numbers only: `commodity_base_price`, `market["A/steel"].base_k` and `.base_stock`, `effect_rate["news-001"]["memory_chips"]`, and `edge_weight["memory_chips>ai_servers"]`. It cannot add or remove markets, edges, targets or commodities. The retuned content then goes through the full validation (tier rate ranges, sanity threshold, and so on).

## 3. Player API (`PlayerInterface`, also on `Game`)

| Method | Returns |
|---|---|
| `observe(include_log=True, include_news_history=True)` | Fresh dict of everything the player can see now (§4). |
| `public_info()` | Static public information: countries, commodities, registered markets with `available_from_tier`, public rules (numeric baselines for start, ship, bank, insurance, house, car, plus a `structural` summary), RNG record. |
| `valid_actions()` | Actions that would succeed now, with parameter bounds, for example `{"type": "buy", "commodity": "steel", "min_quantity": 1, "max_quantity": 30, "price": 70.1}`. Empty once the game is finished. |
| `act(action)` | `ActionResult` (§5). |
| `end_day()` | Same as `act({"type": "end_day"})`. |
| `is_finished()` | True after Day 60 has been ended. |
| `final_report()` | The stored final report (§7), or `None` before then. |
| `observation_log(commodity=None)` | `{"A/steel": [{"day", "price", "inventory"}, ...]}` for markets the player has seen. |

Money in the API is in credits, as numbers with at most one decimal. Inside the engine it is held as integer tenths of a credit, so all arithmetic is exact.

## 4. Observation

```text
day, tier, days_total, phase, country, moves_left, moves_per_day, active_countries, unlocked_commodities
news:   {day, headline, body[3], image}
market: [{commodity, price, available, held, avg_purchase_price}]      current country, open markets only
registered_not_open: [{commodity, opens_in_tier}]                      current country
player: {cash, debt{principal, interest, total}, loan_headroom, cargo{cid: {quantity, avg_purchase_price}},
         cargo_used, capacity, capacity_free, ship{tier, capacity, value}, insurance{active, premium_next_move}, house, car}
news_history: [news of days 1..today]                                  optional
observation_log: {market: [{day, price, inventory}]}                   optional; dated, past and today
final_report                                                           only when finished
```

- Other countries' current prices and inventory never appear (OP-GAME-08). The log holds what was seen on arrival or at day start in that country, each entry labelled with its day. Revisiting a country on the same day refreshes that day's entry.
- News shows the headline and body only (OP-GAME-09 resolved). There are no effect rates, affected-commodity lists, episode IDs or future news, and `end_day` results do not name the next episode. `image` is the illustration file name the UI needs; see OP-GAME-13 (open) for the residual lookup risk.
- For fast agent loops, call `observe(include_log=False, include_news_history=False)` and fetch `observation_log()` only when needed. Building the full log dominates the cost of a scripted game (see `reports/ENGINE_BENCHMARK.md`).

## 5. Actions and results

| `type` | Parameters | Notes |
|---|---|---|
| `buy` / `sell` | `commodity`, `quantity` (int > 0) | Current country, open registered market only. Buying is limited by cash, local inventory and free capacity. Selling is allowed at zero inventory and adds to it. Uses no moves. |
| `travel` | `country` | Uses one of the day's 3 moves. Draws one transport-accident value. Charges the insurance premium if the policy is active, and that move is then covered. |
| `end_day` | - | Accrues interest. After Day 60 it computes the final report; otherwise it starts the next day. |
| `take_loan` / `repay_loan` | `amount` (credits, multiple of 0.1) | Available in every active country. Loan limit applies. Partial or full repayment, interest first. |
| `set_insurance` | `active` (bool) | A policy switch. A premium is charged on each move while it is on. |
| `upgrade_ship` | `tier` (> current) | Cost = new ship price − depreciated value of the current ship, never below 0. No downgrade, no sale. Atomic. |
| `buy_house` | `tier` | One house at a time. To replace a house, `sell_house` first. There is no upgrade action. |
| `sell_house` | - | Committed sale: one `house_resale` draw, revealed in the result, never redrawn. |
| `buy_car` / `upgrade_car` | `tier` | Cars cannot be sold. Upgrade credit follows `car.upgrade_trade_in` (OP-CAR-03 upgrade treatment open; default `depreciated_value`). |

`ActionResult.to_dict()` → `{"ok", "action", "error": null | {"code", "message"}, "details", "seq"}`.

Rejected actions change nothing: no cash, cargo, inventory, moves, debt, assets or RNG state. Every check runs before any mutation or random draw, and the tests verify this with property-based sequences.

Error codes: `unknown_action`, `game_finished`, `invalid_parameter`, `unknown_commodity`, `market_not_registered`, `market_not_open`, `insufficient_cash`, `insufficient_inventory`, `insufficient_capacity`, `insufficient_cargo`, `invalid_destination`, `country_locked`, `already_there`, `no_moves_left`, `insufficient_cash_for_premium`, `loan_limit_exceeded`, `nothing_to_repay`, `repay_exceeds_debt`, `invalid_tier`, `not_an_upgrade`, `already_owned`, `not_owned`. Removed actions (`upgrade_house`, `sell_car`, `sell_ship`) return `unknown_action`.

## 6. Economics and randomness, as implemented

Day start, run once per day in this order (ECONOMIC_ALGORITHM §2-§6):

1. Reveal the scheduled episode. `d` comes from its effects, and `s[i] = Σ_j W[i,j] d[j]` uses one step only.
2. For each commodity in `commodities.json` order, draw `r` from a truncated normal (`global_price_noise`, 1 draw). Then `P = clamp(P_prev × (1 + d + s + r), L·P0, U·P0)`. A multiplier ≤ 0 or a move beyond the sanity threshold raises `EngineError`; this is prevented at load.
3. For each of the 108 markets in fixed order (country, then commodity order), draw one `K` step (`country_market_variation`) and one `u` (`market_inventory`), whether or not the market is open, so the draw count per day is constant. For open markets:
   - `K = clamp(K_prev + N(0, step_sd), K0 (1 − dev), K0 (1 + dev))`, starting from `K0` when the market opens.
   - `Q = max(0, round_half_up(B (1 + u)))`.
   - `P_local = round(P × K)` to 0.1 credit below 100 and 1 credit from 100 up, half-up (`config.price_rounding`; OP-ECON-08 open).
4. The player observes their current country.

RNG `im-rng-1`: PCG XSL-RR 128/64, the same algorithm as `numpy.random.PCG64`, verified against the pcg-c reference vector.

- Stream seeds: `SHA-256(b"industrial-merchant/rng/v1/" + decimal(master_seed) + b"/" + stream_id)`. Bytes 0-15 give `initstate` and bytes 16-31 give `initseq`, followed by PCG reference seeding.
- Streams: `news_schedule`, `global_price_noise`, `country_market_variation`, `market_inventory`, `transport_accidents`, `house_resale`, `final_house_valuation`.
- Python's `hash()` is never used. A test pins the first output of a known stream, so the derivation cannot drift silently.
- News schedule: each tier's episode IDs, sorted, are shuffled with Fisher-Yates on the `news_schedule` stream, in tier order 1 to 4.

## 7. Final report

Computed once, when Day 60 is ended, and stored in the state. `final_report()` returns a copy; repeated calls, save/load and re-rendering never recalculate it or draw random values.

```text
net_worth, formula, components{cash, cargo, house, car, ship, debt}, components_deci_credits{..., net_worth}
cargo: [{commodity, quantity, countries (= T(i)), day60_prices{country: price}, mean_price, value}]
house{held, tier, purchase_price, a_final, value}, car{held, tier, value}, ship{tier, base_value, value},
debt{principal, interest, total}, totals{interest_paid, premiums_paid, compensation_received},
valuation_rule, master_seed, engine_version, content_version, config_fingerprint, rng
```

- Cargo is valued at the unweighted mean of Day 60 local prices over every registered market. Zero-inventory markets are included, the final country is not used, and nothing is force-sold. Each line's value is rounded half-up to 0.1. OP-EVAL-04 remains open and the rule is unchanged.

## 8. Privileged access (`DiagnosticAccess(game)`)

The following methods reveal hidden state, so agents that use them are oracle agents:

- `all_markets_today()`
- `reference_prices()`
- `market_coefficients()`
- `news_schedule()`
- `future_news()`
- `price_history()` (internal full history) and `price_history_jsonl()`
- `rng_states()`
- `transactions()`
- `state()`
- `snapshot()` (an independent copy for look-ahead)
- `day_snapshot()`
- `local_price(country, commodity)`

`Game.snapshot()`, `Game.to_dict()` and `Game.s` are also privileged.

`PlayerInterface` keeps the game in a private slot and exposes none of these. Python cannot technically stop a determined caller, so the separation is enforced by API design and by the information-boundary tests.

## 9. Persistence

`game.to_dict()` and `Game.from_dict(d)`, plus `saves.write_atomic`, `saves.read` and `RunSave`. See [SAVE_FORMAT.md](SAVE_FORMAT.md).

```python
from industrial_merchant import RunSave
game = RunSave("saves/run.json").attach(Game.new(42))   # interactive run: autosave after every successful action
game = RunSave("saves/run.json").load()                 # resume; attach again to keep autosaving
```

A plain `Game` does no file I/O. Batch simulations simply don't attach a `RunSave`.

## 10. Resolved rules and remaining provisional defaults

Resolved on 2026-11-18 and fixed in the engine (`rules.py`). These are not configurable; overrides that try to set them are rejected:

- start in Arvenia (OP-GAME-04);
- headline-and-body news (OP-GAME-09);
- one autosaved slot per run (OP-GAME-11);
- ship upgrade credit at depreciated value (OP-SHIP-05);
- banking in every active country, with daily compounding and partial or full repayment (OP-BANK-02/04/05);
- per-move premium and average-cost compensation (OP-INS-01 billing, OP-INS-04 basis, OP-INS-05);
- house replacement by sale then purchase (OP-HOUSE-02);
- no car sale (OP-CAR-03, sale part).

Still open, structural: the engine runs a provisional default until the owner decides.

| Item | Provisional default | Configurable |
|---|---|---|
| OP-SHIP-06 starting ship tier | tier 1 | `start.ship_tier` |
| OP-CAR-03 car upgrade treatment | credit the current car's depreciated value | `car.upgrade_trade_in`: `depreciated_value` / `none` |
| OP-INS-01 premium base | `premium_rate` × average purchase cost of all cargo carried on the move (0 with empty cargo) | rate only |
| OP-INS-03 loss model | `floor(quantity × loss_rate)` of every commodity held, on one accident draw per move | rate only |
| OP-ECON-04 bound scope | global `L` and `U` | values only |
| OP-ECON-07 K process | bounded random walk; `max_deviation_from_base` is a fraction of `K0` | values only |
| OP-ECON-08 price rounding | 0.1 below 100 credits, 1 from 100 up, half-up | `price_rounding` |
| OP-ECON-11 news and inventory | news does not change inventory | - |
| OP-GAME-13 image file name | the public news carries `news-NNN.png`, which identifies the episode | - |

Interpretation of a resolved rule: daily compounding is applied at each day end, Day 60 included, on principal plus accrued interest, rounded half-up to 0.1.

Numeric values are **provisional numerical baselines awaiting Balance Lab** (`config/game_config.json` and `data/economy/initial_parameters.json`). They include:

- starting cash 5,000;
- ship capacities 40/80/160/320 and prices 0/9,000/26,000/70,000;
- loan limit 10,000 and interest 0.5% a day;
- premium 2% and compensation 80%;
- accident chance 4% per move and loss 25%;
- house prices 12,000/35,000/90,000 and car prices 3,000/10,000/30,000;
- ship and car depreciation rates;
- the economy's drift, bounds, K variation, inventory variation and sanity threshold.

Do not change them for realism without a Balance Lab round.
