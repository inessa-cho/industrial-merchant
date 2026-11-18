# Content Specification

## 1. News Episodes (Confirmed)

- **60** fictional news episodes in total, one per game day.
- Each episode is reconstructed from real technology or economic news. Real names of companies, people, and countries are replaced with fictional equivalents.
- Language: English.
- Each episode has:
  - A headline (`fictional_headline`)
  - A short, humorous body of **3 lines** (`fictional_body`)
  - Structured price-effect data (`direct_effects`)
  - One matching editorial cartoon spot illustration, square 1:1 (`image_asset_filename`, see [ASSET_SPEC.md](ASSET_SPEC.md) §2)
- Fictional text names only the fictional countries active in the episode's tier (Arvenia, Belvaria, Corvantis from tier 1; Dalmora from tier 2; Estovia from tier 3; Feronica from tier 4).
- No LLM is needed at runtime to show or generate news.

## 2. Difficulty Bands (Confirmed)

| Tier (`tier`) | Days | Episodes | Directly affected commodities per episode |
|---|---|---|---|
| 1 | 1–30 | 30 | 3 |
| 2 | 31–40 | 10 | 4 |
| 3 | 41–50 | 10 | 5 |
| 4 | 51–60 | 10 | 6 |

- Each episode belongs to exactly one tier (difficulty band).
- Order is shuffled within its band using the game seed.

## 3. Structured Effect Data (Confirmed fields)

Each episode stores, for each directly affected commodity:

- Commodity ID
- Direction (up / down)
- Change rate (the `d[i,t]` value)

Episodes are stored as **JSONL** in `data/news/episodes.jsonl`, one episode per line, with per-tier copies in `data/news/tier_1.json` ... `tier_4.json`. The canonical format is the JSON Schema [`data/schemas/episode.schema.json`](../data/schemas/episode.schema.json) (Confirmed, resolves `OP-CONTENT-04`); unknown fields are rejected. Example record, pretty-printed:

```json
{
  "episode_id": "news-001",
  "tier": 1,
  "days": "1-30",
  "source_event_ids": ["evt-0006"],
  "source_article_ids": ["art-9462f94a3b"],
  "source_urls": ["https://..."],
  "source_refs": [{"outlet": "CNBC", "published_at": "2026-01-10T12:00:00+00:00", "headline": "...", "cluster_outlets": ["CNBC"]}],
  "factual_event_summary": "...",
  "fictional_headline": "...",
  "fictional_body": ["...", "...", "..."],
  "direct_effects": [
    {"commodity_id": "memory_chips", "direction": "up", "rate": 0.16},
    {"commodity_id": "ai_servers", "direction": "up", "rate": 0.08},
    {"commodity_id": "laptops_pcs", "direction": "up", "rate": 0.06}
  ],
  "effect_rationale": "...",
  "visual_concept": "...",
  "image_prompt_suggestion": "...",
  "image_asset_filename": "news-001.png",
  "image_status": "pending_owner_midjourney",
  "text_origin": "...",
  "source_note": "Inspired by <outlet>, <date>: <headline>"
}
```

| Field | Used by | Meaning |
|---|---|---|
| `episode_id` | engine | `news-NNN`, unique; also names the image |
| `tier` | engine | 1-4; selects the band and the shuffle group |
| `fictional_headline`, `fictional_body` | engine (UI) | Headline and exactly three body lines, English |
| `direct_effects[]` | engine | `commodity_id`, `direction` (`up`/`down`), `rate` = `d[i,t]` |
| `image_asset_filename` | engine (UI) | `news-NNN.png` |
| `days` | data check | Day range of the tier |
| `source_event_ids`, `source_article_ids`, `source_urls`, `source_refs`, `factual_event_summary`, `source_note` | provenance | Trace to the news corpus; not shown in game |
| `effect_rationale` | review / Balance Lab | Why each effect has its direction |
| `visual_concept`, `image_prompt_suggestion`, `image_status` | asset production | Approved visual idea, the complete Midjourney prompt (ASSET_SPEC §2.2) and status |
| `text_origin` | provenance | How the text was written |

- The number of `direct_effects` entries must equal the tier's required count, with no commodity repeated.
- The sign of `rate` must match `direction`.
- Effects only target commodities unlocked in that tier, and text names only countries active in that tier (GAME_SPEC §2.2, `OP-GAME-01`). Violations reject the dataset (`OP-GAME-02`); nothing is repaired at runtime.
- Supply-chain effects are **not** stored per episode; they are computed from `W` at runtime.
- All rules are enforced by `scripts/validate/validate_data.py`.

Resolved:

- `OP-CONTENT-02` (structural): an episode affects exactly the tier's number of distinct commodities, only commodities open in at least two markets in that tier, and its text names only countries active in that tier.
- `OP-CONTENT-01` (baseline): per-tier magnitude ranges 0.05-0.18, 0.22, 0.25, 0.28 and the current episode rates (`initial_parameters.json` `news.direct_rate_range_by_tier`).
- `OP-CONTENT-03` (baseline): tier 1 may be one-directional, tiers 2-4 need at least one up and one down effect (`news.min_effects_per_direction_by_tier`).

Baseline values may be tuned by Balance Lab; the validator reads them from `initial_parameters.json`.

### 3.1 Source dates

`source_refs[].published_at_status` records how a source date is known: `from_feed`, `inferred_from_url` (date path in the URL) or `unverified`. An unverified date stays `null` and is labelled "publication date unverified" in `source_note`; dates are never estimated. In v1.0.1 to v1.0.3 only `news-054` (Nikkei Asia) is unverified.

## 4. Tone and Safety (Confirmed intent)

- Humorous and light, but grounded in plausible industry dynamics.
- Fictional entities only; no real people, companies, or countries named.
- No reproduction of copyrighted article text.
