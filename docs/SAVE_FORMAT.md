# Save File Format

Format `industrial-merchant-save`, version **3** (engine 0.3.0). Saves from earlier versions (1: engine 0.1.0; 2: engine 0.2.0) are rejected, because the configuration layout changed each time structural switches were removed. Implements GAME_SPEC §11 (OP-GAME-10).

## 1. File

- One UTF-8 JSON object per file, written compactly.
- Writes are atomic: the engine writes a temporary file in the same directory, `fsync`s it, then calls `os.replace`. A crash leaves either the old save or the new one, never a partial file.
- A save can be made only between actions. `Game.to_dict()` raises `SaveError` while an action is running, and autosave runs from a post-action hook once the state is consistent.
- An end-of-game save is about 400 KB. The full internal price history and the observation log account for most of it.

## 2. Save policy (Confirmed 2026-11-18, resolves OP-GAME-11)

`RunSave(path)` is the one save slot of a game run. It is a single file; the CLI default is `saves/run.json`.

- `RunSave(path).attach(game)` writes the slot immediately, then rewrites it after every successful action, including `end_day` (the day transition).
- Rejected actions change nothing and are never written.
- `RunSave.save(game)` is a manual save. It overwrites the same slot.
- There are no other slots and no history. Each write replaces the file atomically, so only the latest state exists.
- `RunSave(path).load()` resumes the run. Attach the loaded game again to keep autosaving.
- Persistence is optional. A `Game` with no `RunSave` attached does no file I/O, which is the normal case for headless batch simulations.
- Cost: about 3.7 ms per autosave on a Mac M1 for a late-game state, which is negligible at interactive pace.

## 3. Top-level fields

| Field | Meaning |
|---|---|
| `format`, `format_version` | `"industrial-merchant-save"`, `3`. Other versions are rejected. |
| `engine_version` | Engine that wrote the save (informational). |
| `content_version`, `content_fingerprint` | Dataset version, plus the SHA-256 of the six engine-loaded data files and the content overrides. Loading rejects a save whose fingerprint differs from the dataset now on disk. |
| `config`, `config_fingerprint` | The full resolved configuration and its SHA-256. The save carries its own parameters, so a Balance Lab game reloads with the same values. |
| `master_seed` | Game seed. |
| `rng` | `implementation`, `version` (`im-rng-1`), `derivation`, `streams`, and `streams: {id: {"state": hex128, "inc": hex128}}` for all seven streams. A different implementation or version is rejected. |
| `state` | Complete game state (§4). |

## 4. `state`

| Key | Content |
|---|---|
| `day`, `phase` | 1-60; `playing` or `finished`. |
| `country`, `moves_left` | Current country and the moves left today. |
| `cash`, `debt_principal`, `debt_interest` | Integer tenths of a credit. |
| `cargo` | `{cid: {"qty": int, "avg": "num/den"}}`. The average purchase price is an exact fraction in tenths. |
| `ship`, `house`, `car` | `{tier, acquired_day, base_value}`, `{tier, purchase_price, acquired_day}` and `{tier, price, acquired_day}`, or `null`. |
| `insurance` | `{"active": bool}`. |
| `ref_price` | `P[i,t]` per commodity, as floats (JSON round-trips them exactly). |
| `k` | Random-walk state of `K` for every market opened so far. |
| `markets` | Today's open markets: `{"A/steel": {price, k, q (generated), available (after trades)}}`. |
| `news_schedule` | All 60 episode IDs in day order. |
| `history` | Internal per-day record: `episode_id`, `ref`, `local`, `inventory`. This is privileged. |
| `observations` | The player's dated observation log. |
| `transactions` | Every successful action with its outcome, including revealed house adjustments, accident results and premiums. |
| `interest_paid`, `premiums_paid`, `compensation_received`, `seq` | Running totals and the action counter. |
| `final` | The stored final report once the game has finished, otherwise `null`. Never recomputed. |

## 5. Guarantees (tested)

- Saving, loading and continuing with the same actions produces the same full state and final report as an uninterrupted game. This is tested at several cut points, including mid-day.
- Reloading cannot reroll anything: RNG states are restored exactly, and revealed outcomes and the final report are stored values.
- Corrupted or incompatible saves are rejected with `SaveError`. The checks cover format, version, RNG version, content fingerprint and config fingerprint.

Changing this layout requires a `format_version` bump and a migration or rejection path.
