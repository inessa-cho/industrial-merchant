# Content Specification

## 1. News Episodes (Confirmed)

- **60** fictional news episodes in total, one per game day.
- Each episode is reconstructed from real technology or economic news. Real names of companies, people, and countries are replaced with fictional equivalents.
- Language: English.
- Each episode has:
  - A title
  - A short, humorous body of **3 lines**
  - Structured price-effect data
  - One matching 8-bit pixel art image (see [ASSET_SPEC.md](ASSET_SPEC.md))
- No LLM is needed at runtime to show or generate news.

## 2. Difficulty Bands (Confirmed)

| Band | Days | Episodes | Directly affected commodities per episode |
|---|---|---|---|
| 1 | 1–30 | 30 | 3 |
| 2 | 31–40 | 10 | 4 |
| 3 | 41–50 | 10 | 5 |
| 4 | 51–60 | 10 | 6 |

- Each episode belongs to exactly one band.
- Order is shuffled within its band using the game seed.

## 3. Structured Effect Data (Confirmed fields)

Each episode stores, for each directly affected commodity:

- Commodity ID
- Direction (up / down)
- Change rate (the `d[i,t]` value)

Episodes are stored as **JSONL**, one episode per line, validated by a JSON Schema (`OP-DATA-09`, resolved). Illustrative record, shown pretty-printed (field names not final; in the file each record is one line):

```json
{
  "id": "news-001",
  "band": 1,
  "title": "...",
  "body": ["...", "...", "..."],
  "effects": [
    {"commodity": "<commodity_id>", "direction": "up", "rate": "<open>"},
    {"commodity": "<commodity_id>", "direction": "down", "rate": "<open>"},
    {"commodity": "<commodity_id>", "direction": "up", "rate": "<open>"}
  ],
  "image": "news-001.png",
  "source_note": "Inspired by <outlet>, <date>, <short description>"
}
```

- The number of `effects` entries must equal the band's required count.
- The sign of `rate` must match `direction`.
- Supply-chain effects are **not** stored per episode; they are computed from `W` at runtime.

Open: `OP-CONTENT-01` allowed range of direct change rates per band, `OP-CONTENT-02` whether effects must target commodities sold in currently active countries, `OP-CONTENT-03` minimum mix of up/down effects per episode.

## 4. Tone and Safety (Confirmed intent)

- Humorous and light, but grounded in plausible industry dynamics.
- Fictional entities only; no real people, companies, or countries named.
- No reproduction of copyrighted article text.
