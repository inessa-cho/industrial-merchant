# Data Validation Report

Generated from `reports/validation_results.json`, written by `python3 scripts/validate/validate_data.py` (exit code 0 only when every check passes).

**Result: 79/79 checks passed.**

## Required checks (task section 9)

| Requirement | Check(s) |
|---|---|
| Commodity ID uniqueness | commodity IDs unique |
| Country IDs A-F | country IDs are exactly A-F |
| Country commodity references | country commodity references valid; market commodity references valid; markets match country sell lists |
| Supply-chain commodity references | supply chain references valid |
| Prices positive | commodity prices positive; market base_k positive |
| Stock non-negative | commodity base stock non-negative; market base stock non-negative |
| Trading unit present | trading unit present |
| Episode ID uniqueness | episode IDs unique |
| 60 episodes | episode count = 60 |
| Tier counts 30/10/10/10 | tier counts 30/10/10/10 |
| Direct effects 3/4/5/6 | direct effect counts 3/4/5/6 per tier |
| Unlock conditions | country unlock schedule matches spec; commodity unlock tier = first tier with >=2 open markets; no commodity open before its unlock tier; episodes only affect commodities tradable in their tier |
| Fictional body is 3 lines | fictional body has exactly 3 lines |
| Episode source traceability | episodes traceable to corpus events; episode source URLs belong to the cited events; no source event reused |
| Image filename uniqueness | image filenames unique; image filename matches episode id |

## All checks

| Result | Check | Detail |
|---|---|---|
| PASS | schema: articles.jsonl |  |
| PASS | schema: event_clusters.jsonl |  |
| PASS | corpus: article_id unique | 4930 records, 4930 unique |
| PASS | corpus: url unique |  |
| PASS | corpus: every article belongs to an existing cluster |  |
| PASS | corpus: cluster membership consistent |  |
| PASS | corpus: no full article text stored |  |
| PASS | schema: commodities.json |  |
| PASS | commodity IDs unique | 24 commodities |
| PASS | commodity prices positive |  |
| PASS | commodity base stock non-negative |  |
| PASS | trading unit present |  |
| PASS | commodity supporting sources exist |  |
| PASS | schema: countries.json |  |
| PASS | country IDs are exactly A-F |  |
| PASS | country unlock schedule matches spec |  |
| PASS | country commodity references valid |  |
| PASS | countries do not all sell the same list |  |
| PASS | schema: country_markets.json |  |
| PASS | market commodity references valid |  |
| PASS | market base_k positive |  |
| PASS | market base stock non-negative |  |
| PASS | markets match country sell lists |  |
| PASS | market availability never precedes its country unlock |  |
| PASS | commodity unlock tier = first tier with >=2 open markets |  |
| PASS | no commodity is open in any market before its unlock tier (no single-market dead ends) |  |
| PASS | each commodity has a base-K spread >= 0.08 when it unlocks |  |
| PASS | tier 1: every active country has >= 6 open markets | {'A': 13, 'B': 14, 'C': 14} |
| PASS | tier 1: tradable commodity set equals commodities with unlock_tier <= 1 |  |
| PASS | tier 2: every active country has >= 6 open markets | {'A': 16, 'B': 17, 'C': 17, 'D': 10} |
| PASS | tier 2: tradable commodity set equals commodities with unlock_tier <= 2 |  |
| PASS | tier 3: every active country has >= 6 open markets | {'A': 19, 'B': 20, 'C': 19, 'D': 11, 'E': 11} |
| PASS | tier 3: tradable commodity set equals commodities with unlock_tier <= 3 |  |
| PASS | tier 4: every active country has >= 6 open markets | {'A': 20, 'B': 24, 'C': 23, 'D': 12, 'E': 13, 'F': 16} |
| PASS | tier 4: tradable commodity set equals commodities with unlock_tier <= 4 |  |
| PASS | schema: supply_chain.json |  |
| PASS | supply chain references valid |  |
| PASS | supply chain has no self-reference |  |
| PASS | supply chain has no duplicate edges | [] |
| PASS | supply chain weights within configured range and non-zero |  |
| PASS | supply chain outgoing edges <= 5 | [('copper', 5), ('logic_chips', 4), ('rare_earth_magnets', 4)] |
| PASS | supply chain total |incoming weight| <= 0.9 | [('ai_servers', 0.55), ('electric_vehicles', 0.43), ('power_transformers', 0.38)] |
| PASS | supply chain sign convention (negative only for complement_demand_drag) |  |
| PASS | supply chain sources exist |  |
| PASS | schema: episodes.jsonl |  |
| PASS | episode IDs unique |  |
| PASS | episode count = 60 | 60 |
| PASS | tier counts 30/10/10/10 | {1: 30, 2: 10, 3: 10, 4: 10} |
| PASS | direct effect counts 3/4/5/6 per tier |  |
| PASS | no commodity repeated within an episode |  |
| PASS | episode commodity references valid |  |
| PASS | OP-GAME-01/02: episodes only target commodities unlocked in their tier |  |
| PASS | effect direction matches rate sign |  |
| PASS | effect magnitudes within tier range |  |
| PASS | episodes meet the per-tier minimum of up and down effects |  |
| PASS | missing source dates are labelled 'unverified', never filled in |  |
| PASS | fictional body has exactly 3 lines |  |
| PASS | episodes traceable to corpus events |  |
| PASS | episode source URLs belong to the cited events |  |
| PASS | no source event reused across episodes | [] |
| PASS | supply-chain ripple per episode <= 0.15 (max observed 0.045) |  |
| PASS | direct + ripple + max drift stays under sanity threshold 0.45 |  |
| PASS | image filenames unique |  |
| PASS | image filename matches episode id |  |
| PASS | one thumbnail subject per episode | 60 subjects |
| PASS | image prompt = episode subject + shared editorial-cartoon style suffix (--ar 1:1) |  |
| PASS | thumbnail subjects ask for no text, numbers, logos or pixel art |  |
| PASS | prompts/midjourney/prompts.jsonl maps all 60 episodes to their file name and prompt | 60 rows |
| PASS | fictional text names no real countries, companies or people (spot list) |  |
| PASS | OP-GAME-01/02: fictional text names only countries active in the episode's tier |  |
| PASS | article 'an' before vowel-initial country names |  |
| PASS | country names match the confirmed list |  |
| PASS | no retired country names in economy, news or manifest data |  |
| PASS | tier_1.json matches episodes.jsonl |  |
| PASS | tier_2.json matches episodes.jsonl |  |
| PASS | tier_3.json matches episodes.jsonl |  |
| PASS | tier_4.json matches episodes.jsonl |  |
| PASS | no commodity exceeds 12% of all direct effects | [('battery_cells', 22), ('electric_vehicles', 20), ('steel', 19)] |
| PASS | every commodity is directly affected by at least one episode |  |

Schema checks use a small built-in JSON Schema subset validator (the `jsonschema` package is not installed); schemas are in `data/schemas/`.
