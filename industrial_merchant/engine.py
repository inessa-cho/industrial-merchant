"""Headless, deterministic Industrial Merchant game engine.

``Game`` holds the complete state and is the only implementation of the rules (REPOSITORY_ARCHITECTURE §2).
Adapters (CLI, PlayerInterface, labs) call it; they never re-implement economics.

Public player methods:  observe(), public_info(), valid_actions(), act(), end_day(), is_finished(), final_report()
Persistence:            to_dict() / Game.from_dict()   (see saves.py for files and slots)
Privileged access:      industrial_merchant.privileged.DiagnosticAccess(game)   (never via observe())
"""
import copy
from decimal import Decimal
from fractions import Fraction

from . import rules
from .config import Config
from .content import Content
from .money import from_credits, to_credits, half_up, floor_dec, dec, mul_rate, round_price
from .rng import Streams, rng_record
from .rules import DAYS, MOVES_PER_DAY, tier_of_day, active_countries, market_key

ENGINE_VERSION = "0.1.0"
SAVE_FORMAT = "industrial-merchant-save"
SAVE_FORMAT_VERSION = 1


class EngineError(RuntimeError):
    """Engine invariant broken (a bug or inconsistent state), never a player error."""


class SaveError(RuntimeError):
    pass


class ActionResult:
    __slots__ = ("ok", "action", "error_code", "message", "details", "seq")

    def __init__(self, ok, action, error_code=None, message="", details=None, seq=None):
        self.ok, self.action, self.error_code, self.message, self.details, self.seq = ok, action, error_code, message, details or {}, seq

    def to_dict(self):
        return {"ok": self.ok, "action": self.action, "error": None if self.ok else {"code": self.error_code, "message": self.message},
                "details": self.details, "seq": self.seq}

    def __repr__(self):
        return f"ActionResult(ok={self.ok}, error={self.error_code!r}, details={self.details!r})"


class Rejected(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code, self.message = code, message


ACTION_TYPES = ("buy", "sell", "travel", "end_day", "take_loan", "repay_loan", "upgrade_ship", "set_insurance",
                "buy_house", "upgrade_house", "sell_house", "buy_car", "upgrade_car", "sell_car")


def _frac(s):
    return Fraction(s) if s else Fraction(0)


class Game:
    # ================================================================== construction
    def __init__(self, master_seed, config=None, content=None, content_dir=None, *, _restore=None):
        self.config = config if config is not None else Config.load(content_dir=content_dir)
        self.content = content if content is not None else Content.load(self.config, content_dir=content_dir)
        self._busy = False
        self._hooks = []
        c = self.config
        self._prices_rule = c["price_rounding"]
        if _restore is not None:
            self.master_seed = _restore["master_seed"]
            self.rng = Streams(states=_restore["rng"]["streams"])
            self.s = _restore["state"]
            return
        self.master_seed = master_seed
        self.rng = Streams(master_seed)
        start = c["start"]
        self.s = {
            "day": 0, "phase": "playing", "country": start["country"], "moves_left": MOVES_PER_DAY,
            "cash": from_credits(start["cash"]), "debt_principal": 0, "debt_interest": 0,
            "cargo": {},  # cid -> {"qty": int, "avg": "n/d" Fraction in deci-credits}
            "ship": {"tier": start["ship_tier"], "acquired_day": 1, "base_value": self._ship_tier(start["ship_tier"])["base_value"]},
            "insurance": {"active": False},
            "house": None, "car": None,
            "ref_price": {cid: self.content.commodities[cid]["base_price"] for cid in self.content.commodity_order},
            "k": {},            # market -> current K (random-walk state of open markets)
            "markets": {},      # open market -> {"price", "k", "q", "available"} for today
            "news_schedule": self._make_schedule(),
            "history": [],      # per day: ref prices, local prices, inventories, news id (internal)
            "observations": {},  # market -> [{"day", "price", "inventory"}]  (player-visible log)
            "transactions": [],
            "interest_paid": 0, "premiums_paid": 0, "compensation_received": 0,
            "seq": 0, "final": None,
        }
        self._start_day(1)

    @classmethod
    def new(cls, master_seed, overrides=None, content_dir=None, verify_manifest=True):
        cfg = Config.load(overrides=overrides, content_dir=content_dir)
        return cls(master_seed, cfg, Content.load(cfg, content_dir=content_dir, verify_manifest=verify_manifest))

    def _ship_tier(self, t):
        return {**self.config["ship"]["tiers"][t - 1], "base_value": from_credits(self.config["ship"]["tiers"][t - 1]["base_value"]),
                "upgrade_cost": from_credits(self.config["ship"]["tiers"][t - 1]["upgrade_cost"])}

    def _make_schedule(self):
        g = self.rng["news_schedule"]
        sched = []
        for t in (1, 2, 3, 4):
            ids = list(self.content.episodes_by_tier[t])   # sorted by episode_id; the shuffle is the only reordering
            g.shuffle(ids)
            sched += ids
        return sched

    # ================================================================== day start (ECONOMIC_ALGORITHM §2-§6)
    def _start_day(self, day):
        s, ct, econ = self.s, self.content, self.config["economy"]
        tier = tier_of_day(day)
        s["day"], s["moves_left"] = day, MOVES_PER_DAY
        ep = ct.episodes[s["news_schedule"][day - 1]]
        d = {cid: r for cid, r, _ in ep["effects"]}
        noise = self.rng["global_price_noise"]
        rd = econ["random_drift"]
        L, U = econ["price_bounds"]["L"], econ["price_bounds"]["U"]
        ref = s["ref_price"]
        new_ref = {}
        for cid in ct.commodity_order:              # fixed order, one draw per commodity per day
            r = noise.truncated_normal(rd["mean"], rd["sd"], rd["bounds"][0], rd["bounds"][1])
            sc = sum(w * d.get(src, 0.0) for src, w in ct.weights.get(cid, ()))
            m = 1.0 + d.get(cid, 0.0) + sc + r
            if m <= 0:
                raise EngineError(f"day {day}: multiplier {m} <= 0 for {cid}")
            p0 = ct.commodities[cid]["base_price"]
            p = min(max(ref[cid] * m, L * p0), U * p0)
            if abs(p / ref[cid] - 1.0) > econ["sanity_threshold"] + 1e-12:
                raise EngineError(f"day {day}: {cid} moved {p / ref[cid] - 1:+.3f}, beyond the sanity threshold")
            if not (L * p0 - 1e-9 <= p <= U * p0 + 1e-9):
                raise EngineError(f"day {day}: {cid} outside bounds after clamp")
            new_ref[cid] = p
        s["ref_price"] = new_ref
        kv, kg = econ["k_variation"], self.rng["country_market_variation"]
        ug, (ulo, uhi) = self.rng["market_inventory"], econ["inventory_u"]["bounds"]
        markets, local, inv = {}, {}, {}
        for key in ct.market_order:                 # fixed order, one K draw and one inventory draw per market per day
            m = ct.markets[key]
            z = kg.normal(0.0, kv["step_sd"])
            u = ug.uniform(ulo, uhi)
            if not ct.market_open(key, tier):
                continue
            base = m["base_k"]
            dev = kv["max_deviation_from_base"]
            k = min(max(s["k"].get(key, base) + z, base * (1 - dev)), base * (1 + dev))
            s["k"][key] = k
            q = max(0, half_up(Decimal(repr(m["base_stock"] * (1.0 + u)))))
            price = round_price(new_ref[m["commodity"]] * k, self._prices_rule)
            markets[key] = {"price": price, "k": k, "q": q, "available": q}
            local[key], inv[key] = price, q
        s["markets"] = markets
        s["history"].append({"day": day, "episode_id": ep["episode_id"], "ref": dict(new_ref), "local": local, "inventory": inv})
        self._observe_country(s["country"])

    def _observe_country(self, country):
        s, day = self.s, self.s["day"]
        for key, mk in s["markets"].items():
            if key.startswith(country + "/"):
                log = s["observations"].setdefault(key, [])
                entry = {"day": day, "price": mk["price"], "inventory": mk["available"]}
                if log and log[-1]["day"] == day:
                    log[-1] = entry
                else:
                    log.append(entry)

    # ================================================================== helpers
    @property
    def day(self):
        return self.s["day"]

    @property
    def tier(self):
        return tier_of_day(self.s["day"])

    def is_finished(self):
        return self.s["phase"] == "finished"

    def capacity(self):
        return self.config["ship"]["tiers"][self.s["ship"]["tier"] - 1]["capacity"]

    def cargo_used(self):
        return sum(x["qty"] for x in self.s["cargo"].values())

    def debt_total(self):
        return self.s["debt_principal"] + self.s["debt_interest"]

    def _cost_basis(self):
        return sum(x["qty"] * _frac(x["avg"]) for x in self.s["cargo"].values())

    def _bank_here(self):
        ac = self.config["bank"]["available_countries"]
        return ac == "all" or self.s["country"] in ac

    @staticmethod
    def _depreciated(base, acquired_day, eval_day_ends, dep):
        n = max(0, eval_day_ends - acquired_day + 1)   # day-ends survived while owned
        floor = dec(dep["floor_fraction"])
        if dep["method"] == "linear":
            f = max(floor, 1 - dec(dep["rate_per_day"]) * n)
        else:
            f = max(floor, (1 - dec(dep["rate_per_day"])) ** n)
        return half_up(Decimal(base) * f)

    def _day_ends_so_far(self, final=False):
        return self.s["day"] if final else self.s["day"] - 1

    def ship_value(self, final=False):
        sh = self.s["ship"]
        return self._depreciated(sh["base_value"], sh["acquired_day"], self._day_ends_so_far(final), self.config["ship"]["depreciation"])

    def car_value(self, final=False):
        car = self.s["car"]
        if not car:
            return 0
        return self._depreciated(car["price"], car["acquired_day"], self._day_ends_so_far(final), self.config["car"]["depreciation"])

    def _market_here(self, cid):
        if cid not in self.content.commodities:
            raise Rejected("unknown_commodity", f"no commodity {cid!r}")
        key = market_key(self.s["country"], cid)
        if key not in self.content.markets:
            raise Rejected("market_not_registered", f"{cid} is not traded in {rules.COUNTRY_NAMES[self.s['country']]}")
        if key not in self.s["markets"]:
            raise Rejected("market_not_open", f"the {cid} market in {rules.COUNTRY_NAMES[self.s['country']]} opens in tier "
                                              f"{self.content.markets[key]['available_from_tier']}")
        return key, self.s["markets"][key]

    @staticmethod
    def _qty(action):
        q = action.get("quantity")
        if not isinstance(q, int) or isinstance(q, bool) or q <= 0:
            raise Rejected("invalid_parameter", "quantity must be a positive integer")
        return q

    @staticmethod
    def _amount(action):
        try:
            a = from_credits(action.get("amount"))
        except (ValueError, TypeError, ArithmeticError):
            raise Rejected("invalid_parameter", "amount must be a positive number of credits, a multiple of 0.1")
        if a <= 0:
            raise Rejected("invalid_parameter", "amount must be positive")
        return a

    @staticmethod
    def _tier_param(action, n):
        t = action.get("tier")
        if not isinstance(t, int) or isinstance(t, bool) or not 1 <= t <= n:
            raise Rejected("invalid_tier", f"tier must be an integer 1..{n}")
        return t

    # ================================================================== actions
    def act(self, action):
        """Execute one action (a dict with "type"). Returns ActionResult. A rejected action changes nothing."""
        if self._busy:
            raise EngineError("re-entrant action")
        if not isinstance(action, dict) or action.get("type") not in ACTION_TYPES:
            return ActionResult(False, action, "unknown_action", f"action type must be one of {ACTION_TYPES}")
        if self.s["phase"] != "playing":
            return ActionResult(False, action, "game_finished", "the game is over; read final_report()")
        self._busy = True
        try:
            details = getattr(self, "_a_" + action["type"])(action)
        except Rejected as r:
            return ActionResult(False, copy.deepcopy(action), r.code, r.message)
        finally:
            self._busy = False
        self.s["seq"] += 1
        res = ActionResult(True, copy.deepcopy(action), details=details, seq=self.s["seq"])
        for h in list(self._hooks):
            h(self, res)
        return res

    def end_day(self):
        return self.act({"type": "end_day"})

    def add_post_action_hook(self, fn):
        """fn(game, result) runs after every successful action, when the state is consistent (used for autosave)."""
        self._hooks.append(fn)

    def _log(self, kind, **kw):
        rec = {"seq": self.s["seq"] + 1, "day": self.s["day"], "country": self.s["country"], "type": kind, **kw,
               "cash_after": self.s["cash"]}
        self.s["transactions"].append(rec)
        return rec

    # ---- trading (GAME_SPEC §5)
    def _a_buy(self, a):
        cid = a.get("commodity")
        q = self._qty(a)
        key, mk = self._market_here(cid)
        cost = mk["price"] * q
        if q > mk["available"]:
            raise Rejected("insufficient_inventory", f"only {mk['available']} units available")
        if self.cargo_used() + q > self.capacity():
            raise Rejected("insufficient_capacity", f"free cargo capacity is {self.capacity() - self.cargo_used()}")
        if cost > self.s["cash"]:
            raise Rejected("insufficient_cash", f"cost {to_credits(cost)} exceeds cash {to_credits(self.s['cash'])}")
        held = self.s["cargo"].get(cid, {"qty": 0, "avg": "0"})
        avg = (held["qty"] * _frac(held["avg"]) + cost) / (held["qty"] + q)
        self.s["cash"] -= cost
        mk["available"] -= q
        self.s["cargo"][cid] = {"qty": held["qty"] + q, "avg": str(avg)}
        self._observe_country(self.s["country"])
        self._log("buy", commodity=cid, quantity=q, price=mk["price"], total=cost)
        return {"commodity": cid, "quantity": q, "price": to_credits(mk["price"]), "total": to_credits(cost)}

    def _a_sell(self, a):
        cid = a.get("commodity")
        q = self._qty(a)
        key, mk = self._market_here(cid)
        held = self.s["cargo"].get(cid)
        if not held or held["qty"] < q:
            raise Rejected("insufficient_cargo", f"holding {held['qty'] if held else 0} units of {cid}")
        rev = mk["price"] * q
        self.s["cash"] += rev
        mk["available"] += q
        if held["qty"] == q:
            del self.s["cargo"][cid]
        else:
            held["qty"] -= q
        self._observe_country(self.s["country"])
        self._log("sell", commodity=cid, quantity=q, price=mk["price"], total=rev)
        return {"commodity": cid, "quantity": q, "price": to_credits(mk["price"]), "total": to_credits(rev)}

    # ---- travel, accidents, insurance (GAME_SPEC §3, §7.3)
    def _premium(self):
        if not self.s["insurance"]["active"] or not self.s["cargo"]:
            return 0
        return half_up(self._cost_basis() * Fraction(dec(self.config["insurance"]["premium_rate"])))

    def _a_travel(self, a):
        dest = a.get("country")
        if dest not in rules.COUNTRY_UNLOCK_TIER:
            raise Rejected("invalid_destination", f"unknown country {dest!r}")
        if dest not in active_countries(self.tier):
            raise Rejected("country_locked", f"{rules.COUNTRY_NAMES[dest]} unlocks in tier {rules.COUNTRY_UNLOCK_TIER[dest]}")
        if dest == self.s["country"]:
            raise Rejected("already_there", "already in that country")
        if self.s["moves_left"] <= 0:
            raise Rejected("no_moves_left", f"all {MOVES_PER_DAY} moves used today")
        premium = self._premium()
        if premium > self.s["cash"]:
            raise Rejected("insufficient_cash_for_premium", f"insurance premium {to_credits(premium)} exceeds cash; cancel insurance or sell cargo")
        ins = self.config["insurance"]
        u = self.rng["transport_accidents"].random()        # exactly one draw per move, cargo or not
        accident = u < ins["accident_probability_per_move"]
        insured = self.s["insurance"]["active"]
        self.s["cash"] -= premium
        self.s["premiums_paid"] += premium
        lost, comp = {}, 0
        if accident:
            for cid in [c for c in self.content.commodity_order if c in self.s["cargo"]]:
                h = self.s["cargo"][cid]
                n = floor_dec(Decimal(h["qty"]) * dec(ins["loss_rate"]))
                if n <= 0:
                    continue
                lost[cid] = n
                if insured:
                    comp += half_up(n * _frac(h["avg"]) * Fraction(dec(ins["compensation_rate"])))
                h["qty"] -= n
                if h["qty"] == 0:
                    del self.s["cargo"][cid]
            self.s["cash"] += comp
            self.s["compensation_received"] += comp
        origin = self.s["country"]
        self.s["country"] = dest
        self.s["moves_left"] -= 1
        self._observe_country(dest)
        self._log("travel", origin=origin, destination=dest, premium=premium, accident=accident, lost=lost, compensation=comp)
        return {"from": origin, "to": dest, "moves_left": self.s["moves_left"], "premium": to_credits(premium),
                "accident": accident, "lost": lost, "compensation": to_credits(comp)}

    def _a_set_insurance(self, a):
        v = a.get("active")
        if not isinstance(v, bool):
            raise Rejected("invalid_parameter", "active must be true or false")
        self.s["insurance"]["active"] = v
        self._log("set_insurance", active=v)
        return {"active": v}

    # ---- bank (GAME_SPEC §7.2)
    def _a_take_loan(self, a):
        amt = self._amount(a)
        if not self._bank_here():
            raise Rejected("bank_unavailable", "no bank in this country")
        limit = from_credits(self.config["bank"]["loan_limit"])
        if self.debt_total() + amt > limit:
            raise Rejected("loan_limit_exceeded", f"total debt would exceed the limit of {to_credits(limit)}")
        self.s["cash"] += amt
        self.s["debt_principal"] += amt
        self._log("take_loan", amount=amt)
        return {"amount": to_credits(amt), "debt_total": to_credits(self.debt_total())}

    def _a_repay_loan(self, a):
        amt = self._amount(a)
        if not self._bank_here():
            raise Rejected("bank_unavailable", "no bank in this country")
        if self.debt_total() == 0:
            raise Rejected("nothing_to_repay", "no outstanding debt")
        if amt > self.debt_total():
            raise Rejected("repay_exceeds_debt", f"debt is {to_credits(self.debt_total())}")
        if amt > self.s["cash"]:
            raise Rejected("insufficient_cash", "not enough cash")
        if amt < from_credits(self.config["bank"]["min_repayment"]) and amt != self.debt_total():
            raise Rejected("invalid_parameter", f"minimum repayment is {self.config['bank']['min_repayment']}")
        to_int = min(amt, self.s["debt_interest"])
        self.s["debt_interest"] -= to_int
        self.s["debt_principal"] -= amt - to_int
        self.s["cash"] -= amt
        self._log("repay_loan", amount=amt, interest_part=to_int)
        return {"amount": to_credits(amt), "debt_total": to_credits(self.debt_total())}

    # ---- ship (GAME_SPEC §7.1)
    def _a_upgrade_ship(self, a):
        tiers = self.config["ship"]["tiers"]
        t = self._tier_param(a, len(tiers))
        if t <= self.s["ship"]["tier"]:
            raise Rejected("not_an_upgrade", "ships can only be upgraded to a higher tier (no downgrades, no sale)")
        new = self._ship_tier(t)
        trade_in = self.ship_value() if self.config["ship"]["upgrade_trade_in"] == "depreciated_value" else 0
        cost = max(0, new["upgrade_cost"] - trade_in)
        if cost > self.s["cash"]:
            raise Rejected("insufficient_cash", f"upgrade costs {to_credits(cost)}")
        self.s["cash"] -= cost
        old = self.s["ship"]["tier"]
        self.s["ship"] = {"tier": t, "acquired_day": self.s["day"], "base_value": new["base_value"]}
        self._log("upgrade_ship", from_tier=old, to_tier=t, cost=cost, trade_in=trade_in)
        return {"from_tier": old, "to_tier": t, "cost": to_credits(cost), "capacity": new["capacity"]}

    # ---- house (GAME_SPEC §8.1)
    def _house_price(self, t):
        return from_credits(self.config["house"]["tiers"][t - 1]["price"])

    def _a_buy_house(self, a):
        t = self._tier_param(a, len(self.config["house"]["tiers"]))
        if self.s["house"]:
            raise Rejected("already_owned", "a house is already owned; upgrade or sell it")
        price = self._house_price(t)
        if price > self.s["cash"]:
            raise Rejected("insufficient_cash", f"house costs {to_credits(price)}")
        self.s["cash"] -= price
        self.s["house"] = {"tier": t, "purchase_price": price, "acquired_day": self.s["day"]}
        self._log("buy_house", tier=t, price=price)
        return {"tier": t, "price": to_credits(price)}

    def _a_upgrade_house(self, a):
        t = self._tier_param(a, len(self.config["house"]["tiers"]))
        h = self.s["house"]
        if not h:
            raise Rejected("not_owned", "no house owned; buy one first")
        if t <= h["tier"]:
            raise Rejected("not_an_upgrade", "upgrade to a higher tier only")
        if self.config["house"]["upgrade_mode"] == "sell_first":
            raise Rejected("upgrade_requires_sell_first", "this configuration requires selling the current house first")
        price = self._house_price(t)
        cost = price - h["purchase_price"]
        if cost > self.s["cash"]:
            raise Rejected("insufficient_cash", f"upgrade costs {to_credits(cost)}")
        self.s["cash"] -= cost
        old = h["tier"]
        self.s["house"] = {"tier": t, "purchase_price": price, "acquired_day": self.s["day"]}
        self._log("upgrade_house", from_tier=old, to_tier=t, cost=cost)
        return {"from_tier": old, "to_tier": t, "cost": to_credits(cost)}

    def _a_sell_house(self, a):
        h = self.s["house"]
        if not h:
            raise Rejected("not_owned", "no house owned")
        lo, hi = self.config["house"]["adjustment_bounds"]
        adj = self.rng["house_resale"].uniform(lo, hi)       # committed: drawn once, revealed, never redrawn
        value = half_up(Decimal(h["purchase_price"]) * (1 + Decimal(repr(adj))))
        self.s["cash"] += value
        self.s["house"] = None
        self._log("sell_house", tier=h["tier"], purchase_price=h["purchase_price"], adjustment=adj, value=value)
        return {"tier": h["tier"], "adjustment": adj, "value": to_credits(value)}

    # ---- car (GAME_SPEC §8.2)
    def _car_price(self, t):
        return from_credits(self.config["car"]["tiers"][t - 1]["price"])

    def _a_buy_car(self, a):
        t = self._tier_param(a, len(self.config["car"]["tiers"]))
        if self.s["car"]:
            raise Rejected("already_owned", "a car is already owned; upgrade it")
        price = self._car_price(t)
        if price > self.s["cash"]:
            raise Rejected("insufficient_cash", f"car costs {to_credits(price)}")
        self.s["cash"] -= price
        self.s["car"] = {"tier": t, "price": price, "acquired_day": self.s["day"]}
        self._log("buy_car", tier=t, price=price)
        return {"tier": t, "price": to_credits(price)}

    def _a_upgrade_car(self, a):
        t = self._tier_param(a, len(self.config["car"]["tiers"]))
        car = self.s["car"]
        if not car:
            raise Rejected("not_owned", "no car owned; buy one first")
        if t <= car["tier"]:
            raise Rejected("not_an_upgrade", "upgrade to a higher tier only")
        trade_in = self.car_value() if self.config["car"]["upgrade_trade_in"] == "depreciated_value" else 0
        price = self._car_price(t)
        cost = max(0, price - trade_in)
        if cost > self.s["cash"]:
            raise Rejected("insufficient_cash", f"upgrade costs {to_credits(cost)}")
        self.s["cash"] -= cost
        old = car["tier"]
        self.s["car"] = {"tier": t, "price": price, "acquired_day": self.s["day"]}
        self._log("upgrade_car", from_tier=old, to_tier=t, cost=cost, trade_in=trade_in)
        return {"from_tier": old, "to_tier": t, "cost": to_credits(cost)}

    def _a_sell_car(self, a):
        if not self.s["car"]:
            raise Rejected("not_owned", "no car owned")
        if not self.config["car"]["can_sell"]:
            raise Rejected("sale_not_permitted", "cars cannot be sold under the current rules (OP-CAR-03 open)")
        value = self.car_value()
        self.s["cash"] += value
        tier = self.s["car"]["tier"]
        self.s["car"] = None
        self._log("sell_car", tier=tier, value=value)
        return {"tier": tier, "value": to_credits(value)}

    # ---- end of day, interest, final evaluation
    def _a_end_day(self, a):
        s = self.s
        interest = 0
        if self.debt_total() > 0:
            interest = mul_rate(self.debt_total(), self.config["bank"]["interest_rate_per_day"])
            s["debt_interest"] += interest
            s["interest_paid"] += interest
        ended = s["day"]
        self._log("end_day", interest=interest)
        if ended == DAYS:
            s["final"] = self._final_evaluation()
            s["phase"] = "finished"
            return {"ended_day": ended, "interest": to_credits(interest), "finished": True, "net_worth": s["final"]["net_worth"]}
        self._start_day(ended + 1)
        return {"ended_day": ended, "interest": to_credits(interest), "finished": False, "new_day": s["day"],
                "episode_id": s["news_schedule"][s["day"] - 1]}

    def _final_evaluation(self):
        """GAME_SPEC §9: N = C + V_cargo + V_house + V_car + V_ship - D. Computed once after Day 60 ends; stored."""
        s, ct = self.s, self.content
        lines, v_cargo = [], 0
        for cid in ct.commodity_order:
            h = s["cargo"].get(cid)
            if not h:
                continue
            prices = {c: s["markets"][market_key(c, cid)]["price"] for c in ct.registered[cid]}
            mean = Fraction(sum(prices.values()), len(prices))
            value = half_up(h["qty"] * mean)
            v_cargo += value
            lines.append({"commodity": cid, "quantity": h["qty"], "countries": list(prices), "day60_prices": {c: to_credits(p) for c, p in prices.items()},
                          "mean_price": float(mean) / 10, "value": to_credits(value)})
        house = {"held": False, "value": 0.0}
        v_house = 0
        if s["house"]:
            lo, hi = self.config["house"]["adjustment_bounds"]
            a_final = self.rng["final_house_valuation"].uniform(lo, hi)
            v_house = half_up(Decimal(s["house"]["purchase_price"]) * (1 + Decimal(repr(a_final))))
            house = {"held": True, "tier": s["house"]["tier"], "purchase_price": to_credits(s["house"]["purchase_price"]),
                     "a_final": a_final, "value": to_credits(v_house)}
        v_car = self.car_value(final=True)
        v_ship = self.ship_value(final=True)
        debt = self.debt_total()
        n = s["cash"] + v_cargo + v_house + v_car + v_ship - debt
        return {
            "net_worth": to_credits(n), "formula": "N = C + V_cargo + V_house + V_car + V_ship - D",
            "components": {"cash": to_credits(s["cash"]), "cargo": to_credits(v_cargo), "house": to_credits(v_house),
                           "car": to_credits(v_car), "ship": to_credits(v_ship), "debt": to_credits(debt)},
            "components_deci_credits": {"cash": s["cash"], "cargo": v_cargo, "house": v_house, "car": v_car, "ship": v_ship,
                                        "debt": debt, "net_worth": n},
            "cargo": lines, "house": house,
            "car": {"held": bool(s["car"]), "tier": s["car"]["tier"] if s["car"] else None, "value": to_credits(v_car)},
            "ship": {"tier": s["ship"]["tier"], "base_value": to_credits(s["ship"]["base_value"]), "value": to_credits(v_ship)},
            "debt": {"principal": to_credits(s["debt_principal"]), "interest": to_credits(s["debt_interest"]), "total": to_credits(debt)},
            "totals": {"interest_paid": to_credits(s["interest_paid"]), "premiums_paid": to_credits(s["premiums_paid"]),
                       "compensation_received": to_credits(s["compensation_received"])},
            "valuation_rule": "cargo at the unweighted mean of Day 60 local prices over all registered markets (GAME_SPEC §9.1); OP-EVAL-04 open",
            "master_seed": self.master_seed, "engine_version": ENGINE_VERSION, "content_version": self.content.content_version,
            "config_fingerprint": self.config.fingerprint, "rng": rng_record(),
        }

    def final_report(self):
        """The stored final report (identical on every call); None until Day 60 has been ended."""
        return copy.deepcopy(self.s["final"])

    # ================================================================== public observation (GAME_SPEC §3.1, §6)
    def _news_public(self, day):
        ep = self.content.episodes[self.s["news_schedule"][day - 1]]
        vis = self.config["news"]["effect_visibility"]
        out = {"day": day, "episode_id": ep["episode_id"], "headline": ep["headline"], "body": list(ep["body"]), "image": ep["image"]}
        if vis == "commodities":
            out["effects"] = [{"commodity": c} for c, _, _ in ep["effects"]]
        elif vis == "direction":
            out["effects"] = [{"commodity": c, "direction": dr} for c, _, dr in ep["effects"]]
        elif vis == "full":
            out["effects"] = [{"commodity": c, "direction": dr, "rate": r} for c, r, dr in ep["effects"]]
        return out

    def observe(self, include_log=True, include_news_history=True):
        """Everything a player can see right now, as a fresh JSON-compatible dict. Never other countries' live markets."""
        s, ct = self.s, self.content
        tier = self.tier
        here = s["country"]
        market, closed = [], []
        for cid in ct.commodity_order:
            key = market_key(here, cid)
            if key not in ct.markets:
                continue
            h = s["cargo"].get(cid)
            if key in s["markets"]:
                mk = s["markets"][key]
                market.append({"commodity": cid, "price": to_credits(mk["price"]), "available": mk["available"],
                               "held": h["qty"] if h else 0, "avg_purchase_price": round(float(_frac(h["avg"])) / 10, 4) if h else None})
            else:
                closed.append({"commodity": cid, "opens_in_tier": max(ct.markets[key]["available_from_tier"], rules.COUNTRY_UNLOCK_TIER[here])})
        cap = self.capacity()
        obs = {
            "day": s["day"], "tier": tier, "days_total": DAYS, "phase": s["phase"], "country": here,
            "moves_left": s["moves_left"], "moves_per_day": MOVES_PER_DAY,
            "active_countries": list(active_countries(tier)), "unlocked_commodities": ct.unlocked_commodities(tier),
            "news": self._news_public(s["day"]) if s["day"] else None,
            "market": market, "registered_not_open": closed,
            "player": {
                "cash": to_credits(s["cash"]),
                "debt": {"principal": to_credits(s["debt_principal"]), "interest": to_credits(s["debt_interest"]), "total": to_credits(self.debt_total())},
                "loan_headroom": to_credits(max(0, from_credits(self.config["bank"]["loan_limit"]) - self.debt_total())),
                "bank_available_here": self._bank_here(),
                "cargo": {cid: {"quantity": h["qty"], "avg_purchase_price": round(float(_frac(h["avg"])) / 10, 4)}
                          for cid, h in ((c, s["cargo"][c]) for c in ct.commodity_order if c in s["cargo"])},
                "cargo_used": self.cargo_used(), "capacity": cap, "capacity_free": cap - self.cargo_used(),
                "ship": {"tier": s["ship"]["tier"], "capacity": cap, "value": to_credits(self.ship_value())},
                "insurance": {"active": s["insurance"]["active"], "premium_next_move": to_credits(self._premium())},
                "house": {"tier": s["house"]["tier"], "purchase_price": to_credits(s["house"]["purchase_price"])} if s["house"] else None,
                "car": {"tier": s["car"]["tier"], "value": to_credits(self.car_value())} if s["car"] else None,
            },
        }
        if include_news_history:
            obs["news_history"] = [self._news_public(d) for d in range(1, s["day"] + 1)]
        if include_log:
            obs["observation_log"] = self.observation_log()
        if s["final"]:
            obs["final_report"] = self.final_report()
        return obs

    def observation_log(self, commodity=None):
        """Player-visible price history: {market: [{day, price, inventory}]} for markets the player has seen (dated)."""
        out = {}
        for key, log in self.s["observations"].items():
            if commodity and not key.endswith("/" + commodity):
                continue
            out[key] = [{"day": e["day"], "price": to_credits(e["price"]), "inventory": e["inventory"]} for e in log]
        return out

    def public_info(self):
        ct = self.content
        return {
            "engine_version": ENGINE_VERSION, "content_version": ct.content_version, "days": DAYS, "moves_per_day": MOVES_PER_DAY,
            "tier_days": {str(k): list(v) for k, v in rules.TIER_DAYS.items()},
            "countries": [{"id": c, "name": v["name"], "unlock_tier": v["unlock_tier"]} for c, v in sorted(ct.countries.items())],
            "commodities": [{"id": cid, "name": ct.commodities[cid]["display_name"], "unlock_tier": ct.commodities[cid]["unlock_tier"],
                             "trading_unit": ct.commodities[cid]["trading_unit"], "category": ct.commodities[cid]["category"]}
                            for cid in ct.commodity_order],
            "registered_markets": [{"country": ct.markets[k]["country"], "commodity": ct.markets[k]["commodity"],
                                    "available_from_tier": ct.markets[k]["available_from_tier"]} for k in ct.market_order],
            "rules": self.config.public_rules(),
            "rng": rng_record(),
        }

    # ================================================================== valid actions
    def valid_actions(self):
        """Structured list of actions that would succeed now, with parameter bounds."""
        s = self.s
        if s["phase"] != "playing":
            return []
        out = []
        here = s["country"]
        free = self.capacity() - self.cargo_used()
        for cid in self.content.commodity_order:
            key = market_key(here, cid)
            mk = s["markets"].get(key)
            if not mk:
                continue
            mx = min(mk["available"], free, s["cash"] // mk["price"])
            if mx > 0:
                out.append({"type": "buy", "commodity": cid, "min_quantity": 1, "max_quantity": mx, "price": to_credits(mk["price"])})
            h = s["cargo"].get(cid)
            if h:
                out.append({"type": "sell", "commodity": cid, "min_quantity": 1, "max_quantity": h["qty"], "price": to_credits(mk["price"])})
        if s["moves_left"] > 0 and self._premium() <= s["cash"]:
            for c in active_countries(self.tier):
                if c != here:
                    out.append({"type": "travel", "country": c})
        out.append({"type": "set_insurance", "active": not s["insurance"]["active"]})
        if self._bank_here():
            head = from_credits(self.config["bank"]["loan_limit"]) - self.debt_total()
            if head > 0:
                out.append({"type": "take_loan", "min_amount": 0.1, "max_amount": to_credits(head)})
            mr = min(self.debt_total(), s["cash"])
            if mr > 0:
                out.append({"type": "repay_loan", "min_amount": min(self.config["bank"]["min_repayment"], to_credits(mr)), "max_amount": to_credits(mr)})
        for t in range(s["ship"]["tier"] + 1, len(self.config["ship"]["tiers"]) + 1):
            trade_in = self.ship_value() if self.config["ship"]["upgrade_trade_in"] == "depreciated_value" else 0
            cost = max(0, self._ship_tier(t)["upgrade_cost"] - trade_in)
            if cost <= s["cash"]:
                out.append({"type": "upgrade_ship", "tier": t, "cost": to_credits(cost)})
        ht = len(self.config["house"]["tiers"])
        if not s["house"]:
            out += [{"type": "buy_house", "tier": t, "cost": to_credits(self._house_price(t))} for t in range(1, ht + 1) if self._house_price(t) <= s["cash"]]
        else:
            out.append({"type": "sell_house"})
            if self.config["house"]["upgrade_mode"] != "sell_first":
                for t in range(s["house"]["tier"] + 1, ht + 1):
                    cost = self._house_price(t) - s["house"]["purchase_price"]
                    if cost <= s["cash"]:
                        out.append({"type": "upgrade_house", "tier": t, "cost": to_credits(cost)})
        ctiers = len(self.config["car"]["tiers"])
        if not s["car"]:
            out += [{"type": "buy_car", "tier": t, "cost": to_credits(self._car_price(t))} for t in range(1, ctiers + 1) if self._car_price(t) <= s["cash"]]
        else:
            trade_in = self.car_value() if self.config["car"]["upgrade_trade_in"] == "depreciated_value" else 0
            for t in range(s["car"]["tier"] + 1, ctiers + 1):
                cost = max(0, self._car_price(t) - trade_in)
                if cost <= s["cash"]:
                    out.append({"type": "upgrade_car", "tier": t, "cost": to_credits(cost)})
            if self.config["car"]["can_sell"]:
                out.append({"type": "sell_car"})
        out.append({"type": "end_day"})
        return out

    # ================================================================== persistence (GAME_SPEC §11)
    def to_dict(self):
        if self._busy:
            raise SaveError("cannot save during an action")
        return {
            "format": SAVE_FORMAT, "format_version": SAVE_FORMAT_VERSION, "engine_version": ENGINE_VERSION,
            "content_version": self.content.content_version, "content_fingerprint": self.content.fingerprint,
            "config": copy.deepcopy(self.config.data), "config_fingerprint": self.config.fingerprint,
            "master_seed": self.master_seed,
            "rng": {**rng_record(), "streams": self.rng.get_state()},
            "state": copy.deepcopy(self.s),
        }

    @classmethod
    def from_dict(cls, d, content_dir=None, verify_manifest=True):
        if not isinstance(d, dict) or d.get("format") != SAVE_FORMAT:
            raise SaveError("not an Industrial Merchant save")
        if d.get("format_version") != SAVE_FORMAT_VERSION:
            raise SaveError(f"unsupported save format version {d.get('format_version')} (this engine reads {SAVE_FORMAT_VERSION})")
        rec = rng_record()
        if d["rng"].get("version") != rec["version"] or d["rng"].get("implementation") != rec["implementation"]:
            raise SaveError("save was written with a different RNG implementation/version")
        Config.validate(d["config"])
        cfg = Config(d["config"], {"restored_from_save": True})
        if cfg.fingerprint != d["config_fingerprint"]:
            raise SaveError("save configuration fingerprint mismatch (corrupted save)")
        content = Content.load(cfg, content_dir=content_dir, verify_manifest=verify_manifest)
        if content.fingerprint != d["content_fingerprint"]:
            raise SaveError("the content dataset differs from the one this save was made with")
        return cls(None, cfg, content, _restore={"master_seed": d["master_seed"], "rng": d["rng"], "state": copy.deepcopy(d["state"])})

    def snapshot(self):
        """Cheap in-memory copy of the full game (privileged use: tree search, tests). Shares config and content."""
        g = Game.__new__(Game)
        g.config, g.content, g._busy, g._hooks, g._prices_rule = self.config, self.content, False, [], self._prices_rule
        g.master_seed = self.master_seed
        g.rng = Streams(states=self.rng.get_state())
        g.s = copy.deepcopy(self.s)
        return g
