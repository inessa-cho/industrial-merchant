# Engine Changelog

## 0.3.0 (2026-11-18): final structural rules (Phase 1.2)

Owner decisions fixed in the engine (OPEN_PARAMETERS seventh batch). Each one keeps the behaviour 0.2.0 already had as a provisional default, so **game behaviour is unchanged**: seeds 0-9 give identical play.

- **OP-SHIP-06:** the game always starts with a Tier 1 ship. `start.ship_tier` was removed from the config.
- **OP-CAR-03:** a car upgrade always credits the depreciated value, never pays out, and is atomic. `car.upgrade_trade_in` was removed.
- **OP-INS-01 base / OP-INS-03 model:** purchase-cost premium base and deterministic `floor` loss per commodity, now fixed.
- **OP-ECON-04 / 07 / 08 / 11:**
  - common price bounds;
  - bounded random-walk `K`;
  - price rounding moved from config (`price_rounding`) to `rules.PRICE_ROUNDING`;
  - no news-driven inventory.
- **OP-GAME-13:**
  - The `image` field was removed from public news (`news` and `news_history`).
  - Normal observations and action results now contain no episode IDs or image metadata.
  - New `NewsPresentation` adapter for the UI.
  - The Agent Lab handoff now has an information-access contract.

Compatibility:

- Save format 2 → 3.
- Overrides that use `start.ship_tier`, `car.upgrade_trade_in` or `price_rounding` are rejected.

Golden test:

- `tests/test_portability.py` now hashes behaviour only. Release metadata stored in the final report (engine version, config fingerprint, content version, RNG record) is excluded, so version bumps no longer move it.
- The new digest equals the one computed on 0.2.0 (`c76fcfd`), and the net worth is unchanged at 515,866.4.

New Balance Lab items:

- OP-BAL-06: small-position accident losses.
- OP-BAL-07: ship upgrade credit and capital compounding.

## 0.2.0 (2026-11-18): structural game rules resolved (Phase 1.1)

Owner decisions applied as fixed engine rules (OPEN_PARAMETERS sixth batch):

- **OP-GAME-04:** the start country is always Arvenia. `start.country` was removed from the config.
- **OP-GAME-09:** public news is `{day, headline, body, image}`.
  - Removed: the `news.effect_visibility` switch, the `episode_id` in observations, and the next `episode_id` in `end_day` results.
- **OP-GAME-11:** `RunSave` replaces `SaveManager`.
  - One slot per run, autosaved after every successful action and day transition, with a manual save to the same slot.
  - No historical slots. Persistence is opt-in.
  - The `save` config section was removed.
- **OP-SHIP-05:** a ship upgrade always credits the current ship's depreciated value, using the same model as final valuation. The credit is never paid out. `ship.upgrade_trade_in` was removed.
- **OP-BANK-02/04/05:**
  - Banking works in every active country. `bank.available_countries`, `bank.accrual` and the `bank_unavailable` error were removed.
  - Daily compounding and partial or full repayment are unchanged.
- **OP-INS-01 billing / 04 basis / 05:** unchanged behaviour, now fixed. `billing`, `compensation_price_basis` and `coverage` were removed from the config.
- **OP-HOUSE-02:** the `upgrade_house` action and `house.upgrade_mode` were removed. Replace a house by selling it (random resale rule) and buying at full price.
- **OP-CAR-03 (sale):** the `sell_car` action and `car.can_sell` were removed. The car upgrade treatment stays provisional (`car.upgrade_trade_in`).

Compatibility:

- Save format version 1 → 2. Old saves are rejected.
- Config overrides that use any removed key are rejected with `ConfigError`.

Determinism:

- The golden seed-0 game changed. Its first 49 transactions are identical; the first difference is the Day 5 ship upgrade, which now receives a 2,952.0 credit. Updated in `tests/test_portability.py` after verification.
- Cross-platform hashes are again identical on arm64 (Python 3.9-3.15) and x86_64 (3.11).

Numeric baselines are unchanged.

## 0.1.0 (2026-11-18): initial headless engine (commit ac97a7f)
