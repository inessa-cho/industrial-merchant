# Industrial Merchant

A 60-day industrial commodity trading simulation with retro 8-bit pixel art.

Buy real industrial goods, ship them between fictional countries, and sell them where the news has pushed prices up. Each day brings one news event that moves prices directly and ripples through supply chains. After 60 days, your net worth is your score.

> **Status:** Specification phase with first content data. A news corpus, 24 commodities, six fictional countries, a supply-chain graph and 60 news episodes are in [`data/`](data/README.md), with reports in [`reports/`](reports/). No engine or UI has been implemented yet.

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
- The game engine and UI
- The distributable game build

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

Not yet decided (`OP-REPO-02`). All rights reserved until a license is chosen.
