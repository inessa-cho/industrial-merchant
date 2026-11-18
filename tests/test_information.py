import json, unittest

from helpers import new_game, go_to_day, PlayerInterface, DiagnosticAccess


class TestInformationBoundaries(unittest.TestCase):
    def test_observation_shows_only_current_country(self):
        g = new_game(101)
        go_to_day(g, 55)
        o = g.observe()
        here = o["country"]
        codes = {m["commodity"] for m in o["market"]}
        expected = {k.split("/")[1] for k in g.s["markets"] if k.startswith(here + "/")}
        self.assertEqual(codes, expected)
        # no live price of any other country appears anywhere outside the dated observation log
        flat = json.dumps({k: v for k, v in o.items() if k != "observation_log"})
        for key, mk in g.s["markets"].items():
            if not key.startswith(here + "/"):
                self.assertNotIn(f'"{key}"', flat)
        for leak in ('"ref_price"', '"news_schedule"', '"k":', '"base_k"', '"history":', '"rng"', '"ref"'):
            self.assertNotIn(leak, flat)

    def test_observation_log_is_dated_and_only_visited(self):
        g = new_game(102)
        g.end_day()                      # day 2 in A
        g.act({"type": "travel", "country": "B"})
        g.end_day()                      # day 3 in B
        log = g.observation_log()
        countries = {k.split("/")[0] for k in log}
        self.assertEqual(countries, {"A", "B"})                    # C never visited
        a_steel = log["A/steel"]
        self.assertEqual([e["day"] for e in a_steel], [1, 2])      # observed on days 1 and 2 only
        self.assertEqual(a_steel[0]["price"] * 10, g.s["history"][0]["local"]["A/steel"])
        self.assertEqual([e["day"] for e in log["B/steel"]], [2, 3])
        self.assertTrue(all(e["day"] <= g.day for v in log.values() for e in v))
        # the current-market view for A is not shown while in B; only the stale dated entry
        o = g.observe()
        self.assertEqual(o["country"], "B")
        self.assertNotIn("A/steel", json.dumps(o["market"]))

    def test_log_reflects_inventory_seen_after_trades(self):
        g = new_game(103)
        g.act({"type": "buy", "commodity": "steel", "quantity": 5})
        self.assertEqual(g.observation_log("steel")["A/steel"][-1]["inventory"], g.s["markets"]["A/steel"]["available"])

    def test_player_interface_has_no_privileged_path(self):
        g = new_game(104)
        p = PlayerInterface(g)
        public = [n for n in dir(p) if not n.startswith("_")]
        self.assertEqual(sorted(public), sorted(["observe", "public_info", "valid_actions", "act", "end_day", "is_finished",
                                                 "final_report", "observation_log"]))
        with self.assertRaises(AttributeError):
            p.game
        with self.assertRaises(AttributeError):
            p.extra = 1          # __slots__: nothing can be attached

    def test_privileged_access_is_separate(self):
        g = new_game(105)
        d = DiagnosticAccess(g)
        self.assertTrue(DiagnosticAccess.PRIVILEGED)
        self.assertEqual(len(d.news_schedule()), 60)
        self.assertEqual(len(d.future_news()), 59)
        allm = d.all_markets_today()
        self.assertTrue(any(k.startswith("B/") for k in allm))
        o = g.observe()
        self.assertFalse(any(m for m in o["market"] if "k" in m))
        # mutating privileged copies does not touch the game
        hist = d.price_history()
        hist[0]["ref"]["steel"] = -1
        self.assertNotEqual(g.s["history"][0]["ref"]["steel"], -1)

    def test_news_shows_headline_and_body_only(self):
        """OP-GAME-09 resolved: headline and body; no effects, affected commodities, episode id or future news."""
        from industrial_merchant import Config, ConfigError
        g = new_game(106)
        go_to_day(g, 45)
        o = g.observe()
        for n in [o["news"]] + o["news_history"]:
            self.assertEqual(set(n), {"day", "headline", "body", "image"})
            self.assertEqual(len(n["body"]), 3)
        flat = json.dumps(o)
        for leak in ('"effects"', '"rate"', '"direction"', '"episode_id"', '"commodity_id"'):
            self.assertNotIn(leak, flat)
        future = [g.content.episodes[e]["headline"] for e in g.s["news_schedule"][45:]]
        self.assertFalse(any(h in flat for h in future))
        r = g.end_day()
        self.assertNotIn("episode_id", json.dumps(r.to_dict()))
        self.assertNotIn("news", g.public_info()["rules"])           # no visibility switch exists any more
        with self.assertRaises(ConfigError):
            Config.load(overrides={"news": {"effect_visibility": "full"}})

    def test_news_history_is_past_only(self):
        g = new_game(107)
        go_to_day(g, 12)
        hist = g.observe()["news_history"]
        self.assertEqual([h["day"] for h in hist], list(range(1, 13)))
        self.assertEqual([h["headline"] for h in hist], [g.content.episodes[e]["headline"] for e in g.s["news_schedule"][:12]])


if __name__ == "__main__":
    unittest.main()
