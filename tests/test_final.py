import copy, json, unittest
from fractions import Fraction
from decimal import Decimal, ROUND_HALF_UP

from helpers import new_game, go_to_day
from industrial_merchant import rules


def half_up(fr):
    return int((Decimal(fr.numerator) / Decimal(fr.denominator)).to_integral_value(rounding=ROUND_HALF_UP))

BIG = {"start": {"cash": 400000}, "ship": {"tiers": [{"tier": 1, "capacity": 4000, "upgrade_cost": 0, "base_value": 3000}]}}


class TestFinalEvaluation(unittest.TestCase):
    def finished_game(self, seed=201, setup=None, overrides=BIG):
        g = new_game(seed, overrides=overrides)
        if setup:
            setup(g)
        go_to_day(g, 60)
        return g

    def test_cross_country_mean_cargo_valuation(self):
        def setup(g):
            g.act({"type": "buy", "commodity": "steel", "quantity": 20})
            g.act({"type": "buy", "commodity": "copper", "quantity": 10})
            g.act({"type": "take_loan", "amount": 3000})
        g = self.finished_game(setup=setup)
        prices60 = {k: v["price"] for k, v in g.s["markets"].items()}
        g.act({"type": "travel", "country": "F"})     # final country must not matter
        g.end_day()
        rep = g.final_report()
        total = 0
        for line in rep["cargo"]:
            cid = line["commodity"]
            cs = g.content.registered[cid]
            self.assertEqual(sorted(line["countries"]), sorted(cs))                  # all registered, nothing else
            mean = Fraction(sum(prices60[rules.market_key(c, cid)] for c in cs), len(cs))
            self.assertAlmostEqual(line["mean_price"], float(mean) / 10)
            v = half_up(line["quantity"] * mean)
            self.assertEqual(round(line["value"] * 10), v)
            total += v
        cd = rep["components_deci_credits"]
        self.assertEqual(cd["cargo"], total)
        self.assertEqual(cd["net_worth"], cd["cash"] + cd["cargo"] + cd["house"] + cd["car"] + cd["ship"] - cd["debt"])
        self.assertGreater(cd["debt"], 30000)          # loan plus interest deducted
        self.assertGreater(cd["ship"], 0)              # depreciated ship value included
        self.assertEqual(cd["ship"], g.ship_value(final=True))
        self.assertIn("steel", g.s["cargo"])           # no forced liquidation

    def test_zero_inventory_market_included_and_unregistered_excluded(self):
        g = self.finished_game(202)
        # Day 60: buy a market empty, then hold that cargo
        key = "A/steel"
        avail = g.s["markets"][key]["available"]
        self.assertTrue(g.act({"type": "buy", "commodity": "steel", "quantity": avail}).ok)
        self.assertEqual(g.s["markets"][key]["available"], 0)
        g.end_day()
        line = next(l for l in g.final_report()["cargo"] if l["commodity"] == "steel")
        self.assertIn("A", line["countries"])                                       # zero-inventory price still counts
        not_reg = [c for c in rules.COUNTRIES if c not in g.content.registered["steel"]]
        for c in not_reg:
            self.assertNotIn(c, line["countries"])
        self.assertEqual(len(line["countries"]), len(g.content.registered["steel"]))

    def test_report_is_immutable_and_survives_save_load(self):
        from industrial_merchant import Game
        g = self.finished_game(203, setup=lambda g: g.act({"type": "buy_house", "tier": 1}))
        g.end_day()
        rep = g.final_report()
        self.assertEqual(rep, g.final_report())
        mutated = g.final_report()
        mutated["net_worth"] = 0
        self.assertEqual(g.final_report(), rep)                                    # callers get copies
        g2 = Game.from_dict(json.loads(json.dumps(g.to_dict())))
        self.assertEqual(g2.final_report(), rep)                                   # reloading never rerolls
        self.assertEqual(g2.observe()["final_report"], rep)

    def test_no_house_no_car(self):
        g = self.finished_game(204, overrides=None)
        g.end_day()
        rep = g.final_report()
        self.assertEqual((rep["house"]["value"], rep["car"]["value"]), (0.0, 0.0))
        self.assertIsNone(rep.get("house", {}).get("a_final"))


if __name__ == "__main__":
    unittest.main()
