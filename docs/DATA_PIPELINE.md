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

Open: `OP-DATA-01` source list, `OP-DATA-02` collection period, `OP-DATA-03` collection method.

### Stage 2 — Event deduplication

- Cluster articles that report the same real-world event.
- Each cluster counts as one event for frequency purposes.

### Stage 3 — Commodity extraction and selection

- Extract industrial goods and sectors mentioned in each event.
- Rank by event frequency.
- Select the final commodity list.

Open: `OP-DATA-04` number of commodities, `OP-DATA-05` final commodity list.

### Stage 4 — Trade units

- Define a trade unit per commodity (e.g. one container, one ton, one lot) so that prices and inventory scales are consistent across commodities.

Open: `OP-DATA-06` unit per commodity.

### Stage 5 — Country design

- Design six fictional countries A–F.
- Assign each country a set of commodities it sells, and market characteristics (producer, importer, hub) based on real-world specialization patterns.
- Countries D, E, F unlock later in the game; their profiles should add new trading opportunities when they appear.
- Set a base market coefficient `K0[i,c]` for **each (country, commodity) pair** the country trades, not one value per country. A country can be a cheap producer of one commodity and an expensive importer of another.
- Every commodity must be traded in at least one country. The set of trading countries `T(i)` also defines which Day 60 prices enter final cargo valuation.

Open: `OP-DATA-07` country names and themes, `OP-DATA-08` commodity-to-country assignment.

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

Open: `OP-DATA-09` data file format and directory layout.

## 5. Provenance

Each output file records:

- Pipeline stage and date generated
- Source references (headline and outlet, not full text)
- Whether values were hand-adjusted after generation
