"""Validated loading of the approved content dataset (data/).

Everything is checked at initialization and invalid or incompatible content raises ContentError.
Nothing is repaired, dropped or substituted (GAME_SPEC §2.2, ECONOMIC_ALGORITHM §7, OP-GAME-02).
Numeric content overrides from the configuration (Balance Lab) are applied in memory before validation;
files on disk are never modified.
"""
import hashlib, json, re
from pathlib import Path

from . import rules, schema
from .rules import TIER_DAYS, EFFECTS_PER_EPISODE, COUNTRY_UNLOCK_TIER, COUNTRY_NAMES

ROOT = Path(__file__).resolve().parents[1]
DATA_FILES = {
    "commodities": "economy/commodities.json",
    "countries": "economy/countries.json",
    "markets": "economy/country_markets.json",
    "supply_chain": "economy/supply_chain.json",
    "initial_parameters": "economy/initial_parameters.json",
    "episodes": "news/episodes.jsonl",
}
SCHEMAS = {"commodities": "commodities.schema.json", "countries": "countries.schema.json",
           "markets": "country_markets.schema.json", "supply_chain": "supply_chain.schema.json"}


class ContentError(ValueError):
    pass


class Content:
    """Immutable-by-convention view of the validated dataset used by the engine."""

    def __init__(self):
        self.commodities = {}      # cid -> {display_name, base_price, unlock_tier, trading_unit, category}
        self.commodity_order = []  # stable order (as in commodities.json)
        self.countries = {}        # country id -> {name, unlock_tier}
        self.markets = {}          # "A/lithium" -> {country, commodity, base_k, base_stock, available_from_tier, role}
        self.market_order = []     # stable order: by country, then commodity order
        self.registered = {}       # cid -> [country ids] = T(i)
        self.weights = {}          # target -> [(source, w)]   W[target, source]
        self.episodes = {}         # episode_id -> runtime fields
        self.episodes_by_tier = {}
        self.content_version = None
        self.fingerprint = None
        self.manifest_checked = False

    # ------------------------------------------------------------------ loading
    @classmethod
    def load(cls, config, content_dir=None, verify_manifest=True):
        d = Path(content_dir) if content_dir else ROOT / "data"
        raw = {}
        try:
            for k, p in DATA_FILES.items():
                txt = (d / p).read_text()
                raw[k] = [json.loads(l) for l in txt.splitlines() if l.strip()] if p.endswith(".jsonl") else json.loads(txt)
        except (OSError, json.JSONDecodeError) as e:
            raise ContentError(f"cannot read content data: {e}") from e
        c = cls()
        errs = []
        for k, sname in SCHEMAS.items():
            sch = json.loads((d / "schemas" / sname).read_text())
            errs += [f"{DATA_FILES[k]}: {e}" for e in schema.errors(raw[k], sch)]
        esch = json.loads((d / "schemas/episode.schema.json").read_text())
        for ep in raw["episodes"]:
            errs += [f"episodes.jsonl {ep.get('episode_id', '?')}: {e}" for e in schema.errors(ep, esch)]
        if errs:
            raise ContentError("content failed schema validation:\n  " + "\n  ".join(errs[:20]))
        c.content_version, c.manifest_checked = cls._manifest(d, verify_manifest)
        h = hashlib.sha256()
        for k in sorted(DATA_FILES):
            h.update(DATA_FILES[k].encode() + b"\0" + (d / DATA_FILES[k]).read_bytes() + b"\0")
        c._build(raw, config)
        ov = config["content_overrides"]
        h.update(json.dumps(ov, sort_keys=True).encode())
        c.fingerprint = h.hexdigest()
        c._validate(config)
        return c

    @staticmethod
    def _manifest(d, verify):
        mp = d / "manifests/content_manifest.json"
        if not mp.exists():
            if verify:
                raise ContentError("data/manifests/content_manifest.json missing; cannot verify the dataset")
            return None, False
        man = json.loads(mp.read_text())
        if verify:
            listed = {f["path"]: f["sha256"] for f in man["files"]}
            needed = ["data/" + p for p in DATA_FILES.values()]
            missing = [p for p in needed if p not in listed]
            if missing:
                raise ContentError("content_manifest.json does not cover: " + ", ".join(missing))
            bad = [p for p in needed if hashlib.sha256((d / p[5:]).read_bytes()).hexdigest() != listed[p]]
            if bad:
                raise ContentError("content files do not match content_manifest.json (incompatible or modified dataset): " + ", ".join(bad))
        return man.get("content_version"), verify

    def _build(self, raw, config):
        ov = config["content_overrides"]
        errs = []
        for x in raw["commodities"]["commodities"]:
            cid = x["commodity_id"]
            if cid in self.commodities:
                errs.append(f"duplicate commodity {cid}")
            self.commodities[cid] = {"display_name": x["display_name"], "base_price": float(x["estimated_base_price"]),
                                     "unlock_tier": x["unlock_tier"], "trading_unit": x["trading_unit"], "category": x["category"]}
            self.commodity_order.append(cid)
        for cid, v in ov.get("commodity_base_price", {}).items():
            if cid not in self.commodities:
                errs.append(f"content_overrides.commodity_base_price: unknown commodity {cid}")
            else:
                self.commodities[cid]["base_price"] = float(v)
        for x in raw["countries"]["countries"]:
            self.countries[x["country_id"]] = {"name": x["name"], "unlock_tier": x["unlock_tier"], "sells": sorted(x["sells"])}
        corder = {cid: i for i, cid in enumerate(self.commodity_order)}
        for x in sorted(raw["markets"]["markets"], key=lambda m: (m["country_id"], corder.get(m["commodity_id"], 999))):
            k = rules.market_key(x["country_id"], x["commodity_id"])
            if k in self.markets:
                errs.append(f"duplicate market {k}")
            self.markets[k] = {"country": x["country_id"], "commodity": x["commodity_id"], "base_k": float(x["base_k"]),
                               "base_stock": int(x["base_stock"]), "available_from_tier": x["available_from_tier"], "role": x["role"]}
            self.market_order.append(k)
        for k, v in ov.get("market", {}).items():
            if k not in self.markets:
                errs.append(f"content_overrides.market: unknown market {k} (structure cannot be changed by overrides)")
            else:
                self.markets[k].update({kk: (float(vv) if kk == "base_k" else vv) for kk, vv in v.items()})
        for k in self.market_order:
            self.registered.setdefault(self.markets[k]["commodity"], []).append(self.markets[k]["country"])
        edges = {}
        for e in raw["supply_chain"]["edges"]:
            key = f"{e['source_commodity_id']}>{e['target_commodity_id']}"
            if key in edges:
                errs.append(f"duplicate supply-chain edge {key}")
            edges[key] = float(e["signed_weight"])
        for key, w in ov.get("edge_weight", {}).items():
            if key not in edges:
                errs.append(f"content_overrides.edge_weight: unknown edge {key} (edges cannot be added by overrides)")
            else:
                edges[key] = float(w)
        self.edges = edges
        for key in sorted(edges, key=lambda s: (corder.get(s.split(">")[1], 999), corder.get(s.split(">")[0], 999))):
            src, tgt = key.split(">")
            self.weights.setdefault(tgt, []).append((src, edges[key]))
        for ep in raw["episodes"]:
            eid = ep["episode_id"]
            if eid in self.episodes:
                errs.append(f"duplicate episode {eid}")
            self.episodes[eid] = {"episode_id": eid, "tier": ep["tier"], "headline": ep["fictional_headline"],
                                  "body": list(ep["fictional_body"]), "image": ep["image_asset_filename"],
                                  "effects": [(x["commodity_id"], float(x["rate"]), x["direction"]) for x in ep["direct_effects"]]}
        for eid, rates in ov.get("effect_rate", {}).items():
            ep = self.episodes.get(eid)
            if not ep:
                errs.append(f"content_overrides.effect_rate: unknown episode {eid}")
                continue
            have = {x[0] for x in ep["effects"]}
            for cid in rates:
                if cid not in have:
                    errs.append(f"content_overrides.effect_rate: {eid} has no direct effect on {cid} (targets cannot be changed)")
            ep["effects"] = [(cid, float(rates.get(cid, r)), "up" if rates.get(cid, r) > 0 else "down") for cid, r, _ in ep["effects"]]
        for eid in sorted(self.episodes):
            self.episodes_by_tier.setdefault(self.episodes[eid]["tier"], []).append(eid)
        if errs:
            raise ContentError("invalid content:\n  " + "\n  ".join(errs[:20]))

    # ------------------------------------------------------------------ validation
    def _validate(self, config):
        econ = config["economy"]
        errs = []
        if len(self.commodities) != rules.COMMODITY_COUNT:
            errs.append(f"expected {rules.COMMODITY_COUNT} commodities, found {len(self.commodities)}")
        if {k: v["unlock_tier"] for k, v in self.countries.items()} != COUNTRY_UNLOCK_TIER:
            errs.append("countries and unlock tiers must be exactly A-C tier 1, D tier 2, E tier 3, F tier 4")
        if {k: v["name"] for k, v in self.countries.items()} != COUNTRY_NAMES:
            errs.append("country names differ from the confirmed list (OP-DATA-07)")
        for k in self.market_order:
            m = self.markets[k]
            if m["commodity"] not in self.commodities:
                errs.append(f"market {k}: unknown commodity")
            if m["country"] not in self.countries:
                errs.append(f"market {k}: unknown country")
                continue
            if m["commodity"] not in self.countries[m["country"]]["sells"]:
                errs.append(f"market {k}: commodity not registered in the country's sell list")
            if not 1 <= m["available_from_tier"] <= 4 or m["available_from_tier"] < COUNTRY_UNLOCK_TIER[m["country"]]:
                errs.append(f"market {k}: available_from_tier {m['available_from_tier']} before its country unlocks")
            if m["base_k"] <= 0 or m["base_stock"] < 0:
                errs.append(f"market {k}: base_k must be > 0 and base_stock >= 0")
        for cty, v in self.countries.items():
            have = sorted(self.markets[k]["commodity"] for k in self.market_order if self.markets[k]["country"] == cty)
            if have != v["sells"]:
                errs.append(f"country {cty}: sell list and registered markets differ")
        for cid, com in self.commodities.items():
            if com["base_price"] <= 0:
                errs.append(f"{cid}: base price must be positive")
            if not self.registered.get(cid):
                errs.append(f"{cid}: traded in no country")
                continue
            first = next((t for t in (1, 2, 3, 4) if self.open_count(cid, t) >= rules.MIN_OPEN_MARKETS_TO_UNLOCK), None)
            if first != com["unlock_tier"]:
                errs.append(f"{cid}: unlock_tier {com['unlock_tier']} but first tier with >=2 open markets is {first}")
            elif first > 1 and self.open_count(cid, first - 1) > 0:
                errs.append(f"{cid}: a market opens in tier {first - 1}, before the commodity unlocks (GAME_SPEC §2.1)")
            if self.open_count(cid, 4) != len(self.registered[cid]):
                errs.append(f"{cid}: not every registered market is open on Day 60")
        lo, hi = econ["supply_chain"]["weight_range"]
        outgoing = {}
        for key, w in self.edges.items():
            src, tgt = key.split(">")
            if src not in self.commodities or tgt not in self.commodities:
                errs.append(f"edge {key}: unknown commodity")
            if src == tgt:
                errs.append(f"edge {key}: W[i,i] must be 0")
            if not lo <= w <= hi:
                errs.append(f"edge {key}: weight {w} outside configured range [{lo}, {hi}]")
            outgoing[src] = outgoing.get(src, 0) + 1
        for src, n in outgoing.items():
            if n > econ["supply_chain"]["max_outgoing_edges"]:
                errs.append(f"{src}: {n} outgoing edges > max_outgoing_edges")
        for t, (a, b) in TIER_DAYS.items():
            if len(self.episodes_by_tier.get(t, [])) != b - a + 1:
                errs.append(f"tier {t}: {len(self.episodes_by_tier.get(t, []))} episodes, band needs {b - a + 1}")
        adjectives = {"A": "Arvenian", "B": "Belvarian", "C": "Corvantian", "D": "Dalmoran", "E": "Estovian", "F": "Feronican"}
        name_re = {c: re.compile(r"\b(" + re.escape(n) + "|" + adjectives[c] + r")\b") for c, n in COUNTRY_NAMES.items()}
        rlo, rhi = econ["random_drift"]["bounds"]
        rmax = max(abs(rlo), abs(rhi))
        sanity = econ["sanity_threshold"]
        for eid in sorted(self.episodes):
            ep = self.episodes[eid]
            t = ep["tier"]
            if t not in EFFECTS_PER_EPISODE:
                errs.append(f"{eid}: invalid tier {t}")
                continue
            cids = [x[0] for x in ep["effects"]]
            if len(cids) != EFFECTS_PER_EPISODE[t] or len(set(cids)) != len(cids):
                errs.append(f"{eid}: needs exactly {EFFECTS_PER_EPISODE[t]} distinct direct effects")
            rmin, rmx = econ["news"]["direct_rate_range_by_tier"][str(t)]
            ups = sum(1 for _, r, _ in ep["effects"] if r > 0)
            need = econ["news"]["min_effects_per_direction_by_tier"][str(t)]
            if ups < need["up"] or len(cids) - ups < need["down"]:
                errs.append(f"{eid}: directional mix below the configured minimum")
            for cid, r, dirn in ep["effects"]:
                if cid not in self.commodities:
                    errs.append(f"{eid}: effect on unknown commodity {cid}")
                    continue
                if self.commodities[cid]["unlock_tier"] > t:
                    errs.append(f"{eid}: targets {cid}, locked until tier {self.commodities[cid]['unlock_tier']} (OP-GAME-01)")
                if not rmin <= abs(r) <= rmx or r == 0:
                    errs.append(f"{eid}: rate {r} for {cid} outside tier range [{rmin}, {rmx}]")
                if dirn != ("up" if r > 0 else "down"):
                    errs.append(f"{eid}: direction of {cid} does not match the sign of its rate")
            text = ep["headline"] + " " + " ".join(ep["body"])
            for cty, rx in name_re.items():
                if COUNTRY_UNLOCK_TIER[cty] > t and rx.search(text):
                    errs.append(f"{eid}: names {COUNTRY_NAMES[cty]}, not active in tier {t} (OP-GAME-01)")
            if ep["image"] != eid + ".png":
                errs.append(f"{eid}: image file name must be {eid}.png")
            d = dict((cid, r) for cid, r, _ in ep["effects"])
            for cid in self.commodity_order:
                move = d.get(cid, 0.0) + sum(w * d.get(src, 0.0) for src, w in self.weights.get(cid, []))
                if 1 + move - rmax <= 0:
                    errs.append(f"{eid}: multiplier 1+d+s+r can be <= 0 for {cid}")
                if abs(move) + rmax > sanity:
                    errs.append(f"{eid}: worst single-day change for {cid} ({abs(move) + rmax:.3f}) exceeds sanity threshold {sanity}")
        if errs:
            raise ContentError("content rejected:\n  " + "\n  ".join(errs[:25]) + (f"\n  (+{len(errs) - 25} more)" if len(errs) > 25 else ""))

    # ------------------------------------------------------------------ queries
    def open_count(self, cid, tier):
        return sum(1 for c in self.registered.get(cid, []) if self.market_open(rules.market_key(c, cid), tier))

    def market_open(self, key, tier):
        m = self.markets[key]
        return COUNTRY_UNLOCK_TIER[m["country"]] <= tier and m["available_from_tier"] <= tier

    def unlocked_commodities(self, tier):
        return [cid for cid in self.commodity_order if self.commodities[cid]["unlock_tier"] <= tier]
