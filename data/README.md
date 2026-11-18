# Content Data

Static data loaded by the engine at runtime (no LLM at runtime). Built by the pipeline in `scripts/` and checked by `scripts/validate/validate_data.py`. Formats follow `OP-DATA-09` (JSON, JSONL, JSON Schema). The layout below is confirmed (`OP-DATA-10`). Content dataset version: see `manifests/content_manifest.json` (`content_version`). Midjourney prompts derived from `news/episodes.jsonl` live in [`prompts/midjourney/`](../prompts/midjourney/) (ASSET_SPEC §2.2).

```
data/
  corpus/      articles.jsonl, event_clusters.jsonl, source_registry.json, collection_manifest.json, frequency_stats.json
  economy/     commodities.json, countries.json, country_markets.json, supply_chain.json, initial_parameters.json, commodity_ranking.json
  news/        episodes.jsonl, tier_1.json ... tier_4.json
  schemas/     JSON Schemas (draft 2020-12) for every data file above
  manifests/   content_manifest.json (file hashes), flip2_jobs.json, flip/ (prepared local-LLM job inputs)
  raw/         git-ignored cache of feed items and search metadata (may contain feed snippets; never committed)
```

## Rebuild

```bash
python3 scripts/corpus/collect_rss.py          # network: refresh the raw cache (robots.txt-checked, crawl-delay honoured)
scripts/run_pipeline.sh                         # offline: corpus -> ranking -> economy -> episodes -> flip package -> validation -> reports
```

The committed data was built from the raw cache collected on 2026-11-17. Because the raw cache is not committed, a fresh collection gives a different corpus. Episode sources are cited by article ID (a hash of the URL) or by URL, so they resolve as long as those records are collected again.

## Differences from the requested layout, and why

| Change | Reason |
|---|---|
| Added `corpus/frequency_stats.json` and `economy/commodity_ranking.json` | Keep the counts and the selection decision behind `commodities.json` traceable and reproducible. |
| Added `manifests/flip/` | Holds the prepared local-LLM inputs and project config referenced by `flip2_jobs.json`. |
| `flip2_jobs.json` targets node `flip1` | Flip-2 runs no LLM under the farm's policy; the file keeps the requested name and explains this. |
| Scripts grouped as `scripts/corpus`, `scripts/economy`, `scripts/news`, `scripts/flip`, `scripts/validate`, `scripts/reports` | One folder per pipeline stage. |
| Added `country_markets.json` field `available_from_tier` | Confirmed rule `OP-GAME-12` (GAME_SPEC §2.1): an early country starts trading a good only when a later country unlocks, so no good is ever open in a single market. |
| `reports/validation_results.json` | Machine-readable output of the validator, rendered into `DATA_VALIDATION_REPORT.md`. |

Structural sets (commodities, countries, markets, unlock structure, news targeting) are confirmed. Numeric values (`trading_unit`, base prices and stock, `base_k`, effect rates, directional mix, validator limits) are **baselines**: confirmed as Balance Lab's starting point and tunable by it. See the third resolved batch in `docs/OPEN_PARAMETERS.md`.
