# News Corpus Report

Generated 2026-11-17 by `scripts/corpus/collect_rss.py` and `scripts/corpus/build_corpus.py`. Pipeline stages 1-3 of [DATA_PIPELINE.md](../docs/DATA_PIPELINE.md).

## Summary

| Measure | Value |
|---|---|
| Raw headline records gathered | 9,596 |
| Removed as not industrial/economic | 4,653 |
| Removed as duplicates (same URL or same outlet+headline) | 12 |
| Removed as outside the window | 1 |
| **Valid article records kept** | **4,930** |
| **Independent events (clusters)** | **4,759** |
| Clusters with more than one article | 98 |
| Clusters reported by more than one outlet | 47 |
| Outlets contributing records | 34 |
| Date range of kept records | 2026-01-02 to 2026-11-17 |

The 500-1,000 target was exceeded because trade-press feeds paginate deeply. Volume is not used directly for ranking: the commodity ranking uses a source-balanced share so a deep feed cannot dominate (see [COMMODITY_RANKING.md](COMMODITY_RANKING.md)).

## Access policy and what it excluded

No publisher article page was fetched. Two legitimate access modes were used:

1. **RSS/Atom feed metadata** (`rss_direct`): only feeds whose robots.txt allows the `Claude-User` agent and contains no statement against automated collection, dataset creation, text-and-data mining or AI use. Every request is re-checked against robots.txt and honours `Crawl-delay` (for example 30 s for Hellenic Shipping News).
2. **Web-search result metadata** (`search_metadata_only`) for priority outlets that only block AI crawlers on their own servers: title, URL and the date embedded in the URL were recorded from search results. Their servers were never contacted.

Several priority outlets in the task brief could not be used:

| Outlet | Status | Reason |
|---|---|---|
| Reuters | excluded | robots.txt: collection of content, data or information through automated means prohibited without written consent. |
| Financial Times | excluded | robots.txt: expressly prohibits any use of FT content or data for machine learning or AI purposes; ClaudeBot and anthropic-ai disallowed. |
| The Wall Street Journal | excluded | robots.txt disallows all generic and Claude agents and carries AI-use restrictions. |
| MarketWatch | excluded | Dow Jones robots.txt with AI-use restrictions (same policy as WSJ). |
| BBC Business | excluded | bbc.co.uk robots.txt: no creating datasets from BBC content, no TDM, no using BBC content to create summaries. feeds.bbci.co.uk itself is not blocked, but the organization-level terms apply. |
| The Guardian | excluded | robots.txt: LLM, machine learning and AI-related uses not permitted. |
| Al Jazeera | excluded | robots.txt: AI/LLM development, TDM and dataset creation not permitted. |
| Electrek | excluded | robots.txt contains AI/TDM restriction language. |
| Associated Press | unavailable | robots.txt blocks Claude-User and ClaudeBot; the agent's web search tool also refuses apnews.com ('not accessible to our user agent'), so no AP records could be gathered legitimately. |

Other candidates that failed or were skipped are listed under `unreachable_candidates` in [source_registry.json](../data/corpus/source_registry.json) (for example GDELT DOC API returning HTTP 429 on every request, Google News RSS disallowed by robots.txt, and several feeds returning 403/404). gCaptain paging was skipped because its robots.txt disallows `?paged=` URLs. Two Yonhap feed URLs returned 404.

## Per-outlet statistics

| Outlet | Access | Raw | Kept | Earliest | Latest |
|---|---|---|---|---|---|
| FreightWaves | rss_direct | 2092 | 932 | 2026-05-18 | 2026-11-16 |
| Hellenic Shipping News | rss_direct | 1200 | 627 | 2026-10-29 | 2026-11-16 |
| pv magazine | rss_direct | 600 | 437 | 2026-10-02 | 2026-11-17 |
| Semiconductor Digest | rss_direct | 640 | 394 | 2026-05-18 | 2026-11-16 |
| The Robot Report | rss_direct | 485 | 387 | 2026-05-17 | 2026-11-16 |
| electrive | rss_direct | 750 | 368 | 2026-09-02 | 2026-11-17 |
| EE Times | rss_direct | 600 | 267 | 2026-05-18 | 2026-11-16 |
| Just Auto | rss_direct | 599 | 252 | 2026-08-13 | 2026-11-16 |
| The Northern Miner | rss_direct | 500 | 252 | 2026-09-03 | 2026-11-16 |
| Automotive World | rss_direct | 499 | 202 | 2026-10-16 | 2026-11-16 |
| Power Technology | rss_direct | 249 | 147 | 2026-09-17 | 2026-11-16 |
| Mining Technology | rss_direct | 248 | 141 | 2026-09-15 | 2026-11-16 |
| The Loadstar | rss_direct | 250 | 130 | 2026-10-12 | 2026-11-16 |
| The Economic Times | rss_direct | 138 | 68 | 2026-10-27 | 2026-11-17 |
| Bloomberg | search_metadata_only | 41 | 39 | 2026-01-02 | 2026-11-17 |
| Seatrade Maritime News | rss_direct | 50 | 33 | 2026-11-08 | 2026-11-17 |
| DIGITIMES Asia | rss_direct | 57 | 31 | 2026-11-16 | 2026-11-17 |
| South China Morning Post | rss_direct | 92 | 29 | 2026-11-09 | 2026-11-17 |
| Offshore Energy | rss_direct | 50 | 26 | 2026-11-06 | 2026-11-16 |
| CNBC | search_metadata_only | 30 | 25 | 2026-01-06 | 2026-11-17 |
| Tom's Hardware | rss_direct | 50 | 22 | 2026-11-14 | 2026-11-16 |
| Light Reading | rss_direct | 50 | 17 | 2026-11-09 | 2026-11-16 |
| Investing News Network (resources) | rss_direct | 30 | 14 | 2026-11-11 | 2026-11-16 |
| The Register | rss_direct | 51 | 13 | 2026-11-04 | 2026-11-17 |
| gCaptain | rss_direct | 12 | 11 | 2026-11-16 | 2026-11-16 |
| Rigzone | rss_direct | 20 | 11 | 2026-11-13 | 2026-11-16 |
| OilPrice.com | rss_direct | 15 | 10 | 2026-11-16 | 2026-11-17 |
| The Straits Times | rss_direct | 45 | 9 | 2026-11-15 | 2026-11-17 |
| DatacenterDynamics | rss_direct | 20 | 8 | 2026-11-16 | 2026-11-16 |
| Yonhap News Agency (English) | rss_direct | 97 | 8 | 2026-11-16 | 2026-11-17 |
| Nikkei Asia | search_metadata_only | 6 | 6 | n/a | n/a |
| Supply Chain Dive | rss_direct | 10 | 5 | 2026-11-13 | 2026-11-16 |
| Utility Dive | rss_direct | 10 | 5 | 2026-11-12 | 2026-11-16 |
| Manufacturing Dive | rss_direct | 10 | 4 | 2026-11-12 | 2026-11-16 |

Coverage depth is uneven: feeds without pagination only reach back days, while paginated trade feeds reach the 2026-05-17 cutoff. Search metadata adds earlier 2026 events for Bloomberg, CNBC and Nikkei Asia.

## Industry and event-type frequency

| Industry | Articles | Independent events |
|---|---|---|
| shipping_logistics | 1926 | 1871 |
| energy_infrastructure | 1164 | 1118 |
| manufacturing | 981 | 966 |
| automotive | 930 | 878 |
| semiconductor | 757 | 752 |
| robotics | 573 | 567 |
| critical_minerals | 533 | 518 |
| battery_storage | 469 | 459 |
| industrial_metals | 388 | 370 |
| data_center | 346 | 342 |
| electronics | 328 | 326 |
| telecommunications | 256 | 256 |
| ai_hardware | 210 | 208 |
| aerospace_defense | 164 | 160 |
| chemicals_materials | 98 | 94 |
| industrial_machinery | 50 | 50 |

| Event type (cluster majority) | Clusters |
|---|---|
| capacity_expansion | 1384 |
| general_report | 866 |
| technology_milestone | 512 |
| demand_shift | 353 |
| corporate_deal | 270 |
| supply_disruption | 252 |
| price_move | 234 |
| earnings_results | 232 |
| policy_regulation | 229 |
| conflict_disruption | 139 |
| tariff_trade_policy | 105 |
| shortage | 97 |
| labor | 73 |
| export_control | 13 |

## Deduplication and clustering

- Exact duplicates (same normalized URL) and same-outlet repeated headlines are removed first.
- Articles within 4 days are joined into one event when headline token Jaccard >= 0.45, or a lower overlap is backed by a shared commodity plus a shared company or country and the same event type (rules in `build_corpus.py`).
- Cluster sizes: {1: 4661, 2: 82, 3: 7, 4: 9} (4 = four or more articles).

Examples of multi-outlet clusters:

| Cluster | Outlets | Representative headline |
|---|---|---|
| evt-3053 | Mining Technology, The Northern Miner, electrive | Rio Tinto inaugurates $985m Argentine lithium operations |
| evt-0402 | CNBC, FreightWaves | Oil reverses losses, rises after an Iran attack on cargo vessel |
| evt-1212 | Just Auto, electrive | Hyundai Mobis opens electric powertrain plant in Slovakia |
| evt-1297 | Just Auto, electrive | Toyota and Scania partner to trial hydrogen fuel cell trucks |
| evt-1392 | Just Auto, electrive | BMW iX5 Hydrogen: testing of the upcoming hydrogen SUV underway |
| evt-1413 | Just Auto, electrive | Waymo is preparing a robotaxi service launch in Berlin |
| evt-1519 | Mining Technology, Power Technology | Can hydrogen become platinum’s next big market? |
| evt-1536 | Just Auto, electrive | Panasonic Energy launches battery development hub in Osaka, Japan |
| evt-1607 | Just Auto, electrive | CATL develops US-specific battery despite trade restrictions – report |
| evt-1608 | Mining Technology, The Northern Miner | Larvotto begins gold and antimony concentrate output at Hillgrove |

Clustering is deliberately conservative: it works on headlines only, and trade outlets rarely word the same event alike, so some real duplicates stay as separate clusters. Independent-event counts are therefore an upper bound.

## Stored fields and copyright

Each record keeps the outlet, headline, publication time, URL, a template summary generated from the classification, and the structured fields `industry_categories`, `mentioned_commodities`, `mentioned_countries`, `event_type`, `supply_chain_entities` and `evidence_status`. Feed description snippets were used only for classification and live in the git-ignored `data/raw/` cache. No article body text is stored.

## Missing or weak metadata

| Issue | Records |
|---|---|
| No publication date (Nikkei Asia URLs carry no date) | 7 |
| Date inferred from the URL path (search records) | 70 |
| Commodity found only in the feed snippet, not the headline | 743 |

Classification is keyword-based. Spot checks found false positives (company names containing commodity words, such as "Double Nickel" and "Diesel Laptops", which are now masked) and generic matches (for example "robotics" in surgical-robot news). Precision was not formally measured.
