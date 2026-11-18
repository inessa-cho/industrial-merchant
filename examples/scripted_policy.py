"""A deterministic, rule-based scripted player used by the headless example, tests and benchmarks.

It uses only the standard PlayerInterface (current-country market, dated observation log, own state) and
exercises most systems: trading, travel, loans, insurance, ship upgrades, a house and a car. It is a test
driver, not an Agent Lab strategy, and it is deliberately simple.
"""


def plan_day(player):
    """Yield actions for the current day (the caller executes them in order). Deterministic for a given observation."""
    o = player.observe(include_news_history=False)
    day, p = o["day"], o["player"]
    log = o["observation_log"]
    acts = []
    if day == 3 and p["debt"]["total"] == 0:
        acts.append({"type": "take_loan", "amount": 2000})
    if day == 4:
        acts.append({"type": "set_insurance", "active": True})
    if day == 45 and p["debt"]["total"] > 0:
        acts.append({"type": "repay_loan", "amount": min(p["debt"]["total"], p["cash"])})
    return acts, o, log


def best_elsewhere(log, here, commodity):
    best = None
    for key, entries in log.items():
        c, cid = key.split("/")
        if cid != commodity or c == here or not entries:
            continue
        last = entries[-1]
        if best is None or last["price"] > best[1]:
            best = (c, last["price"], last["day"])
    return best


def play_day(player, record=None):
    """Play one day with the scripted rules; ``record`` (list) receives every executed action."""
    def do(a):
        r = player.act(a)
        if record is not None:
            record.append(a)
        return r

    acts, o, log = plan_day(player)
    for a in acts:
        do(a)
    for _ in range(3):
        o = player.observe(include_news_history=False)
        here, day = o["country"], o["day"]
        # sell holdings that are worth more here than paid (keep everything on Day 60 for final valuation)
        for m in o["market"]:
            if m["held"] and day < 60 and m["price"] > (m["avg_purchase_price"] or 0) * 1.02:
                do({"type": "sell", "commodity": m["commodity"], "quantity": m["held"]})
        o = player.observe(include_news_history=False)
        p = o["player"]
        if p["cash"] > 30000 and p["ship"]["tier"] < 3:
            do({"type": "upgrade_ship", "tier": p["ship"]["tier"] + 1})
        if day == 50 and p["house"] is None and p["cash"] > 20000:
            do({"type": "buy_house", "tier": 1})
        if day == 52 and p["car"] is None and p["cash"] > 8000:
            do({"type": "buy_car", "tier": 1})
        o = player.observe(include_news_history=False)
        log = o["observation_log"]
        # buy the good with the best observed margin to another country
        cands = []
        for m in o["market"]:
            b = best_elsewhere(log, here, m["commodity"])
            if b and m["available"] > 0 and b[1] > m["price"] * 1.03:
                cands.append((b[1] / m["price"], m["commodity"], b[0]))
        cands.sort(key=lambda x: (-x[0], x[1]))
        target = None
        for ratio, cid, dest in cands[:2]:
            o2 = player.observe(include_log=False, include_news_history=False)
            p2, mk = o2["player"], next(x for x in o2["market"] if x["commodity"] == cid)
            q = min(mk["available"], p2["capacity_free"], int(p2["cash"] * 0.9 // mk["price"]))
            if q > 0:
                do({"type": "buy", "commodity": cid, "quantity": q})
                target = target or dest
        if o["moves_left"] == 0:
            break
        dests = [c for c in o["active_countries"] if c != here]
        if target is None:  # explore: visit the active country seen least recently
            seen = {c: max((e[-1]["day"] for k, e in log.items() if k.startswith(c + "/") and e), default=0) for c in dests}
            target = min(dests, key=lambda c: (seen[c], c))
        if target not in dests:
            break
        do({"type": "travel", "country": target})
    do({"type": "end_day"})


def play_game(player, record=None):
    while not player.is_finished():
        play_day(player, record)
    return player.final_report()
