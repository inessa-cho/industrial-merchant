# Open Parameters and Undecided Rules

Every item here is **not yet decided**. Specs reference these IDs instead of inventing values. When an item is decided, move it to the **Resolved** section with the decision, date, and source (design decision or Balance Lab round ID), and update the relevant spec.

Resolved items are of two kinds (see the third batch in **Resolved**):

- **Structural**: a fixed design rule or set (which goods, countries and markets exist and how they unlock). Changing it requires an explicit spec revision.
- **Baseline**: an adopted numerical starting value. Balance Lab may tune it through its normal reviewed process (REPOSITORY_ARCHITECTURE §4) without reopening the item; each accepted change cites its Balance Lab round ID.

Status legend: **Blocking** = must be decided before engine implementation. **Balance** = decided through Balance Lab experiments. **Design** = design decision, not primarily numeric.

Engine 0.1.0 (2026-11-18) needs a concrete rule for every system, so each open item it touches has a **provisional, switchable default** in `config/game_config.json` (listed in [ENGINE_API.md](ENGINE_API.md) §10). These defaults do not resolve the items below; each stays open until the owner decides it or Balance Lab evidence is accepted.

## Classification of open items (2026-11-18, engine 0.3.0)

Every open item has one class:

- **N**: provisional numerical baseline. The engine uses the value in config; Balance Lab tunes it.
- **S**: unresolved structural question needing the owner's approval. None remain at engine level as of engine 0.3.0; all were resolved in the sixth and seventh batches.
- **D**: deferred UI or asset decision, with no effect on the engine.
- **B**: Balance Lab investigation.

## Game rules

_No open engine-relevant game-rule items. OP-GAME-04, OP-GAME-09 and OP-GAME-11 were resolved in the sixth batch._

## Economy

| ID | Item | Type | Class |
|---|---|---|---|
| OP-ECON-01 | Random drift `r` distribution and bounds | Balance | N |
| OP-ECON-02 | Allowed range of supply-chain weights `W` | Balance | N |
| OP-ECON-03 | Max outgoing supply-chain edges per commodity (a content-validation limit, currently 5) | Design | N |
| OP-ECON-04 | Values of the common price-bound multipliers `L`, `U` (common scope resolved) | Balance | N |
| OP-ECON-07 | Daily `K` random-walk step size and deviation limit (the bounded-random-walk process is resolved) | Balance | N |
| OP-ECON-09 | Inventory variation `u` distribution and range | Balance | N |
| OP-ECON-12 | Single-day price change sanity threshold | Balance | N |

## Ship

| ID | Item | Type | Class |
|---|---|---|---|
| OP-SHIP-01 | Tier count and cargo capacity per tier | Balance | N |
| OP-SHIP-02 | Upgrade cost (new ship price) per tier | Balance | N |
| OP-SHIP-03 | Asset base value per tier | Balance | N |
| OP-SHIP-04 | Depreciation rate and method | Balance | N |

## Bank

| ID | Item | Type | Class |
|---|---|---|---|
| OP-BANK-01 | Interest rate | Balance | N |
| OP-BANK-03 | Loan limit | Balance | N |

## Insurance

| ID | Item | Type | Class |
|---|---|---|---|
| OP-INS-01 | Premium rate (billing per move and the purchase-cost base are resolved) | Balance | N |
| OP-INS-02 | Accident probability per move | Balance | N |
| OP-INS-03 | Loss rate when an accident occurs (the deterministic per-commodity floor model is resolved) | Balance | N |
| OP-INS-04 | Compensation rate (the price basis is resolved: average purchase cost) | Balance | N |

## House

| ID | Item | Type | Class |
|---|---|---|---|
| OP-HOUSE-01 | Tiers and prices | Balance | N |
| OP-HOUSE-03 | Distribution within the ±20% range (provisional: uniform) | Balance | N |
| OP-HOUSE-06 | Anti-exploit check for repeated buy/sell | Balance | B |

## Car

| ID | Item | Type | Class |
|---|---|---|---|
| OP-CAR-01 | Tiers and prices | Balance | N |
| OP-CAR-02 | Depreciation rate and method | Balance | N |

## Evaluation

| ID | Item | Type | Class |
|---|---|---|---|
| OP-EVAL-02 | Starting cash | Balance | N |
| OP-EVAL-03 | Win / rank thresholds or leaderboard (presentation; the score itself is fixed) | Design | D |
| OP-EVAL-04 | Day-60 buy-and-hold gap: cargo bought below the cross-country mean on Day 60 is valued at the mean. The valuation formula (OP-EVAL-01) stays unchanged; Balance Lab measures the magnitude and proposes a change only if it materially damages balance. | Balance | B |

## Data and content

_No open items; all resolved (see **Resolved**)._

## Assets

| ID | Item | Type | Class |
|---|---|---|---|
| OP-ASSET-01 | News image pixel resolution (aspect ratio fixed at 1:1, ASSET_SPEC §2.1) | Design | D |
| OP-ASSET-02 | Image file format | Design | D |
| OP-ASSET-03 | Palette constraints | Design | D |
| OP-ASSET-04 | Post-processing of Midjourney output (downscaling, clean-up) | Design | D |
| OP-ASSET-05 | Non-news asset list and sources | Design | D |
| OP-ASSET-06 | Audio scope | Design | D |

## Repository

_No open repository items. OP-REPO-02 was resolved on 2026-12-02 (see **Resolved**)._

## Balance Lab investigation items

Questions raised by the first content dataset (2026-11-17). They do not block engine work; Balance Lab measures them against the pinned engine and proposes changes only with evidence.

| ID | Item | Type |
|---|---|---|
| OP-BAL-01 | Directional bias of copper and steel: in the 60 episodes copper rises in 10 of 11 direct effects and steel in 14 of 19 (`reports/EPISODE_SELECTION_REPORT.md`). Measure whether this makes them predictable one-way bets. | Balance |
| OP-BAL-02 | Profit per cargo slot across low-price and high-price goods (22-520 credits per unit under the one-unit-one-slot rule, OP-GAME-06). Check that cheap goods stay worth carrying. | Balance |
| OP-BAL-03 | Late-game dominance: whether tier-4 goods (chipmaking equipment, power transformers, humanoid and construction machinery) crowd out every earlier good once Feronica opens. | Balance |
| OP-BAL-04 | Strength of indirect supply-chain effects (45 edges, largest single-episode ripple 0.045 against a 0.15 cap). Check whether ripples are noticeable enough to matter or need stronger weights (relates to OP-ECON-02). | Balance |
| OP-BAL-05 | Day 60 cargo valuation gap. Tracked as **OP-EVAL-04**; listed here so all content-dataset balance questions are in one place. | Balance |
| OP-BAL-06 | Small-position accident losses. The loss is `floor(quantity × loss_rate)` per commodity, so a position below `1 / loss_rate` units (4 at the 25% baseline) loses nothing. Spreading cargo across many small positions may reduce or eliminate accident losses. Measure whether this becomes a dominant or exploitable strategy. The loss algorithm stays unchanged in this phase (OP-INS-03 resolved). | Balance |
| OP-BAL-07 | Ship upgrade credit and capital compounding. After the OP-SHIP-05 credit rule (engine 0.2.0), the reference seed-0 scripted game rose from 24,201 to 515,866 final net worth; the first divergence was the Day 5 upgrade credit (2,952). This is not necessarily a defect, and one seed is not evidence of imbalance. Investigate early upgrade timing, capital accumulation and reinvestment, growth in trading volume, whether early upgrades create dominant strategies, the net worth distribution across many seeds, and sensitivity to ship prices, capacities and starting capital. The rule and its numbers stay unchanged in this phase. | Balance |

## Resolved

All resolved 2026-11-17 by design decision of the project owner.

| ID | Decision | Spec |
|---|---|---|
| OP-GAME-03 | Day 1 starts from initial base prices `P0`; Day 1 news, supply-chain, and random effects are applied before the player trades. | GAME_SPEC §3, ECONOMIC_ALGORITHM §2.1 |
| OP-GAME-08 | No remote viewing of other countries' current prices or inventory; the player must travel there. Previously observed prices may be retained, labelled with the observation day. Standard agents obey the same constraint. | GAME_SPEC §3.1, §6; ECONOMIC_ALGORITHM §9 |
| OP-ECON-05 | Market coefficients are defined per (country, commodity) pair, not one multiplier per country. | ECONOMIC_ALGORITHM §5 |
| OP-ECON-10 | Player sales increase the current country's available inventory by the quantity sold. Inventory is regenerated at the start of the next day. | GAME_SPEC §5, ECONOMIC_ALGORITHM §6 |
| OP-HOUSE-04 | Resale value is determined once when the player commits to selling, by a seeded adjustment in [−20%, +20%] of purchase price. No cancel or reroll after reveal. | GAME_SPEC §8.1 |
| OP-HOUSE-05 | Final house valuation uses a single seeded adjustment in [−20%, +20%], drawn once and stored. Reopening the final report never rerolls it. | GAME_SPEC §8.1 |
| OP-EVAL-01 | Cargo is valued at the unweighted arithmetic mean of Day 60 local prices across all countries that normally trade each commodity (zero-inventory markets included, non-trading countries excluded), times remaining quantity, summed. Not based on current country, max, or min price. No forced liquidation. | GAME_SPEC §9.1, ECONOMIC_ALGORITHM §10 |
| OP-GAME-05 | Day 60 is a normal playable day (trade, up to 3 moves, asset management). Final scoring happens after the player ends Day 60. | GAME_SPEC §3.2 |
| OP-GAME-06 | Cargo capacity uses abstract trading units: one commodity unit uses one capacity unit. No weight or volume system; trade unit definitions absorb real-world differences. | GAME_SPEC §5, DATA_PIPELINE Stage 4 |
| OP-GAME-07 | A commodity can be bought or sold only where it is registered. Zero inventory does not prevent selling a registered commodity; sales add to local inventory. | GAME_SPEC §5, ECONOMIC_ALGORITHM §6 |
| OP-ECON-13 | Seeded PCG64 with independent streams (news_schedule, global_price_noise, country_market_variation, market_inventory, transport_accidents, house_resale, final_house_valuation), derived from the master seed by stable identifiers, never Python's built-in `hash()`. RNG implementation and version are recorded. | ECONOMIC_ALGORITHM §8.1 |
| OP-DATA-09 | JSON for configuration and economic datasets, JSONL for news corpus records and episode collections, JSON Schema for validation, CSV only for optional exports and experiment summaries. | DATA_PIPELINE §4.1, CONTENT_SPEC §3 |
| OP-REPO-01 | Labs pin the engine to an exact Git commit hash, recorded in every experiment manifest; Balance Lab also records the exact Agent Lab commit when agents are used. No engine duplication. | REPOSITORY_ARCHITECTURE §3 |
| OP-GAME-12 | Progressive market opening: each country has a fixed list of registered commodities, and each registered (country, commodity) market has an `available_from_tier`. A market opens when both its country is active and that tier is reached. Existing countries therefore start trading some goods only when a later country unlocks (for example Arvenia starts trading lithium when Dalmora opens in tier 2). A commodity's unlock tier is the first tier in which at least two markets are open, and no market opens earlier. | GAME_SPEC §2.1, §5; ECONOMIC_ALGORITHM §5, §6; DATA_PIPELINE Stage 5 |
| OP-DATA-07 | Fictional country names: A Arvenia, B Belvaria, C Corvantis, D Dalmora, E Estovia, F Feronica. Themes and specializations as in `data/economy/countries.json`. | DATA_PIPELINE Stage 5 |
| OP-DATA-10 | The `data/` layout of the first data commit is adopted: `corpus/`, `economy/`, `news/`, `schemas/` (one JSON Schema per data file type), `manifests/`, and git-ignored `raw/`. | DATA_PIPELINE §4.2, data/README.md |
| OP-CONTENT-04 | The validated episode record (`data/schemas/episode.schema.json`) is the canonical episode format; CONTENT_SPEC's provisional field names are retired. | CONTENT_SPEC §3 |
| OP-GAME-10 | Save/load preserves the complete game state, including all RNG stream states, observations, moves left, inventory, assets, debt, news schedule, and finalized outcomes. Same state + same action = same result. The final report never recalculates random valuations. | GAME_SPEC §11, ECONOMIC_ALGORITHM §12 |

### Resolved 2026-11-17, third batch: data and content (content dataset v1.0.x accepted as the initial production dataset)

| ID | Kind | Decision | Balance Lab may tune | Spec / data |
|---|---|---|---|---|
| OP-DATA-04 | Structural | 24 tradable commodities. | No (count is fixed) | DATA_PIPELINE Stage 3 |
| OP-DATA-05 | Structural | The commodity list in `data/economy/commodities.json` (selection method in `reports/COMMODITY_RANKING.md`). | No (membership is fixed) | DATA_PIPELINE Stage 3 |
| OP-DATA-06 | Baseline | Current `trading_unit` per commodity, with the matching `estimated_base_price` and `estimated_base_stock`. | Yes: unit size, base price and base stock | DATA_PIPELINE Stage 4, `commodities.json` |
| OP-DATA-07 | Structural | Reconfirmed: A Arvenia, B Belvaria, C Corvantis, D Dalmora, E Estovia, F Feronica (first recorded in the second batch above). | No | DATA_PIPELINE Stage 5 |
| OP-DATA-08 | Structural | The 108 registered (country, commodity) markets, their roles and their `available_from_tier` unlock structure (OP-GAME-12). | Structure: no. Numeric `base_stock` per market: yes (baseline) | DATA_PIPELINE Stage 5, `country_markets.json` |
| OP-ECON-06 | Baseline | Current `base_k` = `K0[i,c]` per market (0.76-1.28 by role). | Yes: every value and the role ranges | ECONOMIC_ALGORITHM §5, `country_markets.json` |
| OP-CONTENT-01 | Baseline | Direct-effect magnitude per tier within 0.05-0.18 / 0.22 / 0.25 / 0.28 for tiers 1-4, and the current per-episode rates. | Yes: the ranges and each episode's rate | CONTENT_SPEC §3, `initial_parameters.json` `news.direct_rate_range_by_tier` |
| OP-CONTENT-02 | Structural | An episode affects exactly 3/4/5/6 distinct commodities (tiers 1-4), and only commodities open in at least two markets in its tier. Text names only countries active in that tier. | No | CONTENT_SPEC §3 |
| OP-CONTENT-03 | Baseline | Tier 1 may be one-directional; tiers 2-4 have at least one rising and one falling effect. The current per-commodity up/down distribution is the starting point. | Yes: the minimum mix and the direction of individual effects | CONTENT_SPEC §3, `initial_parameters.json` `news.min_effects_per_direction_by_tier` |

Baseline numeric limits used by the validator (K spread, share cap, minimum open markets, rate ranges, ripple cap) live in `data/economy/initial_parameters.json`, so Balance Lab can change them without code changes. OP-BAL-01 to 05 stay open.

### Resolved 2026-11-17, fourth batch: corpus provenance and news targeting (content dataset v1.0.1 accepted as the initial production baseline)

| ID | Kind | Decision | Balance Lab may tune | Spec / data |
|---|---|---|---|---|
| OP-DATA-01 | Structural | The source list is the registry actually used for the finalized corpus: `data/corpus/source_registry.json` (31 direct RSS sources, 3 search-metadata-only outlets, 8 excluded and 1 unavailable outlet, each with its access reason). | No | DATA_PIPELINE Stage 1 |
| OP-DATA-02 | Structural | The collection period is the one recorded in `data/corpus/collection_manifest.json`: declared window 2026-01-01 to 2026-11-17; RSS collection runs on 2026-11-17 reached back to 2026-05-17; kept records span 2026-01-02 to 2026-11-17 (per-source coverage in the manifest). | No | DATA_PIPELINE Stage 1 |
| OP-DATA-03 | Structural | The collection method is the existing pipeline: robots.txt-checked RSS metadata plus search-result metadata (`scripts/corpus/collect_rss.py`), relevance filtering, deduplication, event clustering and classification (`build_corpus.py`, `lexicon.py`), reproducible with `scripts/run_pipeline.sh`. | No | DATA_PIPELINE Stages 1-3 |
| OP-GAME-01 | Structural | News may directly target only commodities unlocked in the current tier (`unlock_tier` <= episode tier). Country-specific events may refer only to countries active in that tier. An unlocked commodity stays eligible even if it is also registered in a country that has not unlocked yet. | No | GAME_SPEC §2.2, CONTENT_SPEC §3 |
| OP-GAME-02 | Structural | Episodes that break the OP-GAME-01 rules are rejected by dataset validation (`validate_data.py`) and by the engine's data loader. Invalid targets are never repaired, dropped or substituted at runtime. | No | GAME_SPEC §2.2, ECONOMIC_ALGORITHM §7 |

### Resolved 2026-11-18, fifth batch: news illustration style and prompts (content dataset v1.0.3)

| ID | Kind | Decision | Balance Lab may tune | Spec / data |
|---|---|---|---|---|
| OP-ASSET-07 | Structural | Yes. Each episode carries one complete Midjourney prompt in `image_prompt_suggestion` (thumbnail subject plus the shared editorial-cartoon style suffix); the human-readable and tracking copies live in `prompts/midjourney/`. | No | ASSET_SPEC §2.2 |
| (style) | Structural | News illustrations use a simple newspaper editorial cartoon spot style at 1:1, replacing retro 8-bit pixel art for news images only. The game UI stays 8-bit. | No | ASSET_SPEC §1, §2.1 |

### Resolved 2026-11-18, sixth batch: structural game rules (engine 0.2.0)

| ID | Kind | Decision | Balance Lab may tune | Spec |
|---|---|---|---|---|
| OP-GAME-04 | Structural | The player starts in Arvenia (A). | No | GAME_SPEC §3.2 |
| OP-GAME-09 | Structural | Players and standard agents see the news headline and body only. No effect rates, affected-commodity lists, future news or internal calculations. | No | GAME_SPEC §5 |
| OP-GAME-11 | Structural | One persistent save slot per run; a manual save updates it. Autosave after every successful action and day transition. Rejected or incomplete actions are never saved. No historical restore points. Persistence is optional for headless batches. | No | GAME_SPEC §11, SAVE_FORMAT.md |
| OP-SHIP-05 | Structural | Upgrading credits the current ship's depreciated value, using the same model as final valuation, toward the new ship's price; never paid out; atomic. No ship sale or downgrade. | No (the depreciation numbers in OP-SHIP-04 are tunable) | GAME_SPEC §7.1 |
| OP-BANK-02 | Structural | Interest compounds daily. | Rate: yes (OP-BANK-01) | GAME_SPEC §7.2 |
| OP-BANK-04 | Structural | Partial and full repayment are permitted. | Minimum repayment: yes | GAME_SPEC §7.2 |
| OP-BANK-05 | Structural | Banking is available in every active country. | No | GAME_SPEC §7.2 |
| OP-INS-01 (billing) | Structural | The premium is charged per country move while insurance is active. The premium base remains open (S). | Premium rate: yes | GAME_SPEC §7.3 |
| OP-INS-04 (basis) | Structural | Compensation is based on the average purchase cost of the lost cargo × compensation rate. | Compensation rate: yes | GAME_SPEC §7.3 |
| OP-INS-05 | Structural | Coverage applies to each move made while insurance is active. | No | GAME_SPEC §7.3 |
| OP-HOUSE-02 | Structural | No special upgrade rule. Replacing a house means selling it under the resale rule, then buying at full price. One house at a time. | No | GAME_SPEC §8.1 |
| OP-CAR-03 (sale) | Structural | Cars cannot be sold; their depreciated value counts in net worth. The upgrade treatment remains open (S). | No | GAME_SPEC §8.2 |

### Resolved 2026-11-18, seventh batch: final structural rules (engine 0.3.0)

| ID | Kind | Decision | Balance Lab may tune | Spec |
|---|---|---|---|---|
| OP-SHIP-06 | Structural | The player always starts with a Tier 1 ship. | Its capacity and value: yes (OP-SHIP-01, OP-SHIP-03) | GAME_SPEC §7.1 |
| OP-CAR-03 (upgrade) | Structural | A car upgrade credits the current car's depreciated value, using the final-valuation model, toward the new car's price. Never paid out; atomic. No standalone car sale. | Depreciation numbers: yes (OP-CAR-02) | GAME_SPEC §8.2 |
| OP-INS-01 (base) | Structural | Premium = premium rate × total purchase-cost basis of the cargo carried on the move. Never current market value. | Rate: yes | GAME_SPEC §7.3 |
| OP-INS-03 (model) | Structural | Accident loss = `floor(quantity × loss_rate)` for each commodity held, deterministic; no random commodity selection. Small-position effect tracked as OP-BAL-06. | Loss rate: yes | GAME_SPEC §7.3 |
| OP-ECON-04 (scope) | Structural | One common `L` and `U` for all commodities. | Values: yes | ECONOMIC_ALGORITHM §4 |
| OP-ECON-07 (process) | Structural | `K` follows a bounded random walk around `K0`, with bounds relative to `K0`. No independent daily draws. | Step size and bounds: yes | ECONOMIC_ALGORITHM §5 |
| OP-ECON-08 | Structural | Local price = `P × K`, rounded once: below 100 credits to 0.1, from 100 up to 1, ties half-up, minimum 0.1. | No | ECONOMIC_ALGORITHM §5 |
| OP-ECON-11 | Structural | News affects prices only, never inventory directly. | No | ECONOMIC_ALGORITHM §6 |
| OP-GAME-13 | Structural | Normal observations, news history, action results and day-transition results carry no episode IDs or image metadata. The UI gets illustration paths from a separate presentation adapter that exposes no economic data. Normal agents may use only the public observation and action interfaces; the handoff forbids reading the dataset files. | No | ENGINE_API §4, §8; AGENT_LAB_HANDOFF §7 |

### Resolved 2026-12-02: repository license

Decision of the project owner, made while preparing the repository for public release.

| ID | Decision | Spec |
|---|---|---|
| OP-REPO-02 | Source code is MIT-licensed. Game content (`data/news/`, design documents) and artwork (`assets/news/`, `prompts/`) remain all rights reserved. Third-party headlines and links in `data/corpus/` are cited as a bibliographic index with no article text (NOTICE.md). | LICENSE, NOTICE.md |
