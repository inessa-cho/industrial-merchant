#!/usr/bin/env python3
"""Validate all Industrial Merchant content data (corpus, economy, news) against the schemas
and the cross-file rules of the content spec. Writes reports/validation_results.json and exits
non-zero on any failure.

Usage: python3 scripts/validate/validate_data.py
"""
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
D = ROOT / "data"
results = []


def check(name, ok, detail=""):
    results.append({"check": name, "passed": bool(ok), "detail": detail})
    return ok


# ---------- minimal JSON Schema subset (draft 2020-12 keywords used in data/schemas) ----------
def schema_errors(inst, sch, path="$"):
    errs = []
    t = sch.get("type")
    types = t if isinstance(t, list) else ([t] if t else [])
    py = {"object": dict, "array": list, "string": str, "integer": int, "number": (int, float), "boolean": bool, "null": type(None)}
    if types and not any(isinstance(inst, py[x]) and not (x in ("integer", "number") and isinstance(inst, bool)) for x in types):
        return [f"{path}: expected {types}, got {type(inst).__name__}"]
    if "enum" in sch and inst not in sch["enum"]:
        errs.append(f"{path}: {inst!r} not in {sch['enum']}")
    if isinstance(inst, str):
        if "pattern" in sch and not re.search(sch["pattern"], inst):
            errs.append(f"{path}: {inst!r} does not match {sch['pattern']}")
        if len(inst) < sch.get("minLength", 0):
            errs.append(f"{path}: shorter than {sch['minLength']}")
        if "maxLength" in sch and len(inst) > sch["maxLength"]:
            errs.append(f"{path}: longer than {sch['maxLength']} ({len(inst)})")
    if isinstance(inst, (int, float)) and not isinstance(inst, bool):
        if "minimum" in sch and inst < sch["minimum"]:
            errs.append(f"{path}: {inst} < {sch['minimum']}")
        if "maximum" in sch and inst > sch["maximum"]:
            errs.append(f"{path}: {inst} > {sch['maximum']}")
        if "exclusiveMinimum" in sch and inst <= sch["exclusiveMinimum"]:
            errs.append(f"{path}: {inst} <= {sch['exclusiveMinimum']}")
    if isinstance(inst, list):
        if len(inst) < sch.get("minItems", 0):
            errs.append(f"{path}: fewer than {sch['minItems']} items")
        if "maxItems" in sch and len(inst) > sch["maxItems"]:
            errs.append(f"{path}: more than {sch['maxItems']} items")
        if "items" in sch:
            for i, x in enumerate(inst):
                errs += schema_errors(x, sch["items"], f"{path}[{i}]")
    if isinstance(inst, dict):
        for k in sch.get("required", []):
            if k not in inst:
                errs.append(f"{path}: missing {k}")
        if sch.get("additionalProperties") is False:
            extra = sorted(set(inst) - set(sch.get("properties", {})))
            if extra:
                errs.append(f"{path}: unexpected fields {extra}")
        for k, sub in sch.get("properties", {}).items():
            if k in inst:
                errs += schema_errors(inst[k], sub, f"{path}.{k}")
    return errs


def load_schema(n):
    return json.loads((D / "schemas" / n).read_text())


def jsonl(p):
    return [json.loads(l) for l in p.read_text().splitlines() if l.strip()]


def schema_check(label, objs, sch):
    errs = []
    for o in objs:
        errs += schema_errors(o, sch)
    check(f"schema: {label}", not errs, "; ".join(errs[:8]) + (f" (+{len(errs) - 8} more)" if len(errs) > 8 else ""))


def main():
    # ---------------- corpus ----------------
    arts = jsonl(D / "corpus/articles.jsonl")
    clus = jsonl(D / "corpus/event_clusters.jsonl")
    schema_check("articles.jsonl", arts, load_schema("article.schema.json"))
    schema_check("event_clusters.jsonl", clus, load_schema("event_cluster.schema.json"))
    art_ids = {a["article_id"] for a in arts}
    evt_ids = {c["event_cluster_id"] for c in clus}
    check("corpus: article_id unique", len(art_ids) == len(arts), f"{len(arts)} records, {len(art_ids)} unique")
    check("corpus: url unique", len({a['url'] for a in arts}) == len(arts))
    check("corpus: every article belongs to an existing cluster", all(a["event_cluster_id"] in evt_ids for a in arts))
    check("corpus: cluster membership consistent",
          all(set(c["article_ids"]) <= art_ids and c["article_count"] == len(c["article_ids"]) for c in clus))
    check("corpus: no full article text stored", all(len(a.get("short_summary", "")) < 600 and "description" not in a for a in arts))

    # ---------------- economy ----------------
    params = json.loads((D / "economy/initial_parameters.json").read_text())
    LIM = params["validation_limits"]  # numeric thresholds are baseline parameters, tunable by Balance Lab
    com_doc = json.loads((D / "economy/commodities.json").read_text())
    schema_check("commodities.json", [com_doc], load_schema("commodities.schema.json"))
    coms = com_doc["commodities"]
    cid = [c["commodity_id"] for c in coms]
    check("commodity IDs unique", len(cid) == len(set(cid)), f"{len(cid)} commodities")
    C = {c["commodity_id"]: c for c in coms}
    check("commodity prices positive", all(c["estimated_base_price"] > 0 for c in coms))
    check("commodity base stock non-negative", all(c["estimated_base_stock"] >= 0 for c in coms))
    check("trading unit present", all(c["trading_unit"].strip() for c in coms))
    check("commodity supporting sources exist",
          all(s in art_ids or s in evt_ids for c in coms for s in c["supporting_source_ids"]),
          ", ".join(f"{c['commodity_id']}:{s}" for c in coms for s in c["supporting_source_ids"] if s not in art_ids and s not in evt_ids)[:300])

    ctry_doc = json.loads((D / "economy/countries.json").read_text())
    schema_check("countries.json", [ctry_doc], load_schema("countries.schema.json"))
    ctrs = ctry_doc["countries"]
    check("country IDs are exactly A-F", sorted(c["country_id"] for c in ctrs) == list("ABCDEF"))
    expected_unlock = {"A": (1, 1), "B": (1, 1), "C": (1, 1), "D": (31, 2), "E": (41, 3), "F": (51, 4)}
    check("country unlock schedule matches spec",
          all((c["unlock_day"], c["unlock_tier"]) == expected_unlock[c["country_id"]] for c in ctrs))
    bad_refs = [f"{c['country_id']}:{x}" for c in ctrs for k in ("sells", "exports", "imports") for x in c[k] if x not in C]
    check("country commodity references valid", not bad_refs, ", ".join(bad_refs))
    check("countries do not all sell the same list", len({tuple(sorted(c["sells"])) for c in ctrs}) == 6)

    mk_doc = json.loads((D / "economy/country_markets.json").read_text())
    schema_check("country_markets.json", [mk_doc], load_schema("country_markets.schema.json"))
    mk = mk_doc["markets"]
    bad_mk = [f"{m['country_id']}:{m['commodity_id']}" for m in mk if m["commodity_id"] not in C]
    check("market commodity references valid", not bad_mk, ", ".join(bad_mk))
    check("market base_k positive", all(m["base_k"] > 0 for m in mk))
    check("market base stock non-negative", all(m["base_stock"] >= 0 for m in mk))
    sells = {c["country_id"]: set(c["sells"]) for c in ctrs}
    mk_pairs = {(m["country_id"], m["commodity_id"]) for m in mk}
    check("markets match country sell lists", mk_pairs == {(k, x) for k, v in sells.items() for x in v} and len(mk_pairs) == len(mk))
    tier_of_country = {c["country_id"]: c["unlock_tier"] for c in ctrs}
    def visible(m, t):  # a market is open at tier t when its country is unlocked and its own availability tier is reached
        return tier_of_country[m["country_id"]] <= t and m.get("available_from_tier", 1) <= t
    check("market availability never precedes its country unlock",
          all(m.get("available_from_tier", 1) >= tier_of_country[m["country_id"]] for m in mk))
    unlock_errs, early = [], []
    for x, c in C.items():
        first = next((t for t in (1, 2, 3, 4) if sum(visible(m, t) for m in mk if m["commodity_id"] == x) >= 2), None)
        if first != c["unlock_tier"]:
            unlock_errs.append(f"{x}: declared {c['unlock_tier']}, first open in >=2 markets at {first}")
        early += [f"{x}@{m['country_id']}" for m in mk if m["commodity_id"] == x and visible(m, c["unlock_tier"] - 1)] if c["unlock_tier"] > 1 else []
    check("commodity unlock tier = first tier with >=2 open markets", not unlock_errs, "; ".join(unlock_errs))
    check("no commodity is open in any market before its unlock tier (no single-market dead ends)", not early, ", ".join(early))
    spread_errs = []
    for x, c in C.items():
        ks = [m["base_k"] for m in mk if m["commodity_id"] == x and visible(m, c["unlock_tier"])]
        if len(ks) < 2 or max(ks) - min(ks) < LIM["min_opening_k_spread"]:
            spread_errs.append(f"{x}: {ks}")
    check(f"each commodity has a base-K spread >= {LIM['min_opening_k_spread']} when it unlocks", not spread_errs, "; ".join(spread_errs))
    for t in (1, 2, 3, 4):
        open_t = {m["commodity_id"] for m in mk if visible(m, t)}
        cnt = collections.Counter(m["country_id"] for m in mk if visible(m, t))
        check(f"tier {t}: every active country has >= {LIM['min_open_markets_per_active_country']} open markets", all(cnt[k] >= LIM["min_open_markets_per_active_country"] for k, tt in tier_of_country.items() if tt <= t), str(dict(cnt)))
        check(f"tier {t}: tradable commodity set equals commodities with unlock_tier <= {t}",
              {x for x in open_t if sum(visible(m, t) for m in mk if m["commodity_id"] == x) >= 2} == {x for x, c in C.items() if c["unlock_tier"] <= t})

    sc_doc = json.loads((D / "economy/supply_chain.json").read_text())
    schema_check("supply_chain.json", [sc_doc], load_schema("supply_chain.schema.json"))
    edges = sc_doc["edges"]
    wmin, wmax = params["supply_chain"]["weight_range"]
    max_out = params["supply_chain"]["max_outgoing_edges"]
    max_in_abs = params["supply_chain"]["max_total_abs_incoming_weight"]
    check("supply chain references valid", all(e["source_commodity_id"] in C and e["target_commodity_id"] in C for e in edges),
          ", ".join(f"{e['source_commodity_id']}->{e['target_commodity_id']}" for e in edges if e["source_commodity_id"] not in C or e["target_commodity_id"] not in C))
    check("supply chain has no self-reference", all(e["source_commodity_id"] != e["target_commodity_id"] for e in edges))
    pairs = [(e["source_commodity_id"], e["target_commodity_id"]) for e in edges]
    dups = [p for p, n in collections.Counter(pairs).items() if n > 1]
    check("supply chain has no duplicate edges", not dups, str(dups))
    check("supply chain weights within configured range and non-zero", all(wmin <= e["signed_weight"] <= wmax and e["signed_weight"] != 0 for e in edges))
    outdeg = collections.Counter(e["source_commodity_id"] for e in edges)
    check(f"supply chain outgoing edges <= {max_out}", max(outdeg.values()) <= max_out, str(outdeg.most_common(3)))
    inabs = collections.defaultdict(float)
    for e in edges:
        inabs[e["target_commodity_id"]] += abs(e["signed_weight"])
    check(f"supply chain total |incoming weight| <= {max_in_abs}", max(inabs.values()) <= max_in_abs + 1e-9,
          str(sorted(inabs.items(), key=lambda kv: -kv[1])[:3]))
    sign_errs = [f"{e['source_commodity_id']}->{e['target_commodity_id']}" for e in edges
                 if (e["relationship_type"] == "complement_demand_drag") != (e["signed_weight"] < 0)]
    check("supply chain sign convention (negative only for complement_demand_drag)", not sign_errs, ", ".join(sign_errs))
    check("supply chain sources exist", all(s in art_ids or s in evt_ids for e in edges for s in e["supporting_source_ids"]))

    # ---------------- news ----------------
    if not (D / "news/episodes.jsonl").exists():
        check("episodes.jsonl present", False, "data/news/episodes.jsonl missing")
        return finish()
    eps = jsonl(D / "news/episodes.jsonl")
    schema_check("episodes.jsonl", eps, load_schema("episode.schema.json"))
    ids = [e["episode_id"] for e in eps]
    check("episode IDs unique", len(ids) == len(set(ids)))
    check("episode count = 60", len(eps) == 60, str(len(eps)))
    tc = collections.Counter(e["tier"] for e in eps)
    check("tier counts 30/10/10/10", [tc[t] for t in (1, 2, 3, 4)] == [30, 10, 10, 10], str(dict(tc)))
    need = {1: 3, 2: 4, 3: 5, 4: 6}
    bad_n = [e["episode_id"] for e in eps if len(e["direct_effects"]) != need[e["tier"]]]
    check("direct effect counts 3/4/5/6 per tier", not bad_n, ", ".join(bad_n))
    bad_dup = [e["episode_id"] for e in eps if len({d["commodity_id"] for d in e["direct_effects"]}) != len(e["direct_effects"])]
    check("no commodity repeated within an episode", not bad_dup, ", ".join(bad_dup))
    bad_ref = [f"{e['episode_id']}:{d['commodity_id']}" for e in eps for d in e["direct_effects"] if d["commodity_id"] not in C]
    check("episode commodity references valid", not bad_ref, ", ".join(bad_ref))
    bad_unlock = [f"{e['episode_id']}:{d['commodity_id']}" for e in eps for d in e["direct_effects"]
                  if d["commodity_id"] in C and C[d["commodity_id"]]["unlock_tier"] > e["tier"]]
    check("OP-GAME-01/02: episodes only target commodities unlocked in their tier", not bad_unlock, ", ".join(bad_unlock))
    bad_sign = [f"{e['episode_id']}:{d['commodity_id']}" for e in eps for d in e["direct_effects"]
                if (d["direction"] == "up") != (d["rate"] > 0) or d["rate"] == 0]
    check("effect direction matches rate sign", not bad_sign, ", ".join(bad_sign))
    rr = params["news"]["direct_rate_range_by_tier"]
    bad_rate = [f"{e['episode_id']}:{d['commodity_id']}={d['rate']}" for e in eps for d in e["direct_effects"]
                if not (rr[str(e["tier"])][0] <= abs(d["rate"]) <= rr[str(e["tier"])][1])]
    check("effect magnitudes within tier range", not bad_rate, ", ".join(bad_rate[:10]))
    mix = params["news"]["min_effects_per_direction_by_tier"]
    mixed = [e["episode_id"] for e in eps
             if sum(d["rate"] > 0 for d in e["direct_effects"]) < mix[str(e["tier"])]["up"]
             or sum(d["rate"] < 0 for d in e["direct_effects"]) < mix[str(e["tier"])]["down"]]
    check("episodes meet the per-tier minimum of up and down effects", not mixed, ", ".join(mixed))
    bad_date = [e["episode_id"] for e in eps for r in e["source_refs"]
                if (r["published_at"] is None) != (r["published_at_status"] == "unverified")
                or (r["published_at"] is None and "publication date unverified" not in e["source_note"] + " " + e["factual_event_summary"])]
    check("missing source dates are labelled 'unverified', never filled in", not bad_date, ", ".join(bad_date))
    check("fictional body has exactly 3 lines", all(len(e["fictional_body"]) == 3 and all("\n" not in l for l in e["fictional_body"]) for e in eps))
    check("episodes traceable to corpus events", all(e["source_event_ids"] and all(s in evt_ids for s in e["source_event_ids"]) for e in eps),
          ", ".join(e["episode_id"] for e in eps if not all(s in evt_ids for s in e["source_event_ids"])))
    evt_urls = {c["event_cluster_id"]: set(c["urls"]) for c in clus}
    check("episode source URLs belong to the cited events",
          all(set(e["source_urls"]) <= set().union(*(evt_urls[s] for s in e["source_event_ids"] if s in evt_urls)) for e in eps))
    used = collections.Counter(s for e in eps for s in e["source_event_ids"])
    check("no source event reused across episodes", all(n == 1 for n in used.values()), str([k for k, n in used.items() if n > 1]))
    W = collections.defaultdict(dict)
    for e in edges:
        W[e["target_commodity_id"]][e["source_commodity_id"]] = e["signed_weight"]
    cap = params["supply_chain"]["max_ripple_per_episode"]
    sanity = params["price_model"]["single_day_change_sanity_threshold"]
    rip_errs, tot_errs, worst = [], [], 0.0
    for e in eps:
        d = {x["commodity_id"]: x["rate"] for x in e["direct_effects"]}
        for i in C:
            sv = sum(w * d.get(j, 0.0) for j, w in W[i].items())
            worst = max(worst, abs(sv))
            if abs(sv) > cap + 1e-9:
                rip_errs.append(f"{e['episode_id']}:{i}={sv:+.3f}")
            if abs(d.get(i, 0.0) + sv) + 0.03 > sanity:
                tot_errs.append(f"{e['episode_id']}:{i}")
    check(f"supply-chain ripple per episode <= {cap} (max observed {worst:.3f})", not rip_errs, ", ".join(rip_errs[:10]))
    check(f"direct + ripple + max drift stays under sanity threshold {sanity}", not tot_errs, ", ".join(tot_errs[:10]))
    imgs = [e["image_asset_filename"] for e in eps]
    check("image filenames unique", len(imgs) == len(set(imgs)))
    check("image filename matches episode id", all(e["image_asset_filename"] == e["episode_id"] + ".png" for e in eps))
    # Midjourney prompts (ASSET_SPEC.md section 2): one per episode, shared style suffix, no text-bearing subjects.
    sys.path.insert(0, str(ROOT / "scripts/prompts"))
    from thumbnail_subjects import SUBJECTS, STYLE_SUFFIX
    check("one thumbnail subject per episode", set(SUBJECTS) == {e["episode_id"] for e in eps}, f"{len(SUBJECTS)} subjects")
    bad_p = [e["episode_id"] for e in eps if e["image_prompt_suggestion"] != f"{SUBJECTS.get(e['episode_id'])}, {STYLE_SUFFIX}"]
    check("image prompt = episode subject + shared editorial-cartoon style suffix (--ar 1:1)", not bad_p and "--ar 1:1" in STYLE_SUFFIX, ", ".join(bad_p))
    banned = re.compile(r"\b(pixel|8-bit|sign reading|labelled|labeled|caption|speech bubble|logo|SOLD OUT|DENIED)\b|\d|--", re.I)
    bad_s = [k for k, v in SUBJECTS.items() if banned.search(v)]
    check("thumbnail subjects ask for no text, numbers, logos or pixel art", not bad_s, ", ".join(bad_s))
    pj = ROOT / "prompts/midjourney/prompts.jsonl"
    prs = [json.loads(l) for l in pj.read_text().splitlines()] if pj.exists() else []
    check("prompts/midjourney/prompts.jsonl maps all 60 episodes to their file name and prompt",
          [(r["episode_id"], r["image_asset_filename"], r["midjourney_prompt"]) for r in prs] ==
          [(e["episode_id"], e["image_asset_filename"], e["image_prompt_suggestion"]) for e in eps], f"{len(prs)} rows")
    real = re.compile(r"\b(" + "|".join(["China", "Chinese", "Taiwan", "Korea", "Japan", "America", "U\\.S\\.", "Iran", "Qatar", "Congo",
                                         "Nvidia", "TSMC", "Samsung", "Micron", "Hynix", "Maersk", "Tesla", "Trump", "Xi", "Apple",
                                         "Indonesia", "Chile", "Australia", "Germany", "Saudi", "Russia", "India", "Europe"]) + r")\b")
    leaks = [e["episode_id"] for e in eps if real.search(e["fictional_headline"] + " " + " ".join(e["fictional_body"]))]
    check("fictional text names no real countries, companies or people (spot list)", not leaks, ", ".join(leaks))
    names = {c["name"]: c["unlock_tier"] for c in ctrs}
    short = {"Arvenian": "Arvenia", "Belvarian": "Belvaria", "Corvantian": "Corvantis", "Dalmoran": "Dalmora",
             "Estovian": "Estovia", "Feronican": "Feronica"}
    locked = []
    for e in eps:
        text = e["fictional_headline"] + " " + " ".join(e["fictional_body"])
        for n, t in list(names.items()) + [(k, names[v]) for k, v in short.items()]:
            if t > e["tier"] and re.search(r"\b" + re.escape(n) + r"\b", text):
                locked.append(f"{e['episode_id']}:{n}")
    check("OP-GAME-01/02: fictional text names only countries active in the episode's tier", not locked, ", ".join(locked))
    expected_names = {"A": "Arvenia", "B": "Belvaria", "C": "Corvantis", "D": "Dalmora", "E": "Estovia", "F": "Feronica"}
    bad_art = [e["episode_id"] for e in eps if re.search(r"\b[Aa] (Arvenia|Estovia)", e["fictional_headline"] + " " + " ".join(e["fictional_body"]))]
    check("article 'an' before vowel-initial country names", not bad_art, ", ".join(bad_art))
    check("country names match the confirmed list", {c["country_id"]: c["name"] for c in ctrs} == expected_names)
    retired = re.compile(r"\b(Wafervale|Kilnmark|Westhaven|Lodestone|Monsoon Straits|Gearhold)\b")
    stale = [p.relative_to(ROOT).as_posix() for p in list((D / "economy").glob("*.json")) + list((D / "news").glob("*.json*")) +
             list((D / "manifests").rglob("*.json*")) if retired.search(p.read_text())]
    check("no retired country names in economy, news or manifest data", not stale, ", ".join(stale))
    for t in (1, 2, 3, 4):
        tf = json.loads((D / f"news/tier_{t}.json").read_text())
        check(f"tier_{t}.json matches episodes.jsonl", [e["episode_id"] for e in tf["episodes"]] == [e["episode_id"] for e in eps if e["tier"] == t])
    # balance: no commodity dominates direct effects
    use = collections.Counter(d["commodity_id"] for e in eps for d in e["direct_effects"])
    total = sum(use.values())
    cap_share = params["news"]["max_share_of_direct_effects_per_commodity"]
    check(f"no commodity exceeds {cap_share:.0%} of all direct effects", max(use.values()) / total <= cap_share, str(use.most_common(3)))
    unused = [x for x in C if use[x] == 0]
    check("every commodity is directly affected by at least one episode", not unused, ", ".join(unused))

    return finish()


def finish():
    out = {"total": len(results), "passed": sum(r["passed"] for r in results), "failed": [r for r in results if not r["passed"]], "results": results}
    (ROOT / "reports").mkdir(exist_ok=True)
    (ROOT / "reports/validation_results.json").write_text(json.dumps(out, indent=1, ensure_ascii=False))
    for r in results:
        print(("PASS " if r["passed"] else "FAIL ") + r["check"] + (f"  [{r['detail']}]" if r["detail"] and not r["passed"] else ""))
    print(f"\n{out['passed']}/{out['total']} checks passed")
    return 0 if not out["failed"] else 1


if __name__ == "__main__":
    sys.exit(main())
