"""Privileged diagnostic and experimental access (oracle agents, Balance Lab, tests).

Everything here reveals hidden state: live markets in other countries, the future news order, reference
prices, market coefficients K, the full internal price history and RNG states. It is deliberately a separate
class that must be constructed explicitly from a ``Game``; ``Game.observe()`` and ``PlayerInterface`` never
return any of it. Agents using this module are oracle agents (Agent Lab EXPERIMENT_SPEC §2).
"""
import copy

from .money import to_credits
from .rules import market_key


class DiagnosticAccess:
    PRIVILEGED = True

    def __init__(self, game):
        self._g = game

    def all_markets_today(self):
        """Live price/inventory of every open market in every country (hidden from players)."""
        return {k: {"price": to_credits(v["price"]), "available": v["available"], "generated_inventory": v["q"], "k": v["k"]}
                for k, v in self._g.s["markets"].items()}

    def reference_prices(self):
        return dict(self._g.s["ref_price"])

    def market_coefficients(self):
        return dict(self._g.s["k"])

    def news_schedule(self):
        """Full 60-day episode order, including future days."""
        return list(self._g.s["news_schedule"])

    def future_news(self):
        g = self._g
        return [{"day": d, **copy.deepcopy(g.content.episodes[e])} for d, e in enumerate(g.s["news_schedule"], 1) if d > g.s["day"]]

    def price_history(self):
        """Internal full history: per elapsed day, reference prices, local prices (deci-credits) and generated inventory."""
        return copy.deepcopy(self._g.s["history"])

    def price_history_jsonl(self):
        import json
        return "".join(json.dumps(h, separators=(",", ":")) + "\n" for h in self._g.s["history"])

    def rng_states(self):
        return self._g.rng.get_state()

    def transactions(self):
        return copy.deepcopy(self._g.s["transactions"])

    def state(self):
        return copy.deepcopy(self._g.s)

    def snapshot(self):
        """Independent copy of the whole game for look-ahead experiments."""
        return self._g.snapshot()

    def day_snapshot(self):
        """Compact per-day record for analysis logs."""
        g = self._g
        return {"day": g.s["day"], "country": g.s["country"], "cash": to_credits(g.s["cash"]), "debt": to_credits(g.debt_total()),
                "cargo": {c: h["qty"] for c, h in g.s["cargo"].items()}, "ref": dict(g.s["ref_price"]),
                "local": {k: to_credits(v["price"]) for k, v in g.s["markets"].items()}}

    def local_price(self, country, commodity):
        mk = self._g.s["markets"].get(market_key(country, commodity))
        return to_credits(mk["price"]) if mk else None
