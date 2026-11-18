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


def tier_of_day(day):
    for t, (a, b) in TIER_DAYS.items():
        if a <= day <= b:
            return t
    raise ValueError(f"day {day} outside 1..{DAYS}")


def active_countries(tier):
    return tuple(c for c in COUNTRIES if COUNTRY_UNLOCK_TIER[c] <= tier)


def market_key(country, commodity):
    return f"{country}/{commodity}"
