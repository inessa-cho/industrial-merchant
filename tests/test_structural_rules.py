"""Regression tests for the structural rules fixed in Phase 1.2 (engine 0.3.0, OPEN_PARAMETERS seventh batch)."""
import json, re, unittest
from decimal import Decimal, ROUND_HALF_UP
from fractions import Fraction

from helpers import new_game, go_to_day, full_state, zero_noise, PlayerInterface, DiagnosticAccess
from industrial_merchant import Config, ConfigError, NewsPresentation, rng, rules
from industrial_merchant.money import round_price
from scripted_policy import play_game

RICH = {"start": {"cash": 500000}}


def half_up(x):
    if isinstance(x, Fraction):
        x = Decimal(x.numerator) / Decimal(x.denominator)
    return int(Decimal(x).to_integral_value(rounding=ROUND_HALF_UP))


class TestStartingShip(unittest.TestCase):
    def test_always_tier_one(self):
        for seed in (1, 2):
            g = new_game(seed, overrides={"ship": {"tiers": [{"tier": 1, "capacity": 55, "upgrade_cost": 0, "base_value": 1234},
                                                             {"tier": 2, "capacity": 90, "upgrade_cost": 9000, "base_value": 9000}]}})
            self.assertEqual(g.s["ship"], {"tier": 1, "acquired_day": 1, "base_value": 12340})   # tier fixed, numbers configurable
            self.assertEqual(g.capacity(), 55)
        with self.assertRaises(ConfigError):
            Config.load(overrides={"start": {"ship_tier": 2}})


class TestCarUpgradeCredit(unittest.TestCase):
    def test_credit_equals_final_valuation_model_and_is_atomic(self):
        g = new_game(201, overrides=RICH)
        g.act({"type": "buy_car", "tier": 1})
        go_to_day(g, 11)
        credit = g.car_value()
        self.assertEqual(credit, half_up(Decimal(30000) * max(Decimal("0.2"), (1 - Decimal("0.015")) ** 10)))
        cash = g.s["cash"]
        r = g.act({"type": "upgrade_car", "tier": 3})
        self.assertEqual(g.s["cash"], cash - (300000 - credit))
        self.assertEqual(g.s["transactions"][-1]["trade_in"], credit)
        self.assertEqual(g.s["car"], {"tier": 3, "price": 300000, "acquired_day": 11})
        self.assertEqual(g.act({"type": "upgrade_car", "tier": 2}).error_code, "not_an_upgrade")
        self.assertEqual(g.act({"type": "sell_car"}).error_code, "unknown_action")
        # insufficient cash after credit: rejected, nothing changes
        g2 = new_game(202, overrides={"start": {"cash": 3000 + 6000}})
        g2.act({"type": "buy_car", "tier": 1})
        before = full_state(g2)
        self.assertEqual(g2.act({"type": "upgrade_car", "tier": 2}).error_code, "insufficient_cash")   # 10000 - 3000 > 6000
        self.assertEqual(full_state(g2), before)
        with self.assertRaises(ConfigError):
            Config.load(overrides={"car": {"upgrade_trade_in": "none"}})

    def test_excess_credit_never_paid_out(self):
        ov = {**RICH, "car": {"tiers": [{"tier": 1, "price": 5000}, {"tier": 2, "price": 1000}]}}
        g = new_game(203, overrides=ov)
        g.act({"type": "buy_car", "tier": 1})
        cash = g.s["cash"]
        self.assertTrue(g.act({"type": "upgrade_car", "tier": 2}).ok)
        self.assertEqual(g.s["cash"], cash)


class TestInsuranceAndLosses(unittest.TestCase):
    def test_premium_on_purchase_cost_basis_not_market_value(self):
        g = new_game(211, overrides={"insurance": {"accident_probability_per_move": 0.0}})
        g.act({"type": "buy", "commodity": "steel", "quantity": 10})
        g.act({"type": "buy", "commodity": "logic_chips", "quantity": 12})
        g.act({"type": "set_insurance", "active": True})
        basis = sum(h["qty"] * Fraction(h["avg"]) for h in g.s["cargo"].values())
        go_to_day(g, 9)                       # market prices have moved since purchase
        moved = sum(h["qty"] * g.s["markets"][f"A/{c}"]["price"] for c, h in g.s["cargo"].items())
        self.assertNotEqual(moved, basis)
        cash = g.s["cash"]
        r = g.act({"type": "travel", "country": "B"})
        expect = half_up(basis * Fraction(Decimal("0.02")))
        self.assertEqual(round(r.details["premium"] * 10), expect)
        self.assertEqual(g.s["cash"], cash - expect)
        g.act({"type": "sell", "commodity": "steel", "quantity": 10})
        g.act({"type": "sell", "commodity": "logic_chips", "quantity": 12})
        self.assertEqual(g.act({"type": "travel", "country": "C"}).details["premium"], 0.0)   # empty hold: no premium
        with self.assertRaises(ConfigError):
            Config.load(overrides={"insurance": {"billing": "market_value"}})

    def test_per_commodity_loss_rounds_down(self):
        g = new_game(212, overrides={"start": {"cash": 50000}, "insurance": {"accident_probability_per_move": 1.0}})
        buys = {"steel": 3, "logic_chips": 4, "memory_chips": 7, "display_panels": 8}
        for c, q in buys.items():
            g.act({"type": "buy", "commodity": c, "quantity": q})
        r = g.act({"type": "travel", "country": "B"})
        self.assertTrue(r.details["accident"])
        self.assertEqual(r.details["lost"], {"logic_chips": 1, "memory_chips": 1, "display_panels": 2})   # 3 x 0.25 -> 0
        self.assertEqual({c: h["qty"] for c, h in g.s["cargo"].items()},
                         {"steel": 3, "logic_chips": 3, "memory_chips": 6, "display_panels": 6})
        self.assertEqual(g.rng.get_state()["transport_accidents"], self._after_one_draw(212))      # one draw, no selection draws

    @staticmethod
    def _after_one_draw(seed):
        r = rng.derive(seed, "transport_accidents")
        r.next64()
        return r.get_state()


class TestPriceModel(unittest.TestCase):
    def test_common_bounds_for_all_commodities(self):
        ov = zero_noise()
        ov["economy"].update({"price_bounds": {"L": 0.97, "U": 1.03}, "sanity_threshold": 1.0})
        g = new_game(221, overrides=ov)
        go_to_day(g, 60)
        lo_hits, hi_hits = set(), set()
        for h in g.s["history"]:
            for c, p in h["ref"].items():
                p0 = g.content.commodities[c]["base_price"]
                self.assertTrue(0.97 * p0 - 1e-9 <= p <= 1.03 * p0 + 1e-9, c)
                lo_hits |= {c} if p == 0.97 * p0 else set()
                hi_hits |= {c} if p == 1.03 * p0 else set()
        self.assertGreater(len(lo_hits | hi_hits), 10)          # the same multipliers bind across many commodities
        for bad in ({"economy": {"price_bounds": {"scope": "per_commodity"}}},
                    {"economy": {"price_bounds": {"per_commodity": {"steel": [0.5, 2]}}}}):
            with self.assertRaises(ConfigError):
                Config.load(overrides=bad)

    def test_k_is_bounded_random_walk(self):
        seed = 222
        g = new_game(seed)
        kv = g.config["economy"]["k_variation"]
        z = rng.derive(seed, "country_market_variation")
        prev = {}
        clamped = walked = 0
        for day in range(1, 61):
            tier = rules.tier_of_day(day)
            for key in g.content.market_order:
                step = z.normal(0.0, kv["step_sd"])
                if not g.content.market_open(key, tier):
                    continue
                base = g.content.markets[key]["base_k"]
                lo, hi = base * (1 - kv["max_deviation_from_base"]), base * (1 + kv["max_deviation_from_base"])
                start = prev.get(key, base)
                expect = min(max(start + step, lo), hi)
                self.assertEqual(g.s["history"][day - 1]["local"][key], round_price(g.s["history"][day - 1]["ref"][g.content.markets[key]["commodity"]] * expect, rules.PRICE_ROUNDING), (day, key))
                clamped += expect in (lo, hi)
                walked += abs(expect - base) > 2 * kv["step_sd"]       # accumulated far beyond one step: a walk, not fresh draws
                prev[key] = expect
            if day < 60:
                g.end_day()
        self.assertGreater(clamped, 0)
        self.assertGreater(walked, 100)
        with self.assertRaises(ConfigError):
            Config.load(overrides={"economy": {"k_variation": {"process": "independent_draws"}}})

    def test_rounding_boundaries(self):
        R = rules.PRICE_ROUNDING
        cases = {0.01: 1, 0.05: 1, 0.15: 2, 12.34: 123, 12.35: 124, 99.94: 999, 99.95: 1000, 99.99: 1000,
                 100.0: 1000, 100.49: 1000, 100.5: 1010, 101.5: 1020, 245.5: 2460, 999.4999: 9990}
        for v, tenths in cases.items():
            self.assertEqual(round_price(v, R), tenths, v)
        with self.assertRaises(ConfigError):
            Config.load(overrides={"price_rounding": {"threshold": 50, "step_below": 0.1, "step_at_or_above": 1}})

    def test_news_never_changes_inventory(self):
        g = new_game(224, overrides={"economy": {"inventory_u": {"bounds": [0.0, 0.0]}}})
        for day in range(1, 61):
            for key, mk in g.s["markets"].items():
                self.assertEqual(mk["q"], g.content.markets[key]["base_stock"], (day, key))   # inventory = B, whatever the news
            if day < 60:
                g.end_day()


class TestInformationBoundary(unittest.TestCase):
    ID_RE = re.compile(r"news-\d{3}|\.png|assets/|image", re.I)

    def test_no_episode_ids_or_image_metadata_anywhere_public(self):
        g = new_game(231, overrides=RICH)
        p = PlayerInterface(g)
        texts = [json.dumps(p.public_info())]
        results = []
        while not p.is_finished():
            texts.append(json.dumps(p.observe()))
            texts.append(json.dumps(p.valid_actions()))
            for a in ({"type": "buy", "commodity": "steel", "quantity": 1}, {"type": "travel", "country": "B"},
                      {"type": "sell", "commodity": "steel", "quantity": 1}, {"type": "fly"}):
                results.append(p.act(a).to_dict())
            results.append(p.end_day().to_dict())
        texts += [json.dumps(results), json.dumps(p.final_report()), json.dumps(p.observation_log()), json.dumps(p.observe())]
        for t in texts:
            self.assertIsNone(self.ID_RE.search(t), self.ID_RE.search(t) and t[max(0, self.ID_RE.search(t).start() - 60):][:120])

    def test_ui_presentation_adapter(self):
        g = new_game(232)
        go_to_day(g, 7)
        ui = NewsPresentation(g)
        cur = ui.current_image()
        self.assertEqual(set(cur), {"day", "image_path"})
        self.assertEqual(cur, {"day": 7, "image_path": "assets/news/" + g.content.episodes[g.s["news_schedule"][6]]["image"]})
        for d in range(1, 8):
            self.assertRegex(ui.image_for_day(d)["image_path"], r"^assets/news/news-\d{3}\.png$")
        for bad in (0, 8, 60, "3", True):
            with self.assertRaises(ValueError):
                ui.image_for_day(bad)                                      # no future (or invalid) days
        self.assertEqual([n for n in dir(ui) if not n.startswith("_")], ["current_image", "image_for_day"])
        self.assertNotIn("presentation", " ".join(dir(PlayerInterface(g))))


class TestBehaviourUnchanged(unittest.TestCase):
    def test_scripted_game_reproduces_0_2_0(self):
        """0.3.0 fixes switches at their 0.2.0 defaults, so play must be identical (net worth pinned from c76fcfd)."""
        expected = {0: 515866.4, 1: 546960.6, 2: 680752.8, 3: 629366.8}
        for seed, nw in expected.items():
            g = new_game(seed)
            play_game(PlayerInterface(g))
            self.assertEqual(g.final_report()["net_worth"], nw, seed)


if __name__ == "__main__":
    unittest.main()
