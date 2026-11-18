# Implementation Roadmap

Phases are ordered by dependency. Phases 0-3 are complete; Phase 4 awaits the owner's Midjourney images.

## Phase 0 — Repository initialization (complete)

- [x] Create three private repositories
- [x] Write specifications and open parameter list
- [x] No engine, UI, agents, simulator, or news collection in this phase

## Phase 1 — Research and data (complete, 2026-11-17)

Delivered as content dataset v1.0.x (commits 29c82d1, 51a894e and the data-items resolution); all `OP-DATA-*` items resolved (`OP-DATA-01` to `03` adopt the recorded source registry, collection period and pipeline). Content dataset v1.0.1 is the initial production baseline.

Owner review (2026-11-18): 60/60 episodes reviewed; 56 approved without changes and 4 (`news-010`, `news-015`, `news-016`, `news-019`) revised in v1.0.2, wording only, then approved in final editorial review; all 60 episodes are fully approved. The commodity taxonomy and economic engine are retained. Record: `human_review` in `data/manifests/content_manifest.json` and `reports/EPISODE_REVIEW.md`.


- News collection and event deduplication
- Commodity selection and trade units
- Fictional country design and commodity assignment
- Initial prices, base inventory, supply-chain graph
- Resolve data-related open items (`OP-DATA-*`)

## Phase 2 — Rule freeze for engine

Resolved on 2026-11-17: `OP-ECON-10`, `OP-GAME-03`, `OP-EVAL-01`, `OP-GAME-08`, `OP-HOUSE-04`, `OP-HOUSE-05`, `OP-ECON-05` (see the Resolved section of [OPEN_PARAMETERS.md](OPEN_PARAMETERS.md)).

Resolved on 2026-11-17 (second batch): `OP-GAME-05`, `OP-GAME-06`, `OP-GAME-07`, `OP-ECON-13`, `OP-DATA-09`, `OP-REPO-01`, `OP-GAME-10`.

No open item is currently marked Blocking. Numeric Balance items are filled with initial guesses in config and tuned in Balance Lab.

## Phase 3 — Headless engine (complete, 2026-11-18, engine 0.1.0)

- [x] Deterministic engine with no UI dependency, seeded PCG64 with independent named streams (`industrial_merchant/`)
- [x] Full save/load of game state, including RNG stream states ([SAVE_FORMAT.md](SAVE_FORMAT.md))
- [x] Config loading and data validation, alternative parameter sets for Balance Lab
- [x] Price history storage, player observation log, privileged diagnostics
- [x] Engine interface for the labs ([ENGINE_API.md](ENGINE_API.md), [AGENT_LAB_HANDOFF.md](AGENT_LAB_HANDOFF.md))
- [x] Unit tests for formulas, bounds, and validation: 106 tests in 0.3.0 ([ENGINE_TEST_REPORT.md](../reports/ENGINE_TEST_REPORT.md)); Mac benchmark ([ENGINE_BENCHMARK.md](../reports/ENGINE_BENCHMARK.md))
- [x] Phase 1.1 (engine 0.2.0): structural rules resolved (OP-GAME-04/09/11, OP-SHIP-05, OP-BANK-02/04/05, OP-INS billing and basis, OP-HOUSE-02, no car sale). Numeric values are provisional Balance Lab baselines.
- [x] Phase 1.2 (engine 0.3.0): final structural rules (OP-SHIP-06, OP-CAR-03, OP-INS-01 base, OP-INS-03 model, OP-ECON-04/07/08/11, OP-GAME-13). No engine-level structural question remains open. Flip-2 / Termux not yet measured.

## Phase 4 — Content

- [x] Write 60 news episodes with structured effects (v1.0.x, `data/news/`)
- [x] Owner reviews the 60 episodes in `reports/EPISODE_REVIEW.md` (all approved, v1.0.2)
- [x] Prepare Midjourney prompts in the editorial cartoon style (v1.0.3, `prompts/midjourney/`)
- [x] Owner generated and approved news images 001-053 in Midjourney; imported to `assets/news/` and validated (2026-11-18, ASSET_SPEC §2.3)
- [ ] **Next:** news images 054-060 after the Midjourney allowance resets on 2026-12-10 (procedure: ASSET_SPEC §2.5; UI missing-image fallback: §2.4)

## Phase 5 — Agent Lab (next, awaiting owner authorization)

- Baseline agents and evaluation against the pinned engine

## Phase 6 — Balance Lab

- Monte Carlo rounds, parameter search, exploit checks
- Produce recommended parameters

## Phase 7 — UI and game build

- 8-bit pixel art UI, trading screen, price history popup, asset screens
- Offline build for itch.io

## Phase 8 — Release

- Playtesting, final balance pass, itch.io page and release

## Hardware

- Mac for development and data preparation.
- Flip-2 for local LLM content generation and CPU bulk experiments, starting after Phase 3 engine and lab code exist.
