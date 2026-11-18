"""Tunable numeric configuration (kept separate from structural rules in rules.py).

The resolved configuration is built from:
  1. data/economy/initial_parameters.json  - economic model parameters (part of the content dataset)
  2. config/game_config.json               - game-system parameters (ship, bank, insurance, house, car, start, saves)
  3. optional overrides (dict or JSON file) - Balance Lab experiments; deep-merged, lists replaced wholesale

The merged result is validated against config/engine_config.schema.json. Overrides never modify files on disk.
Unknown keys are rejected (no silent repair). ``content_overrides`` can retune numeric content values
(base prices, per-market base_k/base_stock, per-episode effect rates, supply-chain weights) but not structure.
"""
import copy, hashlib, json
from pathlib import Path

from . import rules, schema

ROOT = Path(__file__).resolve().parents[1]


class ConfigError(ValueError):
    pass


def _economy_from_initial_parameters(ip):
    pm, mc, inv, sc, nw = ip["price_model"], ip["market_coefficient"], ip["inventory"], ip["supply_chain"], ip["news"]
    return {
        "random_drift": copy.deepcopy(pm["random_drift_r"]),
        "price_bounds": copy.deepcopy(pm["price_bounds_multiplier"]),
        "sanity_threshold": pm["single_day_change_sanity_threshold"],
        "k_variation": copy.deepcopy(mc["daily_variation"]),
        "inventory_u": copy.deepcopy(inv["u_distribution"]),
        "supply_chain": {"weight_range": list(sc["weight_range"]), "max_outgoing_edges": sc["max_outgoing_edges"],
                         "propagation_steps": sc["propagation_steps"]},
        "news": {"direct_rate_range_by_tier": copy.deepcopy(nw["direct_rate_range_by_tier"]),
                 "min_effects_per_direction_by_tier": copy.deepcopy(nw["min_effects_per_direction_by_tier"])},
    }


def deep_merge(base, over, path="$"):
    if not isinstance(over, dict):
        raise ConfigError(f"{path}: override must be an object")
    out = copy.deepcopy(base)
    for k, v in over.items():
        if isinstance(v, dict) and isinstance(out.get(k), dict) and k != "content_overrides":
            out[k] = deep_merge(out[k], v, f"{path}.{k}")
        else:
            out[k] = copy.deepcopy(v)
    return out


def _strip_meta(d):
    return {k: (_strip_meta(v) if isinstance(v, dict) else v) for k, v in d.items() if k not in ("status", "config_version")}


def fingerprint(obj):
    return hashlib.sha256(json.dumps(obj, sort_keys=True, separators=(",", ":")).encode()).hexdigest()


class Config:
    """Resolved, validated, read-only-by-convention engine configuration."""

    def __init__(self, data, sources):
        self.data = data
        self.sources = sources
        self.fingerprint = fingerprint(data)

    def __getitem__(self, k):
        return self.data[k]

    @classmethod
    def load(cls, overrides=None, content_dir=None, game_config_path=None):
        content_dir = Path(content_dir) if content_dir else ROOT / "data"
        gpath = Path(game_config_path) if game_config_path else ROOT / "config/game_config.json"
        try:
            ip = json.loads((content_dir / "economy/initial_parameters.json").read_text())
            gc = json.loads(gpath.read_text())
        except (OSError, json.JSONDecodeError) as e:
            raise ConfigError(f"cannot read configuration: {e}") from e
        try:
            economy = _economy_from_initial_parameters(ip)
        except KeyError as e:
            raise ConfigError(f"initial_parameters.json is missing {e}") from e
        base = {"economy": economy, **_strip_meta(gc), "content_overrides": {}}
        sources = {"initial_parameters": str(content_dir / "economy/initial_parameters.json"), "game_config": str(gpath),
                   "overrides": None}
        if overrides is not None:
            if isinstance(overrides, (str, Path)):
                sources["overrides"] = str(overrides)
                try:
                    overrides = json.loads(Path(overrides).read_text())
                except (OSError, json.JSONDecodeError) as e:
                    raise ConfigError(f"cannot read overrides: {e}") from e
            else:
                sources["overrides"] = "inline"
            base = deep_merge(base, overrides)
        cls.validate(base)
        return cls(base, sources)

    @staticmethod
    def validate(d):
        sch = json.loads((ROOT / "config/engine_config.schema.json").read_text())
        errs = schema.errors(d, sch)
        e = d.get("economy", {})
        def pair(path, v):
            if isinstance(v, list) and len(v) == 2 and all(isinstance(x, (int, float)) for x in v) and v[0] > v[1]:
                errs.append(f"{path}: lower bound above upper bound")
        if not errs:
            pair("economy.random_drift.bounds", e["random_drift"]["bounds"])
            pair("economy.inventory_u.bounds", e["inventory_u"]["bounds"])
            pair("economy.supply_chain.weight_range", e["supply_chain"]["weight_range"])
            for t, v in e["news"]["direct_rate_range_by_tier"].items():
                pair(f"economy.news.direct_rate_range_by_tier.{t}", v)
            pair("house.adjustment_bounds", d["house"]["adjustment_bounds"])
            if e["price_bounds"]["L"] >= e["price_bounds"]["U"]:
                errs.append("economy.price_bounds: L must be below U")
            for name in ("ship", "house", "car"):
                tiers = [x["tier"] for x in d[name]["tiers"]]
                if tiers != list(range(1, len(tiers) + 1)):
                    errs.append(f"{name}.tiers: tiers must be 1..n in order")
            caps = [x["capacity"] for x in d["ship"]["tiers"]]
            if any(b <= a for a, b in zip(caps, caps[1:])):
                errs.append("ship.tiers: capacity must increase with tier (upgrades raise capacity, GAME_SPEC §7.1)")
            if d["start"]["ship_tier"] > len(d["ship"]["tiers"]):
                errs.append("start.ship_tier: no such ship tier")
            for name, money in (("start.cash", d["start"]["cash"]), ("bank.loan_limit", d["bank"]["loan_limit"])):
                if round(money * 10) != money * 10:
                    errs.append(f"{name}: must be a multiple of 0.1")
        if errs:
            raise ConfigError("invalid configuration:\n  " + "\n  ".join(errs[:20]))

    def public_rules(self):
        """Game-system parameters a player can read in the rules screen (no hidden economy noise settings)."""
        d = self.data
        rules_ = {k: {kk: vv for kk, vv in d[k].items() if kk != "open_parameter_refs"} for k in ("start", "ship", "bank", "insurance", "house", "car")}
        rules_["start"]["country"] = rules.START_COUNTRY
        rules_["structural"] = {
            "news": "headline and body only; no effect data (OP-GAME-09)",
            "ship_upgrade": "credit = depreciated value of the current ship, never paid out; no sale, no downgrade (OP-SHIP-05)",
            "bank": "every active country; daily compound interest at each day end; partial and full repayment, interest first",
            "insurance": "premium_rate x cargo cost basis per move while active; compensation = lost units x average purchase price x compensation_rate",
            "house": "one house; replace by selling (resale value revealed after commit) then buying",
            "car": "cannot be sold; final value is depreciated value",
            "saves": "one slot per run, autosaved after every successful action"}
        return copy.deepcopy(rules_)
