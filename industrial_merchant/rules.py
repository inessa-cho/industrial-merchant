"""Structural game rules (confirmed in GAME_SPEC; changing any of these needs a spec revision, not a config change)."""

DAYS = 60                                   # GAME_SPEC §1
MOVES_PER_DAY = 3                           # GAME_SPEC §3
TIER_DAYS = {1: (1, 30), 2: (31, 40), 3: (41, 50), 4: (51, 60)}   # GAME_SPEC §2
EFFECTS_PER_EPISODE = {1: 3, 2: 4, 3: 5, 4: 6}                     # GAME_SPEC §2, OP-CONTENT-02
COUNTRY_UNLOCK_TIER = {"A": 1, "B": 1, "C": 1, "D": 2, "E": 3, "F": 4}  # GAME_SPEC §2
COUNTRY_NAMES = {"A": "Arvenia", "B": "Belvaria", "C": "Corvantis", "D": "Dalmora", "E": "Estovia", "F": "Feronica"}  # OP-DATA-07
COMMODITY_COUNT = 24                        # OP-DATA-04
MIN_OPEN_MARKETS_TO_UNLOCK = 2              # GAME_SPEC §2.1
HOUSE_ADJUSTMENT_LIMIT = 0.2                # GAME_SPEC §8.1: [-20%, +20%]
COUNTRIES = tuple(sorted(COUNTRY_UNLOCK_TIER))

# Resolved 2026-11-18 (Phase 1.1, owner decision). Structural, not configurable:
START_COUNTRY = "A"                         # OP-GAME-04: the player starts in Arvenia
NEWS_FIELDS_VISIBLE = ("headline", "body")  # OP-GAME-09: no effect data, affected-commodity lists or future news
# OP-GAME-11: one save slot per run, autosave after every successful action (saves.RunSave); optional for batch runs
# OP-SHIP-05: upgrade credit = depreciated value of the current ship (same model as final valuation); no ship sale
# OP-BANK-02/04/05: daily compounding, partial and full repayment, banking in every active country
# OP-INS-01/04/05: premium per move while insurance is active; compensation on average purchase cost x rate
# OP-HOUSE-02: no upgrade action; replacing a house = sell (random resale rule) then buy
# OP-CAR-03 (part): cars cannot be sold


def tier_of_day(day):
    for t, (a, b) in TIER_DAYS.items():
        if a <= day <= b:
            return t
    raise ValueError(f"day {day} outside 1..{DAYS}")


def active_countries(tier):
    return tuple(c for c in COUNTRIES if COUNTRY_UNLOCK_TIER[c] <= tier)


def market_key(country, commodity):
    return f"{country}/{commodity}"
