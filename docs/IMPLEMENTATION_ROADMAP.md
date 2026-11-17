# Implementation Roadmap

Phases are ordered by dependency. Only Phase 0 is in scope for repository initialization.

## Phase 0 — Repository initialization (current)

- [x] Create three private repositories
- [x] Write specifications and open parameter list
- [ ] No engine, UI, agents, simulator, or news collection in this phase

## Phase 1 — Research and data

- News collection and event deduplication
- Commodity selection and trade units
- Fictional country design and commodity assignment
- Initial prices, base inventory, supply-chain graph
- Resolve data-related open items (`OP-DATA-*`)

## Phase 2 — Rule freeze for engine

Resolve the open items that block engine implementation:

- `OP-ECON-10` market inventory effect of player sales
- `OP-GAME-03` Day 1 price state
- `OP-GAME-06` cargo capacity model
- `OP-EVAL-01` final cargo valuation price basis
- `OP-HOUSE-04`, `OP-HOUSE-05` house valuation timing
- `OP-ECON-05` market coefficient granularity
- `OP-REPO-01` lab pinning mechanism

## Phase 3 — Headless engine

- Deterministic, seed-based engine with no UI dependency
- Config loading and data validation
- Price history storage
- Engine interface for the labs
- Unit tests for formulas, bounds, and validation

## Phase 4 — Content

- Write 60 news episodes with structured effects
- Owner generates the 60 news images manually in Midjourney

## Phase 5 — Agent Lab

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
