import hashlib, json, unittest

from helpers import ROOT, TempData, default_cfg_content, new_game
from industrial_merchant import Config, ConfigError, Content, ContentError


class TestApprovedDataset(unittest.TestCase):
    def test_loads_and_matches_baseline(self):
        cfg, c = default_cfg_content()
        self.assertEqual(c.content_version, "1.0.3")
        self.assertTrue(c.manifest_checked)
        self.assertEqual((len(c.commodities), len(c.countries), len(c.markets), len(c.edges), len(c.episodes)), (24, 6, 108, 45, 60))
        self.assertEqual([len(c.unlocked_commodities(t)) for t in (1, 2, 3, 4)], [14, 17, 20, 24])
        self.assertEqual({t: len(v) for t, v in c.episodes_by_tier.items()}, {1: 30, 2: 10, 3: 10, 4: 10})

    def test_loading_does_not_modify_files(self):
        files = sorted(p for p in (ROOT / "data").rglob("*") if p.is_file() and "raw" not in p.parts)
        files += sorted((ROOT / "prompts").rglob("*")) + [ROOT / "config/game_config.json"]
        before = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in files if p.is_file()}
        g = new_game(1, overrides={"start": {"cash": 777}, "content_overrides": {"commodity_base_price": {"steel": 99}}})
        g.end_day()
        after = {p: hashlib.sha256(p.read_bytes()).hexdigest() for p in before}
        self.assertEqual(before, after)

    def test_modified_file_rejected_by_manifest(self):
        with TempData() as t:
            t.edit_json("economy/commodities.json", lambda d: d["commodities"][0].update(estimated_base_price=43))
            with self.assertRaisesRegex(ContentError, "content_manifest"):
                t.load(verify_manifest=True)
            t.load(verify_manifest=False)  # still structurally valid


class TestRejectInvalidContent(unittest.TestCase):
    def assertRejected(self, edit, pattern, kind="json", rel=None):
        with TempData() as t:
            if kind == "json":
                t.edit_json(rel, edit)
            else:
                t.edit_episodes(edit)
            with self.assertRaisesRegex(ContentError, pattern):
                t.load()

    def test_schema_violation(self):
        self.assertRejected(lambda d: d["commodities"][0].update(estimated_base_price="cheap"), "schema", rel="economy/commodities.json")
        self.assertRejected(lambda e: e[0].update(unexpected_field=1), "schema", kind="eps")
        self.assertRejected(lambda e: e[0]["fictional_body"].pop(), "schema", kind="eps")

    def test_unknown_references(self):
        def bad_market(d):
            d["markets"][0]["commodity_id"] = "unobtainium"
        self.assertRejected(bad_market, "unknown commodity|sell list", rel="economy/country_markets.json")
        def bad_edge(d):
            d["edges"][0]["target_commodity_id"] = "unobtainium"
        self.assertRejected(bad_edge, "unknown commodity", rel="economy/supply_chain.json")
        self.assertRejected(lambda e: e[0]["direct_effects"][0].update(commodity_id="unobtainium"), "unknown commodity", kind="eps")

    def test_invalid_market_unlocks(self):
        def early_d_market(d):
            m = next(m for m in d["markets"] if m["country_id"] == "D")
            m["available_from_tier"] = 1
        self.assertRejected(early_d_market, "before its country unlocks", rel="economy/country_markets.json")
        def early_lithium(d):  # Arvenia lithium opens in tier 2 together with Dalmora; opening it in tier 1 leaves one market
            m = next(m for m in d["markets"] if m["country_id"] == "A" and m["commodity_id"] == "lithium")
            m["available_from_tier"] = 1
        self.assertRejected(early_lithium, "lithium: a market opens in tier 1", rel="economy/country_markets.json")
        self.assertRejected(lambda d: d["commodities"][0].update(unlock_tier=2), "unlock_tier", rel="economy/commodities.json")

    def test_invalid_news_targets(self):
        def locked_target(eps):
            ep = next(e for e in eps if e["tier"] == 1)
            ep["direct_effects"][0]["commodity_id"] = "chipmaking_equipment"   # tier-4 commodity
        self.assertRejected(locked_target, "locked until tier 4", kind="eps")
        def inactive_country(eps):
            ep = next(e for e in eps if e["tier"] == 1)
            ep["fictional_body"][0] = "Feronica bought everything."
        self.assertRejected(inactive_country, "names Feronica", kind="eps")
        def wrong_count(eps):
            ep = next(e for e in eps if e["tier"] == 2)
            ep["direct_effects"] = ep["direct_effects"][:3]
        self.assertRejected(wrong_count, "schema|distinct direct effects", kind="eps")
        def direction_mismatch(eps):
            eps[0]["direct_effects"][0]["direction"] = "down"
        self.assertRejected(direction_mismatch, "direction", kind="eps")
        def missing_episode(eps):
            eps.pop()
        self.assertRejected(missing_episode, "episodes, band needs", kind="eps")

    def test_supply_chain_rules(self):
        def self_loop(d):
            d["edges"][0]["target_commodity_id"] = d["edges"][0]["source_commodity_id"]
        self.assertRejected(self_loop, r"W\[i,i\]", rel="economy/supply_chain.json")
        self.assertRejected(lambda d: d["edges"][0].update(signed_weight=0.45), "outside configured range", rel="economy/supply_chain.json")

    def test_country_structure(self):
        self.assertRejected(lambda d: d["countries"][0].update(name="Westhaven"), "country names", rel="economy/countries.json")


class TestAlternativeConfigs(unittest.TestCase):
    def test_overrides_apply_in_memory(self):
        cfg = Config.load(overrides={"bank": {"interest_rate_per_day": 0.01}, "economy": {"price_bounds": {"U": 3.0}},
                                     "content_overrides": {"market": {"A/steel": {"base_k": 1.1}},
                                                           "effect_rate": {"news-001": {"memory_chips": 0.12}},
                                                           "edge_weight": {"memory_chips>ai_servers": 0.25},
                                                           "commodity_base_price": {"steel": 80}}})
        c = Content.load(cfg)
        self.assertEqual(cfg["bank"]["interest_rate_per_day"], 0.01)
        self.assertEqual(cfg["economy"]["price_bounds"], {"L": 0.4, "U": 3.0, "scope": "global"})
        self.assertEqual(c.markets["A/steel"]["base_k"], 1.1)
        self.assertEqual(c.commodities["steel"]["base_price"], 80.0)
        self.assertEqual(dict((x[0], x[1]) for x in c.episodes["news-001"]["effects"])["memory_chips"], 0.12)
        self.assertEqual(c.edges["memory_chips>ai_servers"], 0.25)
        _, base = default_cfg_content()
        self.assertNotEqual(c.fingerprint, base.fingerprint)
        raw = next(m for m in json.loads((ROOT / "data/economy/country_markets.json").read_text())["markets"]
                   if m["country_id"] == "A" and m["commodity_id"] == "steel")
        self.assertEqual(base.markets["A/steel"]["base_k"], raw["base_k"])   # default content untouched

    def test_overrides_from_file(self):
        with TempData() as t:
            p = t.tmp / "params.json"
            p.write_text(json.dumps({"start": {"cash": 1234.5}}))
            self.assertEqual(Config.load(overrides=str(p))["start"]["cash"], 1234.5)

    def test_invalid_overrides_rejected(self):
        bad = [{"bank": {"interest_rate": 0.1}},                       # unknown key
               {"economy": {"price_bounds": {"L": 3, "U": 2}}},          # L > U (and L > 1)
               {"house": {"adjustment_bounds": [-0.3, 0.3]}},           # outside confirmed +-20%
               {"start": {"country": "D"}},                              # not active on Day 1
               {"ship": {"tiers": [{"tier": 1, "capacity": 50, "upgrade_cost": 0, "base_value": 1},
                                   {"tier": 2, "capacity": 40, "upgrade_cost": 5, "base_value": 5}]}},  # capacity must rise
               {"economy": {"supply_chain": {"propagation_steps": 2}}},  # structural
               {"start": {"cash": 10.05}}]
        for b in bad:
            with self.assertRaises(ConfigError, msg=str(b)):
                Config.load(overrides=b)

    def test_structure_cannot_be_overridden(self):
        for ov in ({"market": {"A/coal_new": {"base_k": 1}}}, {"edge_weight": {"memory_chips>coal": 0.1}},
                   {"effect_rate": {"news-001": {"steel": 0.1}}}, {"commodity_base_price": {"gold": 5}}):
            with self.assertRaises(ContentError, msg=str(ov)):
                Content.load(Config.load(overrides={"content_overrides": ov}))

    def test_override_breaking_rules_rejected(self):
        # an effect rate outside the tier range or a weight that breaks the sanity threshold is rejected, not clipped
        with self.assertRaisesRegex(ContentError, "outside tier range"):
            Content.load(Config.load(overrides={"content_overrides": {"effect_rate": {"news-001": {"memory_chips": 0.5}}}}))
        with self.assertRaisesRegex(ContentError, "sanity threshold"):
            Content.load(Config.load(overrides={"economy": {"sanity_threshold": 0.1}}))


if __name__ == "__main__":
    unittest.main()
