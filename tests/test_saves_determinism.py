import json, os, tempfile, unittest
from pathlib import Path

from helpers import new_game, go_to_day, full_state, PlayerInterface, default_cfg_content
from industrial_merchant import Game, SaveError, RunSave
from industrial_merchant import saves
from scripted_policy import play_day, play_game


def scripted_run(seed, overrides=None):
    g = new_game(seed, overrides=overrides)
    record = []
    play_game(PlayerInterface(g), record)
    return g, record


class TestDeterminism(unittest.TestCase):
    def test_same_seed_same_actions_same_game(self):
        g1, rec1 = scripted_run(301)
        g2, rec2 = scripted_run(301)
        self.assertEqual(rec1, rec2)
        self.assertEqual(full_state(g1), full_state(g2))
        self.assertEqual(g1.final_report(), g2.final_report())
        self.assertGreater(len(rec1), 150)
        kinds = {a["type"] for a in rec1}
        self.assertTrue({"buy", "sell", "travel", "take_loan", "set_insurance", "end_day"} <= kinds, kinds)

    def test_replay_of_recorded_actions(self):
        g1, rec = scripted_run(302)
        g2 = new_game(302)
        for a in rec:
            g2.act(a)
        self.assertEqual(full_state(g1), full_state(g2))

    def test_different_seeds_differ(self):
        self.assertNotEqual(scripted_run(303)[0].final_report()["net_worth"], scripted_run(304)[0].final_report()["net_worth"])

    def test_fresh_content_load_gives_identical_game(self):
        from industrial_merchant import Config, Content
        cfg = Config.load()
        g1 = Game(305, cfg, Content.load(cfg))
        g2 = new_game(305)
        go_to_day(g1, 60)
        go_to_day(g2, 60)
        self.assertEqual(full_state(g1), full_state(g2))


class TestSaveLoad(unittest.TestCase):
    def test_save_load_resume_equivalence(self):
        """Uninterrupted game vs. save -> JSON -> load -> continue, at several points, with identical actions."""
        seed = 311
        ref, rec = scripted_run(seed)
        for cut in (1, 37, len(rec) // 2, len(rec) - 3):
            g = new_game(seed)
            for a in rec[:cut]:
                g.act(a)
            blob = json.dumps(g.to_dict())
            g = Game.from_dict(json.loads(blob))
            for a in rec[cut:]:
                g.act(a)
            self.assertEqual(full_state(g), full_state(ref), f"cut {cut}")
            self.assertEqual(g.final_report(), ref.final_report())

    def test_mid_day_save_preserves_market_state(self):
        g = new_game(312)
        g.act({"type": "buy", "commodity": "steel", "quantity": 6})
        g.act({"type": "travel", "country": "B"})
        h = Game.from_dict(json.loads(json.dumps(g.to_dict())))
        self.assertEqual(full_state(g), full_state(h))
        for a in ({"type": "travel", "country": "C"}, {"type": "end_day"}, {"type": "travel", "country": "A"}):
            self.assertEqual(g.act(a).to_dict(), h.act(a).to_dict())
        self.assertEqual(full_state(g), full_state(h))

    def test_single_slot_autosave_after_every_successful_action(self):
        """OP-GAME-11 resolved: one slot per run, autosave after each successful action and day transition."""
        with tempfile.TemporaryDirectory() as d:
            slot = Path(d) / "run.json"
            g = RunSave(slot).attach(new_game(313))
            saver = RunSave(slot)
            actions = [{"type": "buy", "commodity": "steel", "quantity": 3}, {"type": "sell", "commodity": "coal", "quantity": 1},
                       {"type": "travel", "country": "B"}, {"type": "buy", "commodity": "steel", "quantity": 10 ** 6},
                       {"type": "take_loan", "amount": 100}, {"type": "end_day"}, {"type": "fly"}, {"type": "set_insurance", "active": True}]
            for a in actions:
                before_file = slot.read_bytes()
                r = g.act(a)
                on_disk = json.loads(slot.read_text())
                if r.ok:
                    self.assertEqual(on_disk["state"], json.loads(json.dumps(g.s)), a)     # slot = state after the action
                    self.assertEqual(on_disk["rng"]["streams"], g.rng.get_state())
                else:
                    self.assertEqual(slot.read_bytes(), before_file, a)                   # rejected: not saved
            self.assertEqual(sorted(os.listdir(d)), ["run.json"])                         # one slot, no history, no temp files
            # manual save overwrites the same slot
            self.assertEqual(saver.save(g), slot)
            self.assertEqual(sorted(os.listdir(d)), ["run.json"])
            self.assertFalse(hasattr(saver, "slot_path"))

    def test_resume_from_autosave_preserves_rng(self):
        """Crash anywhere, reload the slot, continue: identical to the uninterrupted game (all streams restored)."""
        seed = 318
        ref, rec = scripted_run(seed)
        with tempfile.TemporaryDirectory() as d:
            slot = Path(d) / "run.json"
            g = RunSave(slot).attach(new_game(seed))
            cut = len(rec) * 2 // 3
            for a in rec[:cut]:
                g.act(a)
            del g                                                                       # "crash"
            g = RunSave(slot).load()
            RunSave(slot).attach(g)
            for a in rec[cut:]:
                g.act(a)
            self.assertEqual(full_state(g), full_state(ref))
            self.assertEqual(g.final_report(), ref.final_report())
            self.assertEqual(json.loads(slot.read_text())["state"]["final"], ref.final_report())

    def test_persistence_is_optional(self):
        """A plain Game does no file I/O (headless batches); autosave exists only when a RunSave is attached."""
        g = new_game(319)
        self.assertEqual(g._hooks, [])
        with tempfile.TemporaryDirectory() as d:
            import os as _os
            cwd = _os.getcwd()
            _os.chdir(d)
            try:
                play_game(PlayerInterface(g))
                self.assertEqual(_os.listdir(d), [])
            finally:
                _os.chdir(cwd)

    def test_write_is_atomic_on_failure(self):
        with tempfile.TemporaryDirectory() as d:
            g = new_game(314)
            p = saves.write_atomic(Path(d) / "s.json", g)
            good = p.read_text()
            class Boom(Exception):
                pass
            orig = g.to_dict
            g.to_dict = lambda: {"bad": object()}       # not serializable: fails before touching the file
            with self.assertRaises(TypeError):
                saves.write_atomic(p, g)
            g.to_dict = orig
            self.assertEqual(p.read_text(), good)
            self.assertEqual(os.listdir(d), ["s.json"])

    def test_no_save_during_action(self):
        g = new_game(315)
        seen = []
        orig = g._a_buy
        def inner(a):
            try:
                g.to_dict()
            except SaveError as e:
                seen.append(str(e))
            return orig(a)
        g._a_buy = inner
        g.act({"type": "buy", "commodity": "steel", "quantity": 1})
        self.assertEqual(len(seen), 1)

    def test_rejects_incompatible_saves(self):
        g = new_game(316)
        d = g.to_dict()
        for mutate, msg in ((lambda x: x.update(format_version=99), "format version"),
                            (lambda x: x.update(format="other"), "not an Industrial Merchant save"),
                            (lambda x: x["rng"].update(version="old"), "RNG"),
                            (lambda x: x.update(content_fingerprint="0" * 64), "content dataset differs"),
                            (lambda x: x["config"]["bank"].update(interest_rate_per_day=0.5), "fingerprint")):
            bad = json.loads(json.dumps(d))
            mutate(bad)
            with self.assertRaisesRegex(SaveError, msg):
                Game.from_dict(bad)

    def test_save_records_versions(self):
        d = new_game(317).to_dict()
        self.assertEqual((d["format"], d["format_version"]), ("industrial-merchant-save", 3))
        self.assertEqual(d["rng"]["version"], "im-rng-1")
        self.assertEqual(set(d["rng"]["streams"]), {"news_schedule", "global_price_noise", "country_market_variation",
                                                   "market_inventory", "transport_accidents", "house_resale", "final_house_valuation"})
        self.assertEqual(len(d["state"]["news_schedule"]), 60)
        self.assertEqual(d["content_version"], "1.0.3")


class TestCLI(unittest.TestCase):
    def test_scripted_cli_session(self):
        from industrial_merchant.cli import run
        out = []
        with tempfile.TemporaryDirectory() as d:
            g = new_game(321)
            sm = RunSave(Path(d) / "run.json")
            sm.attach(g)
            run(g, sm, ["news", "market", "buy steel 2", "sell steel 1", "sell coal 1", "go B", "status", "save", "end",
                        "load", "status", "report", "bogus"], out=out.append)
        text = "\n".join(out)
        for frag in ("Day 1:", "ok {\"commodity\": \"steel\", \"quantity\": 2", "rejected [market_not_open]",
                     "saved to", "--- Day 2:", "loaded: day 2", "after Day 60", "unknown command"):
            self.assertIn(frag, text)


if __name__ == "__main__":
    unittest.main()
