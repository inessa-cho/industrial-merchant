import json, unittest
from decimal import Decimal, ROUND_HALF_UP, ROUND_FLOOR
from fractions import Fraction

from helpers import new_game, go_to_day, market_of, full_state
from industrial_merchant import rng
from industrial_merchant.rng import PCG64

RICH = {"start": {"cash": 500000}}


def half_up(x):
    if isinstance(x, Fraction):
        x = Decimal(x.numerator) / Decimal(x.denominator)
    return int(Decimal(x).to_integral_value(rounding=ROUND_HALF_UP))


class TestTradeRejections(unittest.TestCase):
    def setUp(self):
        self.g = new_game(51)

    def check(self, action, code):
        before = full_state(self.g)
        r = self.g.act(action)
        self.assertFalse(r.ok, action)
        self.assertEqual(r.error_code, code, (action, r.message))
        self.assertEqual(full_state(self.g), before, f"rejected {action} changed state")

    def test_insufficient_cash(self):
        g = new_game(52, overrides={"start": {"cash": 10}})
        mk = market_of(g, "A", "copper")
        self.g = g
        self.assertGreater(mk["price"], 10 * 10)
        self.check({"type": "buy", "commodity": "copper", "quantity": 1}, "insufficient_cash")

    def test_insufficient_capacity(self):
        g = new_game(53, overrides=RICH)
        self.g = g
        mk = market_of(g, "A", "logic_chips")
        self.assertGreater(mk["available"], 40)
        self.check({"type": "buy", "commodity": "logic_chips", "quantity": 41}, "insufficient_capacity")
        self.assertTrue(g.act({"type": "buy", "commodity": "logic_chips", "quantity": 40}).ok)
        self.check({"type": "buy", "commodity": "logic_chips", "quantity": 1}, "insufficient_capacity")

    def test_insufficient_inventory(self):
        mk = market_of(self.g, "A", "ai_servers")
        self.check({"type": "buy", "commodity": "ai_servers", "quantity": mk["available"] + 1}, "insufficient_inventory")

    def test_selling_unowned(self):
        self.check({"type": "sell", "commodity": "steel", "quantity": 1}, "insufficient_cargo")
        self.g.act({"type": "buy", "commodity": "steel", "quantity": 2})
        self.check({"type": "sell", "commodity": "steel", "quantity": 3}, "insufficient_cargo")

    def test_locked_and_unregistered_markets(self):
        self.check({"type": "buy", "commodity": "coal", "quantity": 1}, "market_not_open")          # A registers coal, opens tier 3
        self.check({"type": "buy", "commodity": "solar_panels", "quantity": 1}, "market_not_registered")  # not sold in A
        self.check({"type": "sell", "commodity": "solar_panels", "quantity": 1}, "market_not_registered")
        self.check({"type": "buy", "commodity": "gold", "quantity": 1}, "unknown_commodity")

    def test_bad_parameters(self):
        for q in (0, -1, 1.5, "3", True, None):
            self.check({"type": "buy", "commodity": "steel", "quantity": q}, "invalid_parameter")
        self.check({"type": "fly"}, "unknown_action")
        self.check({"type": "take_loan", "amount": 0.05}, "invalid_parameter")
        self.check({"type": "take_loan", "amount": "lots"}, "invalid_parameter")
        self.check({"type": "set_insurance", "active": 1}, "invalid_parameter")
        self.assertEqual(self.g.act("buy").error_code, "unknown_action")

    def test_valid_actions_all_succeed(self):
        g = new_game(54, overrides=RICH)
        for _ in range(3):
            for a in g.valid_actions():
                if a["type"] in ("end_day", "travel", "sell_house"):
                    continue
                snap = g.snapshot()
                act = {k: v for k, v in a.items() if k in ("type", "commodity", "country", "tier", "active")}
                if "max_quantity" in a:
                    act["quantity"] = a["max_quantity"]
                if "max_amount" in a:
                    act["amount"] = a["max_amount"]
                self.assertTrue(snap.act(act).ok, act)
            g.end_day()


class TestBank(unittest.TestCase):
    def test_loan_and_daily_compound_interest(self):
        g = new_game(61)
        cash0 = g.s["cash"]
        self.assertTrue(g.act({"type": "take_loan", "amount": 1000}).ok)
        self.assertEqual((g.s["cash"], g.s["debt_principal"]), (cash0 + 10000, 10000))   # cash and debt rise equally
        rate = Decimal(repr(g.config["bank"]["interest_rate_per_day"]))
        debt = 10000
        for _ in range(10):
            g.end_day()
            debt += half_up(Decimal(debt) * rate)
            self.assertEqual(g.debt_total(), debt)
        self.assertEqual(g.s["debt_interest"], debt - 10000)
        # repayment goes to interest first
        interest = g.s["debt_interest"]
        g.act({"type": "repay_loan", "amount": interest / 10 + 1})
        self.assertEqual((g.s["debt_interest"], g.s["debt_principal"]), (0, 10000 - 10))
        g.act({"type": "repay_loan", "amount": g.debt_total() / 10})
        self.assertEqual(g.debt_total(), 0)

    def test_limits(self):
        g = new_game(62)
        lim = g.config["bank"]["loan_limit"]
        self.assertTrue(g.act({"type": "take_loan", "amount": lim}).ok)
        before = full_state(g)
        self.assertEqual(g.act({"type": "take_loan", "amount": 0.1}).error_code, "loan_limit_exceeded")
        self.assertEqual(g.act({"type": "repay_loan", "amount": lim + 1}).error_code, "repay_exceeds_debt")
        self.assertEqual(full_state(g), before)
        g2 = new_game(63)
        self.assertEqual(g2.act({"type": "repay_loan", "amount": 1}).error_code, "nothing_to_repay")

    def test_bank_in_every_active_country(self):
        from industrial_merchant import Config, ConfigError
        g = new_game(64)
        go_to_day(g, 51)
        for c in ("B", "C", "F"):
            g.act({"type": "travel", "country": c})
            self.assertTrue(g.act({"type": "take_loan", "amount": 10}).ok, c)
            self.assertTrue(g.act({"type": "repay_loan", "amount": 5}).ok, c)   # partial repayment
        self.assertTrue(g.act({"type": "repay_loan", "amount": g.debt_total() / 10}).ok)  # full repayment
        self.assertEqual(g.debt_total(), 0)
        with self.assertRaises(ConfigError):
            Config.load(overrides={"bank": {"available_countries": ["B"]}})


class TestShip(unittest.TestCase):
    def test_upgrade_rules(self):
        g = new_game(71, overrides=RICH)
        self.assertEqual(g.capacity(), 40)
        self.assertEqual(g.act({"type": "upgrade_ship", "tier": 1}).error_code, "not_an_upgrade")
        cash = g.s["cash"]
        credit = g.ship_value()
        self.assertTrue(g.act({"type": "upgrade_ship", "tier": 3}).ok)   # tiers may be skipped
        self.assertEqual(g.capacity(), 160)
        self.assertEqual(g.s["cash"], cash - (260000 - credit))          # depreciated value of the old ship credited
        for t in (1, 2, 3):
            self.assertEqual(g.act({"type": "upgrade_ship", "tier": t}).error_code, "not_an_upgrade")   # no downgrade
        self.assertEqual(g.act({"type": "upgrade_ship", "tier": 9}).error_code, "invalid_tier")
        self.assertNotIn("sell_ship", [a["type"] for a in g.valid_actions()])                       # ships cannot be sold
        self.assertEqual(g.act({"type": "sell_ship"}).error_code, "unknown_action")
        g2 = new_game(72)
        self.assertEqual(g2.act({"type": "upgrade_ship", "tier": 2}).error_code, "insufficient_cash")

    def test_upgrade_credit_uses_final_valuation_model(self):
        """OP-SHIP-05 resolved: credit = depreciated value (same model as V_ship); atomic; never a payout."""
        g = new_game(74, overrides=RICH)
        go_to_day(g, 21)
        base = g.s["ship"]["base_value"]
        credit = half_up(Decimal(base) * max(Decimal("0.5"), 1 - Decimal("0.004") * 20))
        self.assertEqual(g.ship_value(), credit)
        cash = g.s["cash"]
        r = g.act({"type": "upgrade_ship", "tier": 2})
        self.assertEqual(r.details["cost"] * 10, 90000 - credit)
        self.assertEqual(g.s["cash"], cash - (90000 - credit))
        self.assertEqual(g.s["transactions"][-1]["trade_in"], credit)
        self.assertEqual(g.s["ship"], {"tier": 2, "acquired_day": 21, "base_value": 90000})
        go_to_day(g, 60)
        g.end_day()
        self.assertEqual(g.final_report()["components_deci_credits"]["ship"],
                         half_up(Decimal(90000) * max(Decimal("0.5"), 1 - Decimal("0.004") * 40)))  # 40 day-ends owned
        # rejected upgrade leaves everything untouched
        g2 = new_game(75, overrides={"start": {"cash": 5000}})
        before = full_state(g2)
        self.assertEqual(g2.act({"type": "upgrade_ship", "tier": 2}).error_code, "insufficient_cash")  # 9000 - 3000 > 5000
        self.assertEqual(full_state(g2), before)
        # a credit larger than the price is never paid out
        cheap = {**RICH, "ship": {"tiers": [{"tier": 1, "capacity": 40, "upgrade_cost": 0, "base_value": 3000},
                                            {"tier": 2, "capacity": 80, "upgrade_cost": 1000, "base_value": 1000}]}}
        g3 = new_game(76, overrides=cheap)
        cash = g3.s["cash"]
        self.assertTrue(g3.act({"type": "upgrade_ship", "tier": 2}).ok)
        self.assertEqual(g3.s["cash"], cash)
        from industrial_merchant import Config, ConfigError
        with self.assertRaises(ConfigError):
            Config.load(overrides={"ship": {"upgrade_trade_in": "none"}})

    def test_ship_depreciation_linear(self):
        g = new_game(73)
        base = g.s["ship"]["base_value"]
        rate, floor = Decimal("0.004"), Decimal("0.5")
        for day in range(1, 61):
            self.assertEqual(g.ship_value(), half_up(Decimal(base) * max(floor, 1 - rate * (day - 1))))
            g.end_day()
        self.assertEqual(g.final_report()["components_deci_credits"]["ship"], half_up(Decimal(base) * max(floor, 1 - rate * 60)))


class TestInsuranceAndAccidents(unittest.TestCase):
    ALWAYS = {"start": {"cash": 50000}, "insurance": {"accident_probability_per_move": 1.0}}

    def test_accident_loss_with_and_without_insurance(self):
        for insured in (False, True):
            g = new_game(81, overrides=self.ALWAYS)
            g.act({"type": "buy", "commodity": "steel", "quantity": 30})
            g.act({"type": "buy", "commodity": "logic_chips", "quantity": 7})
            if insured:
                g.act({"type": "set_insurance", "active": True})
            avg = {c: Fraction(h["avg"]) for c, h in g.s["cargo"].items()}
            basis = sum(h["qty"] * avg[c] for c, h in g.s["cargo"].items())
            cash = g.s["cash"]
            r = g.act({"type": "travel", "country": "B"})
            self.assertTrue(r.ok and r.details["accident"])
            self.assertEqual(r.details["lost"], {"logic_chips": 1, "steel": 7})
            self.assertEqual(g.s["cargo"]["steel"]["qty"], 30 - 7)            # floor(30 x 0.25)
            self.assertEqual(g.s["cargo"]["logic_chips"]["qty"], 7 - 1)       # floor(7 x 0.25)
            premium = half_up(basis * Fraction(Decimal("0.02"))) if insured else 0
            comp = sum(half_up(n * avg[c] * Fraction(Decimal("0.8"))) for c, n in r.details["lost"].items()) if insured else 0
            self.assertEqual(g.s["cash"], cash - premium + comp)
            self.assertEqual(g.s["premiums_paid"], premium)
            self.assertEqual(g.s["compensation_received"], comp)
            self.assertEqual(Fraction(g.s["cargo"]["steel"]["avg"]), avg["steel"])   # loss keeps the average price

    def test_no_accident_when_probability_zero(self):
        g = new_game(82, overrides={"insurance": {"accident_probability_per_move": 0.0}})
        g.act({"type": "buy", "commodity": "steel", "quantity": 20})
        for c in ("B", "C", "A"):
            self.assertFalse(g.act({"type": "travel", "country": c}).details["accident"])
        self.assertEqual(g.s["cargo"]["steel"]["qty"], 20)

    def test_accident_draws_match_stream(self):
        seed = 83
        g = new_game(seed)
        acc = rng.derive(seed, "transport_accidents")
        p = g.config["insurance"]["accident_probability_per_move"]
        n = 0
        for day in range(1, 40):
            for c in ("B", "C", "A"):
                r = g.act({"type": "travel", "country": c})
                self.assertEqual(r.details["accident"], acc.random() < p)
                n += r.details["accident"]
            g.end_day()
        self.assertGreater(n, 0)

    def test_premium_must_be_payable(self):
        g = new_game(84)
        g.act({"type": "buy", "commodity": "ai_servers", "quantity": 15})
        g.act({"type": "set_insurance", "active": True})
        g.s["cash"] = 0  # direct state edit for the test only
        before = full_state(g)
        self.assertEqual(g.act({"type": "travel", "country": "B"}).error_code, "insufficient_cash_for_premium")
        self.assertEqual(full_state(g), before)


class TestHouseAndCar(unittest.TestCase):
    def test_house_buy_sell_resale_rule(self):
        seed = 91
        g = new_game(seed, overrides=RICH)
        draws = rng.derive(seed, "house_resale")
        self.assertTrue(g.act({"type": "buy_house", "tier": 2}).ok)
        self.assertEqual(g.act({"type": "buy_house", "tier": 1}).error_code, "already_owned")
        for i in range(5):
            cash = g.s["cash"]
            price = g.s["house"]["purchase_price"]
            r = g.act({"type": "sell_house"})
            a = draws.uniform(-0.2, 0.2)
            self.assertEqual(r.details["adjustment"], a)
            self.assertTrue(-0.2 <= a <= 0.2)
            self.assertEqual(g.s["cash"], cash + half_up(Decimal(price) * (1 + Decimal(repr(a)))))
            self.assertIsNone(g.s["house"])
            # the revealed value is in the transaction log; there is no cancel action
            self.assertEqual(g.s["transactions"][-1]["adjustment"], a)
            g.act({"type": "buy_house", "tier": 1})
        self.assertNotIn("cancel_house_sale", [x["type"] for x in g.valid_actions()])
        self.assertEqual(new_game(92).act({"type": "sell_house"}).error_code, "not_owned")

    def test_house_replacement_by_sale_then_purchase(self):
        """OP-HOUSE-02 resolved: no upgrade credit; replacing = committed random-value sale, then a new purchase."""
        seed = 93
        g = new_game(seed, overrides=RICH)
        draws = rng.derive(seed, "house_resale")
        g.act({"type": "buy_house", "tier": 1})
        before = full_state(g)
        self.assertEqual(g.act({"type": "upgrade_house", "tier": 3}).error_code, "unknown_action")
        self.assertEqual(g.act({"type": "buy_house", "tier": 3}).error_code, "already_owned")
        self.assertEqual(full_state(g), before)                      # nothing drawn, nothing changed
        self.assertNotIn("upgrade_house", [a["type"] for a in g.valid_actions()])
        cash = g.s["cash"]
        sale = g.act({"type": "sell_house"})
        a = draws.uniform(-0.2, 0.2)
        self.assertEqual(sale.details["adjustment"], a)
        g.act({"type": "buy_house", "tier": 3})
        self.assertEqual(g.s["cash"], cash + half_up(Decimal(120000) * (1 + Decimal(repr(a)))) - 900000)
        self.assertEqual(g.s["house"]["purchase_price"], 900000)    # new purchase price is the full tier price
        # the sale stays committed after save/load: reloading cannot reroll it
        from industrial_merchant import Game
        h = Game.from_dict(json.loads(json.dumps(g.to_dict())))
        self.assertEqual(h.s["transactions"][-2]["adjustment"], a)
        self.assertEqual(h.rng.get_state()["house_resale"], g.rng.get_state()["house_resale"])
        from industrial_merchant import Config, ConfigError
        with self.assertRaises(ConfigError):
            Config.load(overrides={"house": {"upgrade_mode": "sell_first"}})

    def test_final_house_valuation_once(self):
        seed = 95
        g = new_game(seed, overrides=RICH)
        g.act({"type": "buy_house", "tier": 1})
        go_to_day(g, 60)
        g.end_day()
        a_final = rng.derive(seed, "final_house_valuation").uniform(-0.2, 0.2)
        rep = g.final_report()
        self.assertEqual(rep["house"]["a_final"], a_final)
        self.assertEqual(rep["components_deci_credits"]["house"], half_up(Decimal(120000) * (1 + Decimal(repr(a_final)))))
        state = g.rng.get_state()
        for _ in range(5):
            self.assertEqual(g.final_report(), rep)
        self.assertEqual(g.rng.get_state(), state)     # reading the report never draws again

    def test_car_depreciation_and_sale_rule(self):
        g = new_game(96, overrides=RICH)
        self.assertTrue(g.act({"type": "buy_car", "tier": 2}).ok)
        self.assertEqual(g.act({"type": "sell_car"}).error_code, "unknown_action")      # cars cannot be sold
        for n in range(1, 11):
            g.end_day()
            self.assertEqual(g.car_value(), half_up(Decimal(100000) * max(Decimal("0.2"), (1 - Decimal("0.015")) ** n)))
        v = g.car_value()
        cash = g.s["cash"]
        g.act({"type": "upgrade_car", "tier": 3})
        self.assertEqual(g.s["cash"], cash - (300000 - v))          # trade-in at depreciated value
        self.assertNotIn("sell_car", [a["type"] for a in g.valid_actions()])
        from industrial_merchant import Config, ConfigError
        with self.assertRaises(ConfigError):
            Config.load(overrides={"car": {"can_sell": True}})
        go_to_day(g, 60)
        g.end_day()
        car = g.s["car"]
        self.assertEqual(g.final_report()["components_deci_credits"]["car"],
                         half_up(Decimal(300000) * max(Decimal("0.2"), (1 - Decimal("0.015")) ** (61 - car["acquired_day"]))))


class TestPropertyInvariants(unittest.TestCase):
    """Property-based checks: random action sequences (seeded generator) against financial and inventory invariants."""

    def random_action(self, g, r):
        cids = g.content.commodity_order
        kind = r.below(10)
        if kind <= 3:
            return {"type": "buy", "commodity": cids[r.below(len(cids))], "quantity": r.below(60) - 5}
        if kind <= 5:
            return {"type": "sell", "commodity": cids[r.below(len(cids))], "quantity": r.below(40) - 3}
        if kind == 6:
            return {"type": "travel", "country": "ABCDEFX"[r.below(7)]}
        if kind == 7:
            return {"type": ["take_loan", "repay_loan"][r.below(2)], "amount": round(r.uniform(-50, 3000), 1)}
        if kind == 8:
            return {"type": ["upgrade_ship", "buy_house", "upgrade_house", "sell_house", "buy_car", "upgrade_car", "sell_car",
                             "set_insurance"][r.below(8)], "tier": r.below(5), "active": bool(r.below(2))}  # removed types must be rejected
        return {"type": "end_day"}

    def test_random_sequences(self):
        r = PCG64.from_seed(2026, 11)
        for game_i in range(15):
            g = new_game(1000 + game_i, overrides={"start": {"cash": 5000 + 2000 * game_i}})
            for step in range(300):
                if g.is_finished():
                    break
                a = self.random_action(g, r)
                before = full_state(g)
                cash0, bought_sold = g.s["cash"], None
                res = g.act(a)
                if not res.ok:
                    self.assertEqual(full_state(g), before, (a, res.error_code))   # atomic rejection
                    continue
                s = g.s
                self.assertGreaterEqual(s["cash"], 0)
                self.assertLessEqual(g.cargo_used(), g.capacity())
                self.assertTrue(all(h["qty"] > 0 for h in s["cargo"].values()))
                self.assertTrue(all(m["available"] >= 0 for m in s["markets"].values()))
                self.assertGreaterEqual(s["debt_principal"], 0)
                self.assertGreaterEqual(s["debt_interest"], 0)
                if a["type"] in ("buy", "sell"):
                    sign = -1 if a["type"] == "buy" else 1
                    self.assertEqual(s["cash"] - cash0, sign * res.details["quantity"] * round(res.details["price"] * 10))
            # per-market inventory identity for today: available = generated - bought + sold
            day = g.s["day"]
            for key, mk in g.s["markets"].items():
                c, cid = key.split("/")
                flow = sum((-t["quantity"] if t["type"] == "buy" else t["quantity"]) for t in g.s["transactions"]
                           if t["type"] in ("buy", "sell") and t["day"] == day and t["country"] == c and t["commodity"] == cid)
                self.assertEqual(mk["available"], mk["q"] + flow, key)


if __name__ == "__main__":
    unittest.main()
