import unittest

from helpers import new_game, go_to_day, market_of
from industrial_merchant import rules


class TestProgression(unittest.TestCase):
    def test_sixty_days_and_tiers(self):
        g = new_game(11)
        seen = []
        while not g.is_finished():
            o = g.observe(include_log=False, include_news_history=False)
            seen.append((o["day"], o["tier"], tuple(o["active_countries"]), len(o["unlocked_commodities"])))
            self.assertEqual(o["moves_left"], 3)
            g.end_day()
        self.assertEqual([d for d, *_ in seen], list(range(1, 61)))
        expect = {1: ("ABC", 14), 30: ("ABC", 14), 31: ("ABCD", 17), 40: ("ABCD", 17), 41: ("ABCDE", 20),
                  50: ("ABCDE", 20), 51: ("ABCDEF", 24), 60: ("ABCDEF", 24)}
        for day, tier, act, n in seen:
            self.assertEqual(tier, rules.tier_of_day(day))
            if day in expect:
                self.assertEqual(("".join(act), n), expect[day], day)
        self.assertEqual(len(g.s["history"]), 60)  # no Day 61 update
        self.assertEqual(g.day, 60)

    def test_open_markets_follow_available_from_tier(self):
        g = new_game(12)
        ct = g.content
        for day in (1, 30, 31, 40, 41, 50, 51, 60):
            go_to_day(g, day)
            t = rules.tier_of_day(day)
            expected = {k for k in ct.market_order if rules.COUNTRY_UNLOCK_TIER[ct.markets[k]["country"]] <= t
                        and ct.markets[k]["available_from_tier"] <= t}
            self.assertEqual(set(g.s["markets"]), expected, day)
        self.assertEqual(set(g.s["markets"]), set(ct.markets))  # Day 60: every registered market open

    def test_existing_country_gains_markets_at_tier_change(self):
        g = new_game(13)
        go_to_day(g, 30)
        self.assertIsNone(market_of(g, "A", "lithium"))
        r = g.act({"type": "buy", "commodity": "lithium", "quantity": 1})
        self.assertEqual(r.error_code, "market_not_open")
        g.end_day()
        self.assertIsNotNone(market_of(g, "A", "lithium"))   # Arvenia lithium opens with Dalmora (GAME_SPEC §2.1)
        self.assertTrue(g.act({"type": "buy", "commodity": "lithium", "quantity": 1}).ok)

    def test_country_unlocks(self):
        g = new_game(14)
        for day, country in ((30, "D"), (40, "E"), (50, "F")):
            go_to_day(g, day)
            self.assertEqual(g.act({"type": "travel", "country": country}).error_code, "country_locked")
            g.end_day()
            self.assertTrue(g.act({"type": "travel", "country": country}).ok, country)

    def test_travel_allowance(self):
        g = new_game(15)
        for c in ("B", "C", "A"):
            self.assertTrue(g.act({"type": "travel", "country": c}).ok)
        r = g.act({"type": "travel", "country": "B"})
        self.assertEqual(r.error_code, "no_moves_left")
        g.end_day()
        self.assertEqual(g.s["moves_left"], 3)          # reset, no carry-over
        g.act({"type": "travel", "country": "B"})
        g.end_day()
        self.assertEqual(g.s["moves_left"], 3)          # unused moves do not carry over either
        self.assertEqual(g.act({"type": "travel", "country": "B"}).error_code, "already_there")
        self.assertEqual(g.act({"type": "travel", "country": "Z"}).error_code, "invalid_destination")

    def test_trading_does_not_use_moves(self):
        g = new_game(16)
        g.act({"type": "buy", "commodity": "steel", "quantity": 3})
        g.act({"type": "sell", "commodity": "steel", "quantity": 3})
        g.act({"type": "take_loan", "amount": 100})
        self.assertEqual(g.s["moves_left"], 3)

    def test_day_60_playable_then_final(self):
        g = new_game(17)
        go_to_day(g, 60)
        self.assertFalse(g.is_finished())
        self.assertIsNone(g.final_report())
        self.assertTrue(g.act({"type": "buy", "commodity": "steel", "quantity": 2}).ok)
        self.assertTrue(g.act({"type": "travel", "country": "F"}).ok)
        self.assertTrue(g.act({"type": "travel", "country": "E"}).ok)
        r = g.end_day()
        self.assertTrue(r.ok and r.details["finished"])
        self.assertTrue(g.is_finished())
        self.assertIsNotNone(g.final_report())
        for a in ({"type": "end_day"}, {"type": "buy", "commodity": "steel", "quantity": 1}):
            self.assertEqual(g.act(a).error_code, "game_finished")
        self.assertEqual(g.valid_actions(), [])

    def test_news_schedule_shuffled_within_bands(self):
        g = new_game(18)
        sched = g.s["news_schedule"]
        ct = g.content
        for t, (a, b) in rules.TIER_DAYS.items():
            band = sched[a - 1:b]
            self.assertEqual(sorted(band), sorted(ct.episodes_by_tier[t]))
            self.assertTrue(all(ct.episodes[e]["tier"] == t for e in band))
        self.assertEqual(len(set(sched)), 60)
        self.assertNotEqual(sched, new_game(19).s["news_schedule"])
        self.assertEqual(sched, new_game(18).s["news_schedule"])

    def test_day_one_news_applied_before_trading(self):
        g = new_game(20)
        first = g.s["history"][0]
        self.assertEqual(first["day"], 1)
        self.assertEqual(first["episode_id"], g.s["news_schedule"][0])
        p0 = {c: g.content.commodities[c]["base_price"] for c in g.content.commodity_order}
        ep = g.content.episodes[first["episode_id"]]
        for cid, rate, _ in ep["effects"]:
            self.assertNotEqual(first["ref"][cid], p0[cid])
            self.assertEqual(rate > 0, first["ref"][cid] > p0[cid] * 0.97 if rate > 0.03 else True)
        self.assertEqual(g.observe()["news"]["headline"], ep["headline"])
        self.assertEqual(g.s["country"], "A")            # OP-GAME-04 resolved: start in Arvenia


if __name__ == "__main__":
    unittest.main()
