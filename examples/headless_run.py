#!/usr/bin/env python3
"""Non-interactive headless execution example.

1. Plays complete games with a deterministic scripted policy through the standard PlayerInterface.
2. Records the exact action sequence to JSONL and replays it on a fresh game with the same seed.
3. Prints a JSON summary and confirms the replay reproduces the final report exactly.

    python3 examples/headless_run.py --seeds 1 2 3 [--out actions.jsonl] [--overrides params.json]
"""
import argparse, json, sys, time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
sys.path.insert(0, str(ROOT / "examples"))
from industrial_merchant import Config, Content, Game, PlayerInterface  # noqa: E402
from scripted_policy import play_game  # noqa: E402


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--seeds", type=int, nargs="+", default=[1, 2, 3])
    ap.add_argument("--overrides")
    ap.add_argument("--out", help="write the recorded actions of the first seed as JSONL")
    a = ap.parse_args()
    cfg = Config.load(overrides=a.overrides)
    content = Content.load(cfg)                      # load and validate once, reuse for every game
    rows = []
    for i, seed in enumerate(a.seeds):
        t = time.perf_counter()
        record = []
        final = play_game(PlayerInterface(Game(seed, cfg, content)), record)
        replay = Game(seed, cfg, content)
        for act in record:
            replay.act(act)                          # rejected actions are replayed too; they change nothing
        same = replay.final_report() == final
        rows.append({"seed": seed, "net_worth": final["net_worth"], "components": final["components"], "actions": len(record),
                     "replay_identical": same, "seconds": round(time.perf_counter() - t, 4)})
        if a.out and i == 0:
            Path(a.out).write_text("".join(json.dumps(x) + "\n" for x in record))
    print(json.dumps({"engine_config": cfg.fingerprint[:16], "content_version": content.content_version, "games": rows}, indent=1))
    return 0 if all(r["replay_identical"] for r in rows) else 1


if __name__ == "__main__":
    sys.exit(main())
