"""Minimal development CLI (not the game UI). All rules live in the engine; this only parses commands.

    python3 -m industrial_merchant --seed 42 [--saves DIR] [--overrides FILE]
    python3 -m industrial_merchant --seed 42 --commands "buy steel 5; go B; sell steel 5; end"
"""
import argparse, json, shlex, sys

from .config import Config
from .content import Content
from .engine import Game, SaveError
from .interface import PlayerInterface
from .saves import SaveManager

HELP = """commands:
  news | market | status | cargo | log [commodity] | actions | rules
  buy <commodity> <qty> | sell <commodity> <qty> | go <A-F>
  loan <amount> | repay <amount> | insure on|off | ship <tier>
  house buy|upgrade <tier> | house sell | car buy|upgrade <tier> | car sell
  end | save <slot> | load <slot|autosave> | saves | report | json | help | quit"""


def fmt_market(o):
    lines = [f"{o['country']} day {o['day']} (tier {o['tier']}), moves left {o['moves_left']}"]
    for m in o["market"]:
        held = f"  held {m['held']} @ {m['avg_purchase_price']}" if m["held"] else ""
        lines.append(f"  {m['commodity']:<22} {m['price']:>9.1f}  avail {m['available']:>5}{held}")
    for m in o["registered_not_open"]:
        lines.append(f"  {m['commodity']:<22}   (opens in tier {m['opens_in_tier']})")
    return "\n".join(lines)


def fmt_status(o):
    p = o["player"]
    return (f"cash {p['cash']:.1f}  debt {p['debt']['total']:.1f}  cargo {p['cargo_used']}/{p['capacity']}  ship tier {p['ship']['tier']} "
            f"(value {p['ship']['value']:.1f})  insurance {'on' if p['insurance']['active'] else 'off'}  house {p['house']}  car {p['car']}")


def parse(words):
    w = words
    c = w[0]
    if c == "buy" or c == "sell":
        return {"type": c, "commodity": w[1], "quantity": int(w[2])}
    if c == "go":
        return {"type": "travel", "country": w[1].upper()}
    if c == "end":
        return {"type": "end_day"}
    if c == "loan":
        return {"type": "take_loan", "amount": float(w[1])}
    if c == "repay":
        return {"type": "repay_loan", "amount": float(w[1])}
    if c == "insure":
        return {"type": "set_insurance", "active": w[1] == "on"}
    if c == "ship":
        return {"type": "upgrade_ship", "tier": int(w[1])}
    if c in ("house", "car"):
        if w[1] == "sell":
            return {"type": f"sell_{c}"}
        return {"type": f"{w[1]}_{c}", "tier": int(w[2])}
    return None


def run(game, saves, lines, out=print, autosave=True):
    player = PlayerInterface(game)
    for raw in lines:
        try:
            words = shlex.split(raw)
        except ValueError as e:
            out(f"error: {e}")
            continue
        if not words:
            continue
        c = words[0]
        try:
            if c in ("quit", "exit"):
                return game
            elif c == "help":
                out(HELP)
            elif c == "news":
                n = player.observe(include_log=False, include_news_history=False)["news"]
                out(f"Day {n['day']}: {n['headline']}\n  " + "\n  ".join(n["body"]) + (f"\n  effects: {n['effects']}" if "effects" in n else ""))
            elif c == "market":
                out(fmt_market(player.observe(include_log=False, include_news_history=False)))
            elif c in ("status", "cargo"):
                o = player.observe(include_log=False, include_news_history=False)
                out(fmt_status(o) + ("\n  " + json.dumps(o["player"]["cargo"]) if c == "cargo" else ""))
            elif c == "log":
                out(json.dumps(player.observation_log(words[1] if len(words) > 1 else None), indent=1))
            elif c == "actions":
                out("\n".join(json.dumps(a) for a in player.valid_actions()))
            elif c == "rules":
                out(json.dumps(player.public_info()["rules"], indent=1))
            elif c == "report":
                r = player.final_report()
                out(json.dumps(r, indent=1) if r else "the final report exists after Day 60 has been ended")
            elif c == "json":
                out(json.dumps(player.observe(), indent=1))
            elif c == "save":
                out(f"saved to {saves.save(game, int(words[1]))}")
            elif c == "load":
                slot = words[1] if words[1] == "autosave" else int(words[1])
                game = saves.load(slot)
                player = PlayerInterface(game)
                if autosave:
                    saves.enable_autosave(game)
                out(f"loaded {slot}: day {game.day}")
            elif c == "saves":
                out(json.dumps(saves.list(), indent=1))
            else:
                a = parse(words)
                if a is None:
                    out(f"unknown command {c!r}; type help")
                    continue
                r = player.act(a)
                out(("ok " + json.dumps(r.details)) if r.ok else f"rejected [{r.error_code}] {r.message}")
                if r.ok and a["type"] == "end_day" and not game.is_finished():
                    n = player.observe(include_log=False, include_news_history=False)["news"]
                    out(f"--- Day {n['day']}: {n['headline']}")
                elif r.ok and game.is_finished():
                    out(f"--- Game over. Net worth {player.final_report()['net_worth']:.1f}. Type report.")
        except (IndexError, ValueError) as e:
            out(f"bad arguments for {c!r}: {e}")
        except SaveError as e:
            out(f"save error: {e}")
    return game


def main(argv=None):
    ap = argparse.ArgumentParser(prog="industrial_merchant", description="Industrial Merchant development CLI")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("--saves", default="saves", help="save directory (default ./saves)")
    ap.add_argument("--overrides", help="JSON file with configuration overrides")
    ap.add_argument("--load", help="start from a save file instead of a new game")
    ap.add_argument("--commands", help="semicolon-separated commands to run non-interactively")
    ap.add_argument("--no-autosave", action="store_true")
    args = ap.parse_args(argv)
    if args.load:
        from .saves import read
        game = read(args.load)
    else:
        cfg = Config.load(overrides=args.overrides)
        game = Game(args.seed, cfg, Content.load(cfg))
    saves = SaveManager(args.saves, game.config)
    if not args.no_autosave:
        saves.enable_autosave(game)
    if args.commands is not None:
        run(game, saves, args.commands.split(";"), autosave=not args.no_autosave)
        return 0
    print(f"Industrial Merchant dev CLI, seed {game.master_seed}. Type help.")
    run(game, saves, ["news", "market"], autosave=False)

    def lines():
        while True:
            try:
                yield input("> ")
            except EOFError:
                return
    run(game, saves, lines(), autosave=not args.no_autosave)
    return 0


if __name__ == "__main__":
    sys.exit(main())
