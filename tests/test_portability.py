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

# Behaviour-only digest: the stored final report's release metadata (engine_version, config_fingerprint,
# content_version, rng record) is excluded so version bumps do not move the golden value; game behaviour does.
# History: 0.1.0 full-state 760039f4.../24201.0. 0.2.0 changed play from the Day 5 ship upgrade credit (OP-SHIP-05;
# first 49 transactions identical) -> 515866.4. 0.3.0 has identical behaviour to 0.2.0 (verified on seeds 0-9);
# this digest equals the value computed on commit c76fcfd.
GOLDEN_GAME_SEED0 = "7dac941d5092088b0f22fd2145446ad25ade55523cb595d618eb61461f1ae101"
GOLDEN_NET_WORTH_SEED0 = 515866.4
RELEASE_METADATA = ("engine_version", "config_fingerprint", "content_version", "rng")


def behaviour_digest(g):
    import copy
    s = copy.deepcopy(g.s)
    if s["final"]:
        for k in RELEASE_METADATA:
            s["final"].pop(k, None)
    return hashlib.sha256(json.dumps({"s": s, "r": g.rng.get_state()}, sort_keys=True).encode()).hexdigest()


class TestPortability(unittest.TestCase):
    def test_golden_scripted_game(self):
        g = new_game(0)
        play_game(PlayerInterface(g))
        digest = behaviour_digest(g)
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
