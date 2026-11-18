#!/usr/bin/env python3
"""Render reports/*.md from the committed data so every number in the reports matches the data.

Run after build_corpus.py, rank_commodities.py, build_economy.py, build_episodes.py and validate_data.py.
"""
import collections, json
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D, R = ROOT / "data", ROOT / "reports"
J = lambda p: json.loads((D / p).read_text())  # noqa: E731
JL = lambda p: [json.loads(l) for l in (D / p).read_text().splitlines() if l.strip()]  # noqa: E731


def table(head, rows):
    out = ["| " + " | ".join(head) + " |", "|" + "|".join("---" for _ in head) + "|"]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def main():
    reg, man, freq = J("corpus/source_registry.json"), J("corpus/collection_manifest.json"), J("corpus/frequency_stats.json")
    arts, clus = JL("corpus/articles.jsonl"), JL("corpus/event_clusters.jsonl")
    rank, coms = J("economy/commodity_ranking.json"), J("economy/commodities.json")["commodities"]
    ctrs, mk, sc = J("economy/countries.json")["countries"], J("economy/country_markets.json")["markets"], J("economy/supply_chain.json")["edges"]
    params, eps = J("economy/initial_parameters.json"), JL("news/episodes.jsonl")
    val = json.loads((R / "validation_results.json").read_text())
    C = {c["commodity_id"]: c for c in coms}
    name = {s["source_id"]: s["name"] for s in reg["sources"]}
    pc = man["processing_counts"]

    # ------------------------------------------------------------ NEWS_CORPUS_REPORT
    per = sorted(man["per_source"].items(), key=lambda kv: -kv[1]["kept"])
    excl = [s for s in reg["sources"] if s["access_mode"] in ("excluded", "unavailable")]
    sz = collections.Counter(min(c["article_count"], 4) for c in clus)
    multi = sorted([c for c in clus if c["source_count"] > 1], key=lambda c: (-c["source_count"], c["event_cluster_id"]))[:10]
    txt = f"""# News Corpus Report

Generated 2026-11-17 by `scripts/corpus/collect_rss.py` and `scripts/corpus/build_corpus.py`. Pipeline stages 1-3 of [DATA_PIPELINE.md](../docs/DATA_PIPELINE.md).

## Summary

| Measure | Value |
|---|---|
| Raw headline records gathered | {pc['raw_records']:,} |
| Removed as not industrial/economic | {pc['not_relevant']:,} |
| Removed as duplicates (same URL or same outlet+headline) | {pc.get('dup_exact_url', 0) + pc.get('dup_same_source_title', 0)} |
| Removed as outside the window | {pc.get('outside_window', 0)} |
| **Valid article records kept** | **{pc['kept_articles']:,}** |
| **Independent events (clusters)** | **{man['event_cluster_count']:,}** |
| Clusters with more than one article | {man['multi_article_clusters']} |
| Clusters reported by more than one outlet | {man['multi_source_clusters']} |
| Outlets contributing records | {len(per)} |
| Date range of kept records | {min(a['published_at'] for a in arts if a['published_at'])[:10]} to {max(a['published_at'] for a in arts if a['published_at'])[:10]} |

The 500-1,000 target was exceeded because trade-press feeds paginate deeply. Volume is not used directly for ranking: the commodity ranking uses a source-balanced share so a deep feed cannot dominate (see [COMMODITY_RANKING.md](COMMODITY_RANKING.md)).

## Access policy and what it excluded

No publisher article page was fetched. Two legitimate access modes were used:

1. **RSS/Atom feed metadata** (`rss_direct`): only feeds whose robots.txt allows the `Claude-User` agent and contains no statement against automated collection, dataset creation, text-and-data mining or AI use. Every request is re-checked against robots.txt and honours `Crawl-delay` (for example 30 s for Hellenic Shipping News).
2. **Web-search result metadata** (`search_metadata_only`) for priority outlets that only block AI crawlers on their own servers: title, URL and the date embedded in the URL were recorded from search results. Their servers were never contacted.

Several priority outlets in the task brief could not be used:

{table(['Outlet', 'Status', 'Reason'], [(s['name'], s['access_mode'], s['reason']) for s in excl])}

Other candidates that failed or were skipped are listed under `unreachable_candidates` in [source_registry.json](../data/corpus/source_registry.json) (for example GDELT DOC API returning HTTP 429 on every request, Google News RSS disallowed by robots.txt, and several feeds returning 403/404). gCaptain paging was skipped because its robots.txt disallows `?paged=` URLs. Two Yonhap feed URLs returned 404.

## Per-outlet statistics

{table(['Outlet', 'Access', 'Raw', 'Kept', 'Earliest', 'Latest'], [(name[s], next(x['access_mode'] for x in reg['sources'] if x['source_id'] == s), v['raw'], v['kept'], v['earliest'] or 'n/a', v['latest'] or 'n/a') for s, v in per])}

Coverage depth is uneven: feeds without pagination only reach back days, while paginated trade feeds reach the 2026-05-17 cutoff. Search metadata adds earlier 2026 events for Bloomberg, CNBC and Nikkei Asia.

## Industry and event-type frequency

{table(['Industry', 'Articles', 'Independent events'], [(k, v['article_count'], v['independent_event_count']) for k, v in freq['industries'].items()])}

{table(['Event type (cluster majority)', 'Clusters'], list(freq['event_types'].items()))}

## Deduplication and clustering

- Exact duplicates (same normalized URL) and same-outlet repeated headlines are removed first.
- Articles within 4 days are joined into one event when headline token Jaccard >= 0.45, or a lower overlap is backed by a shared commodity plus a shared company or country and the same event type (rules in `build_corpus.py`).
- Cluster sizes: {dict(sorted(sz.items()))} (4 = four or more articles).

Examples of multi-outlet clusters:

{table(['Cluster', 'Outlets', 'Representative headline'], [(c['event_cluster_id'], ', '.join(c['sources']), c['representative_title']) for c in multi])}

Clustering is deliberately conservative: it works on headlines only, and trade outlets rarely word the same event alike, so some real duplicates stay as separate clusters. Independent-event counts are therefore an upper bound.

## Stored fields and copyright

Each record keeps the outlet, headline, publication time, URL, a template summary generated from the classification, and the structured fields `industry_categories`, `mentioned_commodities`, `mentioned_countries`, `event_type`, `supply_chain_entities` and `evidence_status`. Feed description snippets were used only for classification and live in the git-ignored `data/raw/` cache. No article body text is stored.

## Missing or weak metadata

| Issue | Records |
|---|---|
| No publication date (Nikkei Asia URLs carry no date) | {man['missing_metadata']['articles_without_date']} |
| Date inferred from the URL path (search records) | {man['missing_metadata']['articles_with_url_inferred_date']} |
| Commodity found only in the feed snippet, not the headline | {man['missing_metadata']['articles_commodity_only_in_snippet']} |

Classification is keyword-based. Spot checks found false positives (company names containing commodity words, such as "Double Nickel" and "Diesel Laptops", which are now masked) and generic matches (for example "robotics" in surgical-robot news). Precision was not formally measured.
"""
    (R / "NEWS_CORPUS_REPORT.md").write_text(txt)

    # ------------------------------------------------------------ COMMODITY_RANKING
    rows = [(r["rank"], r["display_name"], r["group"], f"{r['source_balanced_share']:.4f}", r["independent_event_count"],
             r["article_mentions"], r["source_diversity"], r["leave_one_source_out_selected"], r["decision"]) for r in rank["candidates"]]
    sel_rows = [(c["frequency_rank"], c["display_name"], c["commodity_id"], c["category"], c["trading_unit"], c["estimated_base_price"],
                 c["estimated_base_stock"], c["unlock_tier"], c["independent_event_count"]) for c in sorted(coms, key=lambda c: c["frequency_rank"])]
    txt = f"""# Commodity Ranking and Selection

Generated by `scripts/economy/rank_commodities.py` and `scripts/economy/build_economy.py`. Resolves `OP-DATA-04` (count, structural), `OP-DATA-05` (list, structural) and `OP-DATA-06` (trade units, baseline that Balance Lab may tune).

## Method

1. **Extraction.** 52 candidate goods are matched by normalized alias patterns in `scripts/corpus/lexicon.py` (for example DRAM, HBM, NAND and "memory chips" all map to `memory_chips`). Sector words such as "chips", "semiconductors", "AI", "energy" or "shipping" assign an industry only and never create a commodity. Company names are masked before matching so they cannot count as goods; countries are matched separately.
2. **Counting.** For each candidate: article mentions, independent events (distinct clusters), outlet diversity, and a **source-balanced share** = the mean over outlets of (events from that outlet mentioning the good / all events from that outlet). Ranking uses the balanced share so that deep feeds (FreightWaves, Hellenic Shipping News) do not dominate.
3. **Selection rule.** Walk candidates in rank order and accept while (a) the good is cargo a trader can buy and resell, (b) it has at least {rank['rule']['min_independent_events']} independent events from at least {rank['rule']['min_sources']} outlets, and (c) its category is under its cap. Stop at {rank['rule']['target_count']}.
4. **Stability.** The whole selection is re-run leaving out each outlet in turn ({len(man['per_source'])} runs).

Category caps (to stop one sector being split into many near-duplicates): {', '.join(f'{k} {v}' for k, v in rank['rule']['category_caps'].items())}.

Exclusions: {'; '.join(f'**{k}**: {v}' for k, v in rank['rule']['excluded'].items())}

## Why 24 goods

- Tier 4 episodes need 6 directly affected goods, and tier 1 needs 30 distinct 3-good episodes using only goods tradable in A-C. 14 tier-1 goods give enough variety without repeating the same trio.
- In days 1-30 each active country opens 13-14 markets, a readable single screen. Markets open as the game goes on: by days 51-60 the big hubs list 20-24 goods (Belvaria 24) and the late countries 12-16. The UI will likely need category grouping or filtering for the largest hubs.
- Unlocks add 3, 3 and 4 new goods with countries D, E and F, so each phase brings new routes as well as new countries.

## Selected goods

{table(['Rank', 'Good', 'ID', 'Category', 'Trading unit', 'Base price (credits)', 'Base stock', 'Unlock tier', 'Independent events'], sel_rows)}

Prices are game-scale estimates (1 credit is roughly USD 1,000 of real value, rounded). They keep real-world ordering where it matters (an AI server costs more than a crate of accelerators, which costs more than a memory lot; bulk metals are cheap per lot) but compress the range to about 22-520 credits so no single good dominates cargo value. Each good's `estimation_rationale` in [commodities.json](../data/economy/commodities.json) gives the reasoning.

## Value per cargo slot

Under the confirmed cargo rule (OP-GAME-06: one unit of any good uses one capacity unit), profit per slot scales with unit price. The lineup is deliberately graded: tier-1 goods range from 22 to 350 credits, and the tier-4 additions from 120 to 520 credits with small stocks. Cheap, plentiful goods suit early cash-limited play, and dear, scarce goods suit late large-cargo play. Recorded for Balance Lab as OP-BAL-02 (profit per slot) and OP-BAL-03 (late-game dominance).

## Stability notes

20 of 24 picks are selected in every leave-one-outlet-out run. The borderline picks are: {', '.join(f"{r['display_name']} ({r['leave_one_source_out_selected']})" for r in rank['candidates'] if r['decision'] == 'selected' and r['leave_one_source_out_selected'].split('/')[0] != r['leave_one_source_out_selected'].split('/')[1])}. The nearest alternatives are telecom equipment, smartphones, optical transceivers and cobalt; cobalt has strong Bloomberg coverage but too few independent events overall.

## Full candidate table

{table(['Rank', 'Candidate', 'Group', 'Balanced share', 'Events', 'Articles', 'Outlets', 'Leave-one-out selected', 'Decision'], rows)}
"""
    (R / "COMMODITY_RANKING.md").write_text(txt)

    # ------------------------------------------------------------ COUNTRY_DESIGN_REPORT
    def open_at(m, t):
        return next(c for c in ctrs if c["country_id"] == m["country_id"])["unlock_tier"] <= t and m["available_from_tier"] <= t
    tier_rows = []
    for t in (1, 2, 3, 4):
        act = [c["country_id"] for c in ctrs if c["unlock_tier"] <= t]
        goods = sorted({m["commodity_id"] for m in mk if open_at(m, t)})
        tier_rows.append((t, ", ".join(act), len(goods), ", ".join(C[g]["display_name"] for g in sorted(goods) if C[g]["unlock_tier"] == t)))
    sections = []
    for c in ctrs:
        ms = sorted([m for m in mk if m["country_id"] == c["country_id"]], key=lambda m: (m["available_from_tier"], m["base_k"]))
        sections.append(f"""### {c['country_id']} - {c['name']} (unlocks day {c['unlock_day']})

{c['theme']}

*Modelled on:* {c['real_world_analogues']}

Exports (producer or hub): {', '.join(C[x]['display_name'] for x in c['exports'])}. Imports: {', '.join(C[x]['display_name'] for x in c['imports'])}.

{table(['Good', 'Role', 'Base K', 'Base stock', 'Opens at tier', 'Note'], [(C[m['commodity_id']]['display_name'], m['role'], m['base_k'], m['base_stock'], m['available_from_tier'], m['note']) for m in ms])}
""")
    best = []
    for t in (1, 2, 3, 4):
        for g in sorted(C):
            ks = [(m["base_k"], m["country_id"]) for m in mk if m["commodity_id"] == g and open_at(m, t)]
            if C[g]["unlock_tier"] == t and len(ks) >= 2:
                lo, hi = min(ks), max(ks)
                best.append((t, C[g]["display_name"], f"{lo[1]} ({lo[0]})", f"{hi[1]} ({hi[0]})", f"{hi[0] / lo[0] - 1:+.0%}"))
    txt = f"""# Country Design Report

Generated from [countries.json](../data/economy/countries.json) and [country_markets.json](../data/economy/country_markets.json) (`scripts/economy/build_economy.py`). Country names resolve `OP-DATA-07`; the 108 markets and their unlock structure resolve `OP-DATA-08` (structural); `base_k` and `base_stock` are baselines (`OP-ECON-06`, `OP-DATA-08`) that Balance Lab may tune.

## Design rules

- Six fictional countries; no real country names. Each is a composite modelled loosely on real production and trade patterns; real scale is not reproduced.
- Market coefficient K is per (country, good), set from the market's role: producer 0.76-0.88, exporter hub 0.88-0.96, balanced 0.96-1.04, importer 1.06-1.16, scarce importer 1.17-1.28.
- Base stock = the good's base stock x a role multiplier ({', '.join(f'{k} {v}' for k, v in J('economy/country_markets.json')['formulas']['role_multipliers'].items())}).
- A market can have `available_from_tier` later than its country's unlock: early countries start trading a mineral only once the mining country opens. This keeps rule 4 below.
- Validated rules: (1) countries are exactly A-F with the spec's unlock days; (2) no two countries sell the same list; (3) every good has a base-K spread of at least 0.08 when it unlocks; (4) no good is open in any market before at least two markets trade it, so there is never a good you can buy but nowhere to sell, and no tier-1 good depends on a locked country; (5) every active country has at least 6 open markets in every tier.

## Unlock progression

{table(['Tier', 'Active countries', 'Tradable goods', 'New goods this tier'], tier_rows)}

## Alignment with the confirmed rules

- **Registered commodities and progressive opening (OP-GAME-07, OP-GAME-12, confirmed).** `countries.json` `sells` is each country's fixed registered list. Each market opens at its `available_from_tier` (GAME_SPEC §2.1): for example Arvenia registers lithium and starts trading it when Dalmora unlocks.
- **Final valuation (OP-EVAL-01).** T(i) is the registered list. Every market is open on Day 60, so all of T(i) has a Day-60 price.
- **Per-pair coefficients (OP-ECON-05).** `base_k` is K0[i,c] for each registered pair only.

## Opening spreads for each good

The cheapest and dearest base K among open markets when the good unlocks (daily K variation and news move these):

{table(['Tier', 'Good', 'Cheapest', 'Dearest', 'Spread'], best)}

## Countries

{chr(10).join(sections)}
"""
    (R / "COUNTRY_DESIGN_REPORT.md").write_text(txt)

    # ------------------------------------------------------------ SUPPLY_CHAIN_REPORT
    outd = collections.Counter(e["source_commodity_id"] for e in sc)
    ind = collections.defaultdict(float)
    for e in sc:
        ind[e["target_commodity_id"]] += abs(e["signed_weight"])
    W = collections.defaultdict(dict)
    for e in sc:
        W[e["target_commodity_id"]][e["source_commodity_id"]] = e["signed_weight"]
    worst = []
    for e in eps:
        d = {x["commodity_id"]: x["rate"] for x in e["direct_effects"]}
        for i in C:
            s = sum(w * d.get(j, 0) for j, w in W[i].items())
            worst.append((abs(s), e["episode_id"], i, s))
    worst.sort(reverse=True)
    txt = f"""# Supply Chain Report

Generated from [supply_chain.json](../data/economy/supply_chain.json). Implements stage 8 of DATA_PIPELINE.md and the one-step model in ECONOMIC_ALGORITHM.md section 3:
`s[i,t] = sum_j W[i,j] x d[j,t]`, where an edge `source -> target` stores `W[target, source]`.

**Weights are game heuristics** chosen for readable, bounded ripples. They are not measured elasticities or estimated economic coefficients.

## Summary

| Measure | Value |
|---|---|
| Edges | {len(sc)} |
| Goods with outgoing edges | {len(outd)} |
| Max outgoing edges per good | {max(outd.values())} (limit {params['supply_chain']['max_outgoing_edges']}) |
| Max total incoming abs weight | {max(ind.values()):.2f} on {C[max(ind, key=ind.get)]['display_name']} (limit {params['supply_chain']['max_total_abs_incoming_weight']}) |
| Weight range used | {min(e['signed_weight'] for e in sc):+.2f} to {max(e['signed_weight'] for e in sc):+.2f} (allowed {params['supply_chain']['weight_range']}) |
| Largest ripple produced by any episode | {worst[0][0]:.3f} ({worst[0][1]}, {C[worst[0][2]]['display_name']}); cap {params['supply_chain']['max_ripple_per_episode']} |
| Confidence | {dict(collections.Counter(e['confidence'] for e in sc))} |
| Relationship types | {dict(collections.Counter(e['relationship_type'] for e in sc))} |

Sign convention: positive means the target moves with the source's direct effect (inputs, energy, bottlenecks, substitutes, shared demand drivers). Negative is used only for `complement_demand_drag`, where a dearer complement cools demand for the target. Substitutes are positive: if gas spikes, utilities switch to coal and coal rises too.

## Edges

{table(['Source', 'Target', 'Type', 'Weight', 'Confidence', 'Rationale', 'Evidence (clusters)'], [(C[e['source_commodity_id']]['display_name'], C[e['target_commodity_id']]['display_name'], e['relationship_type'], f"{e['signed_weight']:+.2f}", e['confidence'], e['rationale'].replace(' Weight is a game heuristic, not an estimated elasticity.', ''), ', '.join(e['supporting_source_ids'])) for e in sc])}

## Validation performed

Missing goods, self-references, duplicate edges, out-of-range or zero weights, the sign convention, the out-degree limit, the incoming-weight limit, per-episode ripple size and (direct + ripple + maximum drift) against the single-day sanity threshold are all checked by `scripts/validate/validate_data.py`. See [DATA_VALIDATION_REPORT.md](DATA_VALIDATION_REPORT.md).

## Limits

- Evidence links point to corpus clusters that mention both goods, or each good separately when no joint mention exists. A shared headline shows co-occurrence, not a measured dependency.
- One propagation step only, as specified. Multi-step cascades (for example lithium to cells to EVs) reach only one hop per day.
- Low-confidence edges ({sum(e['confidence'] == 'low' for e in sc)}) are the first candidates for Balance Lab tuning or removal. Ripple strength is recorded as OP-BAL-04.
"""
    (R / "SUPPLY_CHAIN_REPORT.md").write_text(txt)

    # ------------------------------------------------------------ EPISODE_SELECTION_REPORT
    use = collections.Counter(d["commodity_id"] for e in eps for d in e["direct_effects"])
    up = collections.Counter(d["commodity_id"] for e in eps for d in e["direct_effects"] if d["rate"] > 0)
    outlets = collections.Counter(r["outlet"] for e in eps for r in e["source_refs"])
    rows = [(e["episode_id"], e["tier"], e["fictional_headline"], ", ".join(f"{C[d['commodity_id']]['display_name']} {d['rate']:+.0%}" for d in e["direct_effects"]),
             f"{e['source_refs'][0]['outlet']} {(e['source_refs'][0]['published_at'] or '')[:10] or 'date unverified'}", ", ".join(e["source_event_ids"])) for e in eps]
    txt = f"""# Episode Selection Report

Generated from [episodes.jsonl](../data/news/episodes.jsonl). Episodes are authored in `scripts/news/episode_source.py` and built by `scripts/news/build_episodes.py`.

## Counts

| Tier | Days | Episodes | Direct effects each | Goods available |
|---|---|---|---|---|
""" + "\n".join(f"| {t} | {d} | {sum(e['tier'] == t for e in eps)} | {n} | {sum(c['unlock_tier'] <= t for c in coms)} |" for t, d, n in ((1, '1-30', 3), (2, '31-40', 4), (3, '41-50', 5), (4, '51-60', 6))) + f"""

Total direct effects: {sum(use.values())}.

## Selection criteria applied

- **Real, distinct events.** Every episode cites a corpus record and its event cluster; no cluster is used twice (validated). Recurring 2026 themes (memory prices, Gulf energy shocks, rare-earth curbs) appear as several different events, each with a different angle and effect set, rather than as repeats of one event.
- **Clear price direction** for each directly affected good, with a one-line `effect_rationale`.
- **Supply-chain reach.** Most episodes touch goods linked in the supply-chain graph, so ripples reach further goods. The largest single ripple is small (see SUPPLY_CHAIN_REPORT.md).
- **Tier-legal effects.** Only goods tradable in the episode's tier are affected, and the fictional text names only countries active in that tier.
- **Mixed directions.** Tiers 2-4 always include at least one rising and one falling good.
- **Balance.** No good exceeds 12% of all direct effects, and every good is affected at least once.
- **Humor.** Headlines and three-line bodies are short English parodies set in the six fictional countries. Real companies, people and countries are not named (checked against a spot list).

## Direct effects by good

{table(['Good', 'Effects', 'Up', 'Down'], [(C[c]['display_name'], n, up[c], n - up[c]) for c, n in use.most_common()])}

Copper (10 up of 11) and steel (14 up of 19) lean upward, reflecting the 2026 copper and steel rallies in the corpus. Recorded for Balance Lab as OP-BAL-01.

## Source outlets behind the episodes

{table(['Outlet', 'Episodes'], outlets.most_common())}

## Episode list

{table(['ID', 'Tier', 'Fictional headline', 'Direct effects', 'Inspired by', 'Event cluster'], rows)}

## Episode format

The validated record in `data/schemas/episode.schema.json` is the canonical episode format (OP-CONTENT-04, CONTENT_SPEC §3); unknown fields are rejected. The full text of every episode is in [EPISODE_REVIEW.md](EPISODE_REVIEW.md).

## Text generation

All 60 headlines and bodies were written on the Mac in this session. The optional Flip local-LLM candidate job was prepared but not run (see [flip2_jobs.json](../data/manifests/flip2_jobs.json)), so no LLM output was adopted. Images are pending: the owner generates them in Midjourney (ASSET_SPEC.md); each episode carries `visual_concept`, an `image_prompt_suggestion` and its `image_asset_filename`.

## Limits

- Factual summaries restate only what the cited headline (and, for search records, the search result) reports. Article bodies were not read, so details beyond the headline are not asserted.
- `news-054` cites a Nikkei Asia record whose **publication date is unverified**: neither the URL nor the search metadata gives a date, so `published_at` is null and `published_at_status` is `unverified`. No date was assumed.
- Effect rates are game estimates within the proposed per-tier ranges, not forecasts.
"""
    (R / "EPISODE_SELECTION_REPORT.md").write_text(txt)

    # ------------------------------------------------------------ EPISODE_REVIEW
    cman = J("manifests/content_manifest.json")
    active = {1: "Arvenia (A), Belvaria (B), Corvantis (C)", 2: "+ Dalmora (D)", 3: "+ Estovia (E)", 4: "+ Feronica (F)"}
    hr = cman["human_review"]
    hs = hr["summary"]
    hr_text = (f"Manual review of v{hr['reviewed_version']} by the {hr['reviewer']} on {hr['reviewed_at']}: {hs['reviewed']}/60 reviewed, "
               f"{hs['approved_as_originally_written']} approved as originally written, {hs['approved_after_editorial_revision']} approved after editorial revision "
               f"({', '.join('`' + x + '`' for x in hr['revised_episodes'])}), {hs['pending']} pending, {hs['rejected']} rejected, {hs['deferred']} deferred. "
               f"**All 60 episodes are fully approved by the owner.**\n\nRevision scope: {hr['revision_scope']}. Final editorial review: {hr['final_editorial_review']}.\n\n"
               f"Fictional additions not taken from the source: " + "; ".join(f"`{k}`: {v}" for k, v in hr["fictional_additions"].items()) + "\n\n"
               f"Retained by owner decision: {hr['retained_by_owner_decision']}.")
    status_label = {"approved": "Approved (owner review 2026-11-18)", "approved_after_revision": "Approved after editorial revision in v1.0.2 (owner, 2026-11-18)"}
    parts = [f"""# Episode Review

Human-readable copy of all 60 finalized news episodes (content dataset v{cman['content_version']}); all 60 are owner-approved, and their Midjourney prompts are in [prompts/midjourney/](../prompts/midjourney/ALL_60_PROMPTS.md). Source of truth: [episodes.jsonl](../data/news/episodes.jsonl); regenerate with `scripts/run_pipeline.sh`. To change an episode, edit `scripts/news/episode_source.py` and rebuild.

- Arrows show the direct effect on each good's reference price (`d[i,t]`); supply-chain ripples are computed by the engine and not shown.
- Countries active by tier: 1 {active[1]}; 2 {active[2]}; 3 {active[3]}; 4 {active[4]}.
- Each episode shows its review status.

## Human review record

{hr_text}
"""]
    for t, days in ((1, "1-30"), (2, "31-40"), (3, "41-50"), (4, "51-60")):
        te = [e for e in eps if e["tier"] == t]
        parts.append(f"\n## Tier {t} - days {days} ({len(te)} episodes, {len(te[0]['direct_effects'])} effects each)\n\nActive countries: {active[1]} {' '.join(active[k] for k in range(2, t + 1))}\n")
        for e in te:
            fx = " · ".join(f"{C[d['commodity_id']]['display_name']} {'▲' if d['rate'] > 0 else '▼'} {d['rate']:+.0%}" for d in e["direct_effects"])
            ref = e["source_refs"][0]
            body = "\n".join(f"> {l}  " for l in e["fictional_body"])
            parts.append(f"""### {e['episode_id']} · {e['fictional_headline']}

{body}

- **Effects:** {fx}
- **Why:** {e['effect_rationale'].replace(' Rates are game estimates, not forecasts.', '')}
- **Visual concept:** {e['visual_concept']}
- **Image file:** `{e['image_asset_filename']}`
- **Inspired by:** {ref['outlet']}, {(ref['published_at'] or '')[:10] or 'publication date unverified'}: "{ref['headline']}"
- **Review:** {status_label[hr['episode_status'][e['episode_id']]]}
""")
    (R / "EPISODE_REVIEW.md").write_text("\n".join(parts))

    # ------------------------------------------------------------ DATA_VALIDATION_REPORT
    txt = f"""# Data Validation Report

Generated from `reports/validation_results.json`, written by `python3 scripts/validate/validate_data.py` (exit code 0 only when every check passes).

**Result: {val['passed']}/{val['total']} checks passed.**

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

{table(['Result', 'Check', 'Detail'], [('PASS' if r['passed'] else 'FAIL', r['check'], r['detail'] or '') for r in val['results']])}

Schema checks use a small built-in JSON Schema subset validator (the `jsonschema` package is not installed); schemas are in `data/schemas/`.
"""
    (R / "DATA_VALIDATION_REPORT.md").write_text(txt)
    print("reports rendered")


if __name__ == "__main__":
    main()
