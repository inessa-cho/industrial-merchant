import unittest

from helpers import PCG64, new_game
from industrial_merchant import rng


class TestPCG64(unittest.TestCase):
    def test_reference_vector(self):
        # pcg-c reference (check-pcg64.out): pcg64_srandom_r(42u, 54u), first six 64-bit outputs.
        g = PCG64.from_seed(42, 54)
        self.assertEqual([g.next64() for _ in range(6)],
                         [0x86b1da1d72062b68, 0x1304aa46c9853d39, 0xa3670e9e0dd50358,
                          0xf9090e529a7dae00, 0xc85b9fd837996f2c, 0x606121f8e3919196])

    def test_derivation_is_stable(self):
        # Pinned values: changing the derivation silently would change every game. Bump RNG_VERSION instead.
        self.assertEqual(rng.RNG_VERSION, "im-rng-1")
        g = rng.derive(12345, "news_schedule")
        first = g.next64()
        self.assertEqual(first, rng.derive(12345, "news_schedule").next64())
        self.assertEqual(format(first, "016x"), PINNED_FIRST_OUTPUT)

    def test_streams_differ_and_seeds_differ(self):
        firsts = {s: rng.derive(7, s).next64() for s in rng.STREAM_IDS}
        self.assertEqual(len(set(firsts.values())), len(rng.STREAM_IDS))
        self.assertNotEqual(rng.derive(7, "market_inventory").next64(), rng.derive(8, "market_inventory").next64())

    def test_no_builtin_hash(self):
        import ast
        for mod in ("rng", "engine", "content", "config"):
            tree = ast.parse(open(rng.__file__.replace("rng.py", mod + ".py")).read())
            calls = [n for n in ast.walk(tree) if isinstance(n, ast.Call) and isinstance(n.func, ast.Name) and n.func.id == "hash"]
            self.assertEqual(calls, [], mod)

    def test_rejects_bad_seed_and_stream(self):
        for bad in (-1, 1.5, "3", True):
            with self.assertRaises(ValueError):
                rng.derive(bad, "news_schedule")
        with self.assertRaises(ValueError):
            rng.derive(1, "prices")

    def test_state_roundtrip(self):
        g = rng.derive(99, "transport_accidents")
        for _ in range(17):
            g.next64()
        h = PCG64.from_state(g.get_state())
        self.assertEqual([g.next64() for _ in range(50)], [h.next64() for _ in range(50)])

    def test_distributions_in_range(self):
        g = rng.derive(5, "global_price_noise")
        for _ in range(20000):
            x = g.truncated_normal(0.0, 0.012, -0.03, 0.03)
            self.assertTrue(-0.03 <= x <= 0.03)
            u = g.uniform(-0.3, 0.3)
            self.assertTrue(-0.3 <= u < 0.3)
            r = g.random()
            self.assertTrue(0.0 <= r < 1.0)
        counts = [0] * 6
        for _ in range(60000):
            counts[g.below(6)] += 1
        self.assertTrue(all(9000 < c < 11000 for c in counts), counts)

    def test_truncated_normal_moments(self):
        g = rng.derive(6, "global_price_noise")
        xs = [g.truncated_normal(0.0, 0.012, -0.03, 0.03) for _ in range(40000)]
        mean = sum(xs) / len(xs)
        sd = (sum(x * x for x in xs) / len(xs)) ** 0.5
        self.assertAlmostEqual(mean, 0.0, delta=0.0003)
        self.assertTrue(0.0105 < sd < 0.0120, sd)   # truncation at 2.5 sd slightly shrinks the sd

    def test_shuffle_is_permutation(self):
        g = rng.derive(1, "news_schedule")
        items = list(range(30))
        g.shuffle(items)
        self.assertEqual(sorted(items), list(range(30)))
        self.assertNotEqual(items, list(range(30)))


class TestStreamIndependence(unittest.TestCase):
    def test_travel_does_not_shift_prices(self):
        """Accident draws (travel) and house draws never move price, K or inventory streams."""
        a, b = new_game(21), new_game(21)
        for _ in range(10):
            for c in ("B", "C", "A"):
                a.act({"type": "travel", "country": c})
            a.end_day()
            b.end_day()
        self.assertEqual(a.s["history"], b.s["history"])
        self.assertNotEqual(a.rng.get_state()["transport_accidents"], b.rng.get_state()["transport_accidents"])
        for sid in ("news_schedule", "global_price_noise", "country_market_variation", "market_inventory"):
            self.assertEqual(a.rng.get_state()[sid], b.rng.get_state()[sid])

    def test_each_day_consumes_fixed_draws(self):
        """Price/K/inventory streams advance by a fixed count per day regardless of player actions or tier."""
        g = new_game(3)
        ref = {sid: rng.derive(3, sid) for sid in ("global_price_noise", "country_market_variation", "market_inventory")}
        for day in range(1, 61):
            for _ in range(24):
                ref["global_price_noise"].next64()
            for _ in range(108):
                ref["country_market_variation"].next64()
                ref["market_inventory"].next64()
            for sid, r in ref.items():
                self.assertEqual(g.rng.get_state()[sid], r.get_state(), f"{sid} day {day}")
            g.end_day()


# First output of derive(12345, "news_schedule") under im-rng-1, recorded when the derivation was fixed (2026-11-18).
PINNED_FIRST_OUTPUT = "f57687b6f3889910"

if __name__ == "__main__":
    unittest.main()
