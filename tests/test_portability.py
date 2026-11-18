"""Cross-platform determinism. These golden values were produced on arm64 (Python 3.9, 3.11, 3.13, 3.15) and
x86_64 (Python 3.11) with identical results. If this test fails on a new platform (e.g. Termux on Flip-2), that
platform would produce different games from the same seed: investigate before running experiments there.
An intentional engine change that alters game outcomes must update these values in the same commit."""
import hashlib, json, math, unittest
from statistics import NormalDist

from helpers import new_game, PlayerInterface
from industrial_merchant import portable_math as pm
from industrial_merchant.rng import derive
from scripted_policy import play_game

# Updated for engine 0.2.0: the resolved ship-upgrade credit (OP-SHIP-05) changes the seed-0 run from its first
# upgrade (day 5, credit 2,952.0); all 49 transactions before it are identical to 0.1.0 (verified 2026-11-18).
# 0.1.0 values: 760039f41389908b35324a81ee2848cf0c7f56b4e5b3e1545e1faa8f64831d8c / 24201.0
GOLDEN_GAME_SEED0 = "89d582b49775d6322567e2fca64b3b78ff51f5fff9aea57b61a76cc01b3bd9f7"
GOLDEN_NET_WORTH_SEED0 = 515866.4


class TestPortability(unittest.TestCase):
    def test_golden_scripted_game(self):
        g = new_game(0)
        play_game(PlayerInterface(g))
        digest = hashlib.sha256(json.dumps({"s": g.s, "r": g.rng.get_state()}, sort_keys=True).encode()).hexdigest()
        self.assertEqual(g.final_report()["net_worth"], GOLDEN_NET_WORTH_SEED0)
        self.assertEqual(digest, GOLDEN_GAME_SEED0)

    def test_golden_variates(self):
        r = derive(0, "global_price_noise")
        self.assertEqual([r.truncated_normal(0, 0.012, -0.03, 0.03).hex() for _ in range(3)],
                         ["-0x1.859ef0ed4d0c9p-9", "-0x1.99e52b639d81ap-8", "0x1.741a6c6434054p-10"])
        r = derive(0, "country_market_variation")
        self.assertEqual([r.normal(0, 0.015).hex() for _ in range(3)],
                         ["-0x1.8a34fa9aa9d38p-7", "0x1.2fa3b52bd436fp-5", "-0x1.8382d073c5b78p-6"])

    def test_portable_math_accuracy(self):
        n = NormalDist()
        for k in range(1, 4000):
            p = k / 4000
            self.assertAlmostEqual(pm.inv_cdf(p), n.inv_cdf(p), delta=1e-13)
        for x in [i / 50 for i in range(-400, 401)]:
            self.assertAlmostEqual(pm.cdf(x), n.cdf(x), delta=1e-15)
        for x in (1e-300, 1e-10, 0.5, 0.75, 1.0, 2.0, 1e10, 1e300):
            self.assertAlmostEqual(pm.ln(x), math.log(x), delta=abs(math.log(x)) * 1e-15 + 1e-16)
        with self.assertRaises(ValueError):
            pm.ln(0.0)
        with self.assertRaises(ValueError):
            pm.inv_cdf(1.0)

    def test_engine_uses_no_platform_math(self):
        import ast, pathlib
        pkg = pathlib.Path(pm.__file__).parent
        for f in pkg.glob("*.py"):
            tree = ast.parse(f.read_text())
            for node in ast.walk(tree):
                if isinstance(node, ast.Attribute) and isinstance(node.value, ast.Name) and node.value.id == "math":
                    self.assertIn(node.attr, {"frexp", "sqrt", "isfinite"}, f"{f.name}: math.{node.attr}")
                if isinstance(node, (ast.Import, ast.ImportFrom)):
                    names = [a.name for a in node.names] + ([node.module] if isinstance(node, ast.ImportFrom) and node.module else [])
                    self.assertNotIn("statistics", names, f.name)
                    self.assertNotIn("random", names, f.name)


if __name__ == "__main__":
    unittest.main()
