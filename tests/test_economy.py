"""Economic model checks against ECONOMIC_ALGORITHM §2-§6, recomputed independently of the engine code."""
import unittest
from decimal import Decimal, ROUND_HALF_UP

from helpers import new_game, go_to_day, market_of, zero_noise
from industrial_merchant import rng, rules


def half_up(x):
    return int(Decimal(repr(x)).to_integral_value(rounding=ROUND_HALF_UP))


def local_price_tenths(v):
    return half_up(v * 10) if v < 100 else half_up(v) * 10


class TestReferencePrices(unittest.TestCase):
    def test_full_recomputation_60_days(self):
        """P[i,t] = clamp(P[i,t-1] (1 + d + s + r)); r from the global_price_noise stream in commodity order."""
        seed = 31
        g = new_game(seed)
        go_to_day(g, 60)
        ct, econ = g.content, g.config["economy"]
        noise = rng.derive(seed, "global_price_noise")
        rd, L, U = econ["random_drift"], econ["price_bounds"]["L"], econ["price_bounds"]["U"]
        P = {c: ct.commodities[c]["base_price"] for c in ct.commodity_order}
        for day in range(1, 61):
            ep = ct.episodes[g.s["news_schedule"][day - 1]]
            d = {c: r for c, r, _ in ep["effects"]}
            for c in ct.commodity_order:
                r = noise.truncated_normal(rd["mean"], rd["sd"], *rd["bounds"])
                s = sum(w * d.get(j, 0.0) for j, w in ct.weights.get(c, ()))
                p0 = ct.commodities[c]["base_price"]
                P[c] = min(max(P[c] * (1 + d.get(c, 0.0) + s + r), L * p0), U * p0)
            self.assertEqual(g.s["history"][day - 1]["ref"], P, f"day {day}")

    def test_direct_and_supply_chain_effects_exact(self):
        """With noise removed, every day's move is exactly d + s with s = sum_j W[i,j] d[j] (one step, from d only)."""
        g = new_game(32, overrides=zero_noise())
        go_to_day(g, 60)
        ct, econ = g.content, g.config["economy"]
        L, U = econ["price_bounds"]["L"], econ["price_bounds"]["U"]
        P = {c: ct.commodities[c]["base_price"] for c in ct.commodity_order}
        chain_only, two_step_differs = 0, 0
        for day in range(1, 61):
            ep = ct.episodes[g.s["news_schedule"][day - 1]]
            d = {c: r for c, r, _ in ep["effects"]}
            s1 = {c: sum(w * d.get(j, 0.0) for j, w in ct.weights.get(c, ())) for c in ct.commodity_order}
            for c in ct.commodity_order:
                p0 = ct.commodities[c]["base_price"]
                expect = min(max(P[c] * (1 + d.get(c, 0.0) + s1[c]), L * p0), U * p0)
                self.assertEqual(g.s["history"][day - 1]["ref"][c], expect, (day, c))
                chain_only += s1[c] != 0 and c not in d
                s2 = sum(w * s1[j] for j, w in ct.weights.get(c, ()))   # what a second propagation step would add
                two_step_differs += abs(s2) > 1e-12
                P[c] = expect
        self.assertGreater(chain_only, 20)       # indirect-only moves happen
        self.assertGreater(two_step_differs, 0)  # and a second step would have changed results, so the check is meaningful

    def test_negative_weights_only_for_complements(self):
        g = new_game(33)
        import json
        from helpers import ROOT
        raw = json.loads((ROOT / "data/economy/supply_chain.json").read_text())["edges"]
        neg = [e for e in raw if e["signed_weight"] < 0]
        self.assertTrue(neg)
        self.assertTrue(all(e["relationship_type"] == "complement_demand_drag" for e in neg))
        self.assertEqual({f"{e['source_commodity_id']}>{e['target_commodity_id']}": e["signed_weight"] for e in raw}, g.content.edges)
        for tgt, lst in g.content.weights.items():
            self.assertNotIn(tgt, [src for src, _ in lst])   # W[i,i] = 0

    def test_price_bounds_clamp(self):
        ov = zero_noise()
        ov["economy"].update({"price_bounds": {"L": 0.95, "U": 1.02}, "sanity_threshold": 1.0})
        g = new_game(34, overrides=ov)
        go_to_day(g, 60)
        ct = g.content
        hits = 0
        for h in g.s["history"]:
            for c in ct.commodity_order:
                p0 = ct.commodities[c]["base_price"]
                self.assertTrue(0.95 * p0 - 1e-9 <= h["ref"][c] <= 1.02 * p0 + 1e-9)
                hits += h["ref"][c] in (0.95 * p0, 1.02 * p0)
        self.assertGreater(hits, 50)


class TestLocalPricesAndInventory(unittest.TestCase):
    def test_local_price_is_rounded_ref_times_k(self):
        g = new_game(41)
        for _ in range(5):
            for key, mk in g.s["markets"].items():
                c = g.content.markets[key]["commodity"]
                self.assertEqual(mk["price"], local_price_tenths(g.s["ref_price"][c] * mk["k"]), key)
                base = g.content.markets[key]["base_k"]
                dev = g.config["economy"]["k_variation"]["max_deviation_from_base"]
                self.assertTrue(base * (1 - dev) - 1e-12 <= mk["k"] <= base * (1 + dev) + 1e-12)
            g.end_day()

    def test_country_specific_differences(self):
        g = new_game(42, overrides=zero_noise())
        ct = g.content
        diffs = 0
        for c in ct.commodity_order:
            keys = [rules.market_key(x, c) for x in ct.registered[c] if rules.market_key(x, c) in g.s["markets"]]
            prices = {k: g.s["markets"][k]["price"] for k in keys}
            for k in keys:
                self.assertEqual(prices[k], local_price_tenths(g.s["ref_price"][c] * ct.markets[k]["base_k"]))
            diffs += len(set(prices.values())) > 1
        self.assertGreaterEqual(diffs, 10)
        # per-pair coefficients: one country is cheap for one good and dear for another
        roles = {ct.markets[k]["role"] for k in ct.market_order if k.startswith("A/")}
        self.assertTrue({"producer", "importer"} & roles or {"exporter_hub", "scarce_importer"} & roles)

    def test_inventory_generation_and_refresh(self):
        seed = 43
        g = new_game(seed)
        inv = rng.derive(seed, "market_inventory")
        lo, hi = g.config["economy"]["inventory_u"]["bounds"]
        for day in range(1, 8):
            for key in g.content.market_order:
                u = inv.uniform(lo, hi)
                if key in g.s["markets"]:
                    b = g.content.markets[key]["base_stock"]
                    self.assertEqual(g.s["markets"][key]["q"], max(0, half_up(b * (1 + u))), key)
            # player trades do not carry over to the next day
            if day == 1:
                mk = market_of(g, "A", "steel")
                g.act({"type": "buy", "commodity": "steel", "quantity": 5})
                self.assertEqual(mk["available"], mk["q"] - 5)
            g.end_day()
            for mk in g.s["markets"].values():
                self.assertEqual(mk["available"], mk["q"])

    def test_buy_sell_conservation_and_sell_into_zero(self):
        g = new_game(44)
        mk = market_of(g, "A", "steel")
        q0, cash0 = mk["available"], g.s["cash"]
        price = mk["price"]
        n = min(q0, g.capacity(), cash0 // price)
        self.assertTrue(g.act({"type": "buy", "commodity": "steel", "quantity": n}).ok)
        self.assertEqual((mk["available"], g.s["cargo"]["steel"]["qty"], g.s["cash"]), (q0 - n, n, cash0 - n * price))
        g.act({"type": "sell", "commodity": "steel", "quantity": n})
        self.assertEqual((mk["available"], g.s["cash"]), (q0, cash0))
        self.assertNotIn("steel", g.s["cargo"])
        # sell into a market with zero inventory: allowed and adds to it
        g2 = new_game(45, overrides={"start": {"cash": 100000}, "ship": {"tiers": [{"tier": 1, "capacity": 5000, "upgrade_cost": 0, "base_value": 1}]}})
        m2 = market_of(g2, "A", "copper")
        g2.act({"type": "buy", "commodity": "copper", "quantity": m2["available"]})
        self.assertEqual(m2["available"], 0)
        self.assertEqual(g2.act({"type": "buy", "commodity": "copper", "quantity": 1}).error_code, "insufficient_inventory")
        self.assertTrue(g2.act({"type": "sell", "commodity": "copper", "quantity": 3}).ok)
        self.assertEqual(m2["available"], 3)

    def test_same_day_revisit_keeps_inventory_and_prices(self):
        g = new_game(46)
        g.act({"type": "buy", "commodity": "steel", "quantity": 4})
        before = {k: dict(v) for k, v in g.s["markets"].items()}
        g.act({"type": "travel", "country": "B"})
        g.act({"type": "travel", "country": "A"})
        self.assertEqual(g.s["markets"], before)
        self.assertEqual(len(g.s["history"]), 1)


if __name__ == "__main__":
    unittest.main()
