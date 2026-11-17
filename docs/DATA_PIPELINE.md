# Data Pipeline

This document describes how commodity, country, price, inventory, and supply-chain data are derived. Execution of the pipeline (news collection and analysis) is a **later phase** and is not part of repository initialization.

## 1. Goals (Confirmed)

- Tradable commodities are industries and products that appear frequently in technology and economic news from major international outlets.
- Selection is based on news frequency.
- Duplicate articles covering the same event are merged into one event before counting.
- Countries A–F are fictional. Real country names are never used.
- Country product lists and market characteristics are modelled on real production, export, import, and industrial specialization patterns.
- Real economic scale is not reproduced; values are scaled down for gameplay.

## 2. Stages

### Stage 1 — News collection

- Collect technology and economic news articles from major international outlets.
- Record source, date, headline, and a short summary for each article. Do not store full copyrighted article text in the repository.

Resolved (structural):

- `OP-DATA-01` source list: [`data/corpus/source_registry.json`](../data/corpus/source_registry.json), the registry actually used, including the access policy and every excluded or unavailable outlet with its reason.
- `OP-DATA-02` collection period: as recorded in [`data/corpus/collection_manifest.json`](../data/corpus/collection_manifest.json) (declared window 2026-01-01 to 2026-11-17; RSS runs reached back to 2026-05-17; kept records span 2026-01-02 to 2026-11-17).
- `OP-DATA-03` collection method: the existing pipeline (`scripts/corpus/collect_rss.py`, `build_corpus.py`, `lexicon.py`): robots.txt-checked RSS and search-result metadata, relevance filtering, deduplication, event clustering and classification. Reports: `reports/NEWS_CORPUS_REPORT.md`.

### Stage 2 — Event deduplication

- Cluster articles that report the same real-world event.
- Each cluster counts as one event for frequency purposes.

### Stage 3 — Commodity extraction and selection

- Extract industrial goods and sectors mentioned in each event.
- Rank by event frequency.
- Select the final commodity list.

Resolved (structural): `OP-DATA-04` 24 commodities, `OP-DATA-05` the list in `data/economy/commodities.json`.

### Stage 4 — Trade units

- Define a trade unit per commodity (e.g. one container, one ton, one lot) so that prices and inventory scales are consistent across commodities.
- Every trade unit uses exactly one cargo capacity unit (`GAME_SPEC.md` §5). The trade unit definition is the only place real-world differences in size and weight are absorbed; there is no separate weight or volume system.

Resolved (baseline, tunable by Balance Lab): `OP-DATA-06` the current `trading_unit` per commodity.

### Stage 5 — Country design

- Design six fictional countries A–F.
- Assign each country its set of **registered** commodities (the only commodities that can be bought or sold there), and market characteristics (producer, importer, hub) based on real-world specialization patterns.
- Countries D, E, F unlock later in the game; their profiles should add new trading opportunities when they appear.
- Set a base market coefficient `K0[i,c]` for **each (country, commodity) pair** the country trades, not one value per country. A country can be a cheap producer of one commodity and an expensive importer of another.
- Every commodity must be traded in at least one country. The set of trading countries `T(i)` also defines which Day 60 prices enter final cargo valuation.
- Give each registered market an `available_from_tier` (GAME_SPEC §2.1). A commodity unlocks in the first tier where at least two of its markets are open, and no market for it opens earlier.
- Country names (resolves `OP-DATA-07`): A Arvenia, B Belvaria, C Corvantis, D Dalmora, E Estovia, F Feronica.

Resolved: `OP-DATA-08` the 108 registered markets and their `available_from_tier` structure (structural); per-market `base_stock` values are baseline. `K0[i,c]` values are baseline under `OP-ECON-06`.

### Stage 6 — Initial prices

- Estimate game-scale initial reference prices `P0[i]` per trade unit, guided by news and industry information.

### Stage 7 — Base inventory

- Set `B[i,c]` using heuristics based on the relative scale of real production and distribution.

### Stage 8 — Supply-chain graph

- Generate directed supply-chain relationships and weights `W[i,j]` using news and LLM industrial knowledge.
- Run validation (see [ECONOMIC_ALGORITHM.md](ECONOMIC_ALGORITHM.md) §7) before committing data.
- Record a short rationale per edge.

### Stage 9 — News episodes

- Write 60 fictional news episodes reconstructed from real news (see [CONTENT_SPEC.md](CONTENT_SPEC.md)).

## 3. Tooling and Hardware (Confirmed)

- **Mac:** development with Claude Code and data preparation.
- **Flip-2:** local LLM content generation, and later CPU-based bulk experiments.
- Nothing is deployed to Flip-2 in the initialization phase. Deployment happens after the engine and experiment code exist.

## 4. Outputs

All pipeline outputs are committed as static data files in this repository and loaded by the engine at runtime. The game never calls an LLM at runtime.

### 4.1 File formats (Confirmed, resolves `OP-DATA-09`)

| Format | Used for |
|---|---|
| **JSON** | Structured configuration and economic datasets: commodities, trade units, countries and registered commodities, base prices, base inventory, market coefficients, supply-chain weights, game parameters |
| **JSONL** | News corpus records (one collected article or event per line) and news episode collections (one episode per line) |
| **JSON Schema** | Validation of every JSON and JSONL file. Each data file type has a schema, and data must validate before it is committed or loaded |
| **CSV** | Optional only: human-readable exports and experiment summaries. CSV is never the source of truth for data the engine loads |

### 4.2 Layout

- Data files live under `data/` in this repository. `data/raw/` holds unprocessed collection output and is excluded from Git (already in `.gitignore`) because it may contain copyrighted article text.
- The sub-layout below is confirmed (resolves `OP-DATA-10`); details in [data/README.md](../data/README.md):

| Path | Contents | Format |
|---|---|---|
| `data/corpus/` | `articles.jsonl`, `event_clusters.jsonl`, `source_registry.json`, `collection_manifest.json`, `frequency_stats.json` | JSONL / JSON |
| `data/economy/` | `commodities.json`, `countries.json`, `country_markets.json`, `supply_chain.json`, `initial_parameters.json`, `commodity_ranking.json` | JSON |
| `data/news/` | `episodes.jsonl`, `tier_1.json` ... `tier_4.json` | JSONL / JSON |
| `data/schemas/` | One JSON Schema per data file type | JSON Schema |
| `data/manifests/` | `content_manifest.json` (file hashes), `flip2_jobs.json`, `flip/` (prepared local-LLM inputs) | JSON / JSONL |
| `data/raw/` | Collection cache, git-ignored | - |

Pipeline scripts live in `scripts/` (one folder per stage) and reports in `reports/`.

## 5. Provenance

Each output file records:

- Pipeline stage and date generated
- Source references (headline and outlet, not full text)
- Whether values were hand-adjusted after generation
