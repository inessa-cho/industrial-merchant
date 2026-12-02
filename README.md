# Industrial Merchant

A 60-day industrial commodity trading simulation with retro 8-bit pixel art.

Buy real industrial goods, ship them between fictional countries, and sell them where the news has pushed prices up. Each day brings one news event that moves prices directly and ripples through supply chains. After 60 days, your net worth is your score.

> **Status:** Headless engine 0.3.0 implemented, with all engine-level structural rules fixed ([`industrial_merchant/`](industrial_merchant/), [docs/ENGINE_API.md](docs/ENGINE_API.md)) on content dataset v1.0.3 (24 commodities, six fictional countries, 108 markets, 45 supply-chain edges, 60 approved news episodes in [`data/`](data/README.md)). No graphical UI yet.

## At a glance

| | |
|---|---|
| Genre | Industrial goods trading simulation (market / inventory / travel loop in the Dope Wars tradition) |
| Length | 60 in-game days |
| Countries | 6 fictional countries (A–F), unlocked progressively |
| News | 60 fictional, humorous news episodes, one per day |
| Language | English |
| Art | Retro 8-bit pixel art; news illustrations in a newspaper editorial cartoon style |
| Target platform | itch.io |
| Runtime | Fully offline; no LLM required at runtime |

## This repository

This is the **main repository** and the **single source of truth** for the game engine and economic model.

It contains (or will contain):

- Game and economic specifications (`docs/`)
- News and commodity content data
- The game engine (`industrial_merchant/`, done) and UI (later)
- The distributable game build

## Running the engine

Requires Python 3.9 or newer and nothing else: standard library only, offline, no GPU or LLM. It runs on macOS, Linux and Android Termux.

```bash
python3 -m industrial_merchant --seed 42                       # development CLI (type help)
python3 -m industrial_merchant --seed 42 --commands "news; market; buy steel 5; go B; sell steel 5; end"
python3 examples/headless_run.py --seeds 1 2 3                 # headless scripted games + replay check
python3 -m unittest discover -s tests -t tests                 # 106 engine tests
python3 -I scripts/validate/validate_data.py                   # 79 content checks
python3 bench/benchmark.py                                     # performance benchmark
```

Optional: run `pip install -e .` to install the package and an `industrial-merchant` command. The engine reads `data/` and `config/` from the checkout.

| Engine document | Contents |
|---|---|
| [ENGINE_API.md](docs/ENGINE_API.md) | Public API, actions and error codes, observation, final report, privileged access, provisional defaults for open items |
| [SAVE_FORMAT.md](docs/SAVE_FORMAT.md) | Versioned, atomic save files and slots |
| [AGENT_LAB_HANDOFF.md](docs/AGENT_LAB_HANDOFF.md) | How the labs pin, import and drive the engine |
| [ENGINE_TEST_REPORT.md](reports/ENGINE_TEST_REPORT.md), [ENGINE_BENCHMARK.md](reports/ENGINE_BENCHMARK.md) | Test coverage and Mac benchmark |

## Related repositories

| Repository | Purpose |
|---|---|
| `industrial-merchant` (this repo) | Specs, content data, engine, UI, release build |
| `industrial-merchant-agent-lab` | Virtual trader agents, strategy and route experiments |
| `industrial-merchant-balance-lab` | Monte Carlo balance simulation and parameter tuning history |

The lab repositories reference a specific engine version or Git commit of this repository. They do **not** re-implement the economic engine. See [docs/REPOSITORY_ARCHITECTURE.md](docs/REPOSITORY_ARCHITECTURE.md).

## Documentation

| Document | Contents |
|---|---|
| [GAME_SPEC.md](docs/GAME_SPEC.md) | Rules of play, progression, business systems, personal assets, final scoring |
| [ECONOMIC_ALGORITHM.md](docs/ECONOMIC_ALGORITHM.md) | Price, supply-chain, market coefficient, inventory, observation, valuation, and RNG model |
| [DATA_PIPELINE.md](docs/DATA_PIPELINE.md) | How commodities, countries, prices, and supply-chain weights are derived from news |
| [CONTENT_SPEC.md](docs/CONTENT_SPEC.md) | News episode format and structured effect data |
| [ASSET_SPEC.md](docs/ASSET_SPEC.md) | Pixel art and image asset requirements |
| [REPOSITORY_ARCHITECTURE.md](docs/REPOSITORY_ARCHITECTURE.md) | The three-repository structure and version-pinning rules |
| [IMPLEMENTATION_ROADMAP.md](docs/IMPLEMENTATION_ROADMAP.md) | Phased plan from spec to release |
| [OPEN_PARAMETERS.md](docs/OPEN_PARAMETERS.md) | Every undecided rule and balance parameter, in one place |

## Conventions in the specs

- **Confirmed** rules are fixed design decisions. Changing them requires an explicit spec revision.
- **Open** items are listed in [OPEN_PARAMETERS.md](docs/OPEN_PARAMETERS.md) with an ID (e.g. `OP-ECON-03`). Specs refer to these IDs instead of inventing values.

## License

- Source code (`industrial_merchant/`, `scripts/`, `tests/`, `bench/`, `examples/`, `data/schemas/`): [MIT](LICENSE).
- Game content (`data/news/`, design documents in `docs/`) and artwork (`assets/news/`, `prompts/`): all rights reserved.
- The news corpus in `data/corpus/` is a bibliographic index of third-party headlines and links, with no article text. See [NOTICE.md](NOTICE.md).

Resolves `OP-REPO-02` (2026-12-02).
