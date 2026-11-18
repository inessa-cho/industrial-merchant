# Agent Lab Handoff

How `industrial-merchant-agent-lab` (and Balance Lab) use the engine. The full API is in [ENGINE_API.md](ENGINE_API.md), and the requirements it answers are in `industrial-merchant-agent-lab/docs/ENGINE_INTERFACE.md`.

## 1. Pin and import

- Pin `industrial-merchant` to an exact, full commit hash (OP-REPO-01), for example as a Git submodule at `engine/` checked out at that hash. Do not copy the engine source.
- The engine needs only Python ≥ 3.9 and the standard library. No pip installs, network, GPU or LLM.
- Make it importable in one of two ways:

```bash
export PYTHONPATH=/path/to/industrial-merchant
```

```bash
pip install -e /path/to/industrial-merchant
```

The data files are read from the checkout (`data/`, `config/`), so use the checkout rather than a copied wheel.

```python
from industrial_merchant import Game, Config, Content, PlayerInterface, DiagnosticAccess, ENGINE_VERSION, rng_record
```

Record these in every run manifest:

- `git -C engine rev-parse HEAD` (the engine commit)
- `ENGINE_VERSION`
- `rng_record()`
- `Config.fingerprint`
- `Content.content_version`

## 2. Initialize and set seeds

```python
cfg = Config.load()                      # default parameters
content = Content.load(cfg)              # validated once
game = Game(master_seed=1234, config=cfg, content=content)
player = PlayerInterface(game)           # give ONLY this to a standard agent
```

- The master seed is any non-negative integer. The same seed, config and action sequence always give the same game.
- An agent's own randomness must come from its own seeded generator, never from the engine's streams (Agent Lab EXPERIMENT_SPEC §6). You can use `industrial_merchant.rng.PCG64.from_seed(...)` with your own seed derivation.

## 3. Observe, list actions and act

```python
obs = player.observe(include_log=False, include_news_history=False)   # fast path; dicts only, no terminal parsing
log = player.observation_log()                                          # dated past observations, when needed
for a in player.valid_actions():       # e.g. {"type": "buy", "commodity": "steel", "max_quantity": 30, "price": 70.1}
    ...
res = player.act({"type": "buy", "commodity": "steel", "quantity": 10})
if not res.ok:
    print(res.error_code, res.message)     # stable codes, listed in ENGINE_API §5
```

Action types: `buy`, `sell`, `travel`, `end_day`, `take_loan`, `repay_loan`, `set_insurance`, `upgrade_ship`, `buy_house`, `sell_house`, `buy_car`, `upgrade_car`. Rejected actions change nothing, including RNG state. There is no house upgrade (replace a house by `sell_house` then `buy_house`), no car sale and no ship sale.

The news in each observation is `{day, headline, body}`. Standard agents infer effects from the text and their own market observations. See §7a for what agents may and may not use.

## 4. Run a complete game

```python
while not player.is_finished():
    for action in my_agent.decide(player.observe(include_log=False)):
        player.act(action)
    player.end_day()                       # Day 60 is fully playable; ending it triggers scoring
report = player.final_report()            # identical on every call
```

`examples/headless_run.py` is a working example. It plays scripted games, records the action sequence and replays it to confirm the result reproduces exactly. `examples/scripted_policy.py` is a simple rule-based driver used by the tests, not an Agent Lab strategy.

## 5. Alternative balancing parameters

```python
cfg = Config.load(overrides="experiments/round-001/params.json")   # or a dict
content = Content.load(cfg)                                          # rejects invalid combinations; files on disk untouched
```

Overrides are deep-merged over `initial_parameters.json` (the `economy` section) and `config/game_config.json` (start, price_rounding, news, ship, bank, insurance, house, car, save). `content_overrides` retunes baseline content numbers: base prices, per-market `base_k` and `base_stock`, effect rates, and edge weights. Structure cannot be changed. Unknown keys and out-of-range values raise `ConfigError` or `ContentError`; nothing is clipped. The resolved parameters and their fingerprint travel inside saves and final reports.

## 6. Final evaluation

`final_report()` returns `net_worth` and its breakdown:

- `components` (in credits) and `components_deci_credits` (exact integers)
- cargo lines, each with the Day 60 price in every registered country and the mean used
- house with `a_final`, car, ship value, and debt (principal and interest)
- interest, premium and compensation totals
- seed, versions and RNG record

It becomes available only after Day 60 has been ended.

## 7. Privileged interfaces (oracle only)

Standard agents must not use any of the following:

- `DiagnosticAccess(game)`: all countries' live markets, reference prices, K, the future news order, the full price history, RNG states, state copies and snapshots
- `Game` itself: `game.s`, `game.snapshot()`, `game.to_dict()` / `Game.from_dict()` used for look-ahead or branching, and `game.rng`

Agents that use them are oracle agents and are reported separately (EXPERIMENT_SPEC §2). Give standard agents only `PlayerInterface`.

For per-day analysis logs, the lab harness, not the agent, can call `DiagnosticAccess(game).day_snapshot()` after each `end_day`, and `price_history_jsonl()` at the end.

## 7a. Information-access contract for standard agents (OP-GAME-13)

A standard (non-oracle) agent decides **only** from the public interfaces of `PlayerInterface`: `observe()`, `observation_log()`, `public_info()`, `valid_actions()`, `act()`, `end_day()`, `is_finished()` and `final_report()` (the last only after the game ends).

A standard agent must not:

1. Read the content dataset: anything under `data/`, including `data/news/episodes.jsonl`, `tier_*.json`, `data/economy/*` and `data/corpus/*`.
2. Read episode or image manifests: `data/manifests/*`, `prompts/midjourney/*` or the assets under `assets/news/`.
3. Look up news headlines or body text in the original dataset to find an episode's identity or effects.
4. Access hidden economic effects: direct effect rates, affected-commodity lists or supply-chain weights.
5. Access privileged engine state: `DiagnosticAccess`, `Game`, `game.s`, `snapshot()`, `to_dict()`/`from_dict()` used for look-ahead, or the UI-only `NewsPresentation`.
6. Access RNG state or future news, directly or indirectly.

The engine removes episode IDs and image metadata from every normal observation and action result. That prevents accidental exposure, but **Python interface separation is not a security sandbox**: in-process code can always read files or reach private attributes. The contract is enforced by code review and the lab's own rules, not by the engine. Agents that need hidden information are oracle agents and are reported separately (EXPERIMENT_SPEC §2).

The lab harness itself (not the agent) may use privileged access for logging and analysis: `DiagnosticAccess(game).day_snapshot()` and `price_history_jsonl()`.

## 8. Throughput (Mac M1, Python 3.15)

| Workload | Time |
|---|---|
| Content load and validation | about 8 ms, once per process |
| New game | about 0.4 ms |
| 60-day game, end-day only | about 26 ms |
| Scripted game (about 780 actions, 16 full observations a day) | about 170 ms, or 350 games a minute |
| Fast-path agent loop (`include_log=False`) | about 31 ms per game |

Peak Python allocation is about 1.4 MiB per game. Details are in `reports/ENGINE_BENCHMARK.md`. Flip-2 / Termux numbers have not been measured yet.

## 9. Rule status (engine 0.3.0)

- Every engine-level structural rule is fixed (ENGINE_API §10). Agents can rely on them:
  - start in Arvenia with a Tier 1 ship;
  - headline-and-body news;
  - upgrade credits for ships and cars, no sales;
  - per-move insurance on purchase cost and floor-based losses;
  - common price bounds, a random-walk `K`, fixed rounding, and no news effect on inventory.
- All numeric values are provisional Balance Lab baselines and will change. Read them from `public_info()["rules"]` rather than hard-coding them.
- Batch runs: don't attach a `RunSave`. The engine then writes nothing to disk.
