#!/usr/bin/env python3
"""Engine benchmark (Mac first; the same script runs unchanged on Termux).

Measures: config + content load, game construction, time per day and per complete 60-day game for an
end-day-only game and for the scripted policy (representative trading, travel, loans, insurance, assets),
throughput over repeated complete games, save/load cost, and peak memory.

    python3 bench/benchmark.py [--games 200] [--json out.json]
"""
import argparse, json, platform, resource, sys, time, tracemalloc
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "examples"))
from industrial_merchant import Config, Content, Game, PlayerInterface, RunSave, ENGINE_VERSION, rng_record  # noqa: E402
from scripted_policy import play_game  # noqa: E402


def timed(fn, n=1):
    t = time.perf_counter()
    for _ in range(n):
        out = fn()
    return (time.perf_counter() - t) / n, out


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--games", type=int, default=200)
    ap.add_argument("--json")
    a = ap.parse_args()
    res = {"engine_version": ENGINE_VERSION, "python": platform.python_version(), "platform": platform.platform(),
           "machine": platform.machine(), "rng": rng_record()["implementation"], "games": a.games}

    t_cfg, cfg = timed(Config.load, 5)
    t_content, content = timed(lambda: Content.load(cfg), 5)
    t_new, _ = timed(lambda: Game(1, cfg, content), 50)
    res["init_ms"] = {"config_load": t_cfg * 1e3, "content_load_and_validate": t_content * 1e3, "new_game_incl_day1": t_new * 1e3}

    def empty_game(seed):
        g = Game(seed, cfg, content)
        while not g.is_finished():
            g.end_day()
        return g

    def scripted_game(seed):
        g = Game(seed, cfg, content)
        rec = []
        play_game(PlayerInterface(g), rec)
        return g, len(rec)

    t_empty, _ = timed(lambda: empty_game(7), 20)
    t0 = time.perf_counter()
    actions = 0
    for seed in range(a.games):
        _, n = scripted_game(seed)
        actions += n
    t_scripted = (time.perf_counter() - t0) / a.games
    res["empty_game"] = {"seconds_per_game": t_empty, "ms_per_day": t_empty / 60 * 1e3}
    res["scripted_game"] = {"seconds_per_game": t_scripted, "ms_per_day": t_scripted / 60 * 1e3,
                            "actions_per_game": actions / a.games, "games_per_minute": 60 / t_scripted,
                            "us_per_action": t_scripted / (actions / a.games) * 1e6}

    import tempfile
    with tempfile.TemporaryDirectory() as d:          # interactive-style run: autosave after every successful action
        t0 = time.perf_counter()
        writes = 0
        for seed in range(5):
            rs = RunSave(Path(d) / f"run{seed}.json")
            g = rs.attach(Game(seed, cfg, content))
            play_game(PlayerInterface(g))
            writes += rs.writes
        t_auto = (time.perf_counter() - t0) / 5
    res["autosave_game"] = {"seconds_per_game": t_auto, "writes_per_game": writes / 5,
                            "ms_per_write": (t_auto - t_scripted) / (writes / 5) * 1e3,
                            "note": "persistence is opt-in; batch runs (scripted_game above) attach no RunSave and write nothing"}

    g, _ = scripted_game(12345)
    t_dump, blob = timed(lambda: json.dumps(g.to_dict(), separators=(",", ":")), 5)
    t_load, _ = timed(lambda: Game.from_dict(json.loads(blob)), 5)
    res["save"] = {"bytes_end_of_game": len(blob), "serialize_ms": t_dump * 1e3, "restore_ms": t_load * 1e3}

    tracemalloc.start()
    scripted_game(99)
    cur, peak = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    tracemalloc.start()
    c2 = Content.load(cfg)
    _, peak_content = tracemalloc.get_traced_memory()
    tracemalloc.stop()
    rss = resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
    res["memory"] = {"peak_python_alloc_one_game_kib": peak / 1024, "peak_python_alloc_content_load_kib": peak_content / 1024,
                     "process_max_rss_mib": rss / (1024 * 1024 if sys.platform == "darwin" else 1024)}
    print(json.dumps(res, indent=1))
    if a.json:
        Path(a.json).write_text(json.dumps(res, indent=1))


if __name__ == "__main__":
    main()
