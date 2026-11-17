#!/usr/bin/env python3
"""Stages 2-3: normalize, classify, deduplicate and cluster collected headline metadata.

Inputs (git-ignored cache):  data/raw/rss/*.jsonl, data/raw/search/search_results.tsv, data/raw/collect_log.json
Outputs (committed):          data/corpus/articles.jsonl, data/corpus/event_clusters.jsonl,
                              data/corpus/frequency_stats.json, data/corpus/collection_manifest.json

Summaries are generated from the structured classification (template text), never copied from
article text or feed descriptions. Feed descriptions are read only to improve classification.
"""
import argparse, collections, datetime as dt, hashlib, json, re, sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import lexicon as L  # noqa: E402

ROOT = Path(__file__).resolve().parents[2]
RAW = ROOT / "data/raw"
OUT = ROOT / "data/corpus"
WINDOW_START = dt.datetime(2026, 1, 1, tzinfo=dt.timezone.utc)
WINDOW_END = dt.datetime(2026, 11, 17, 23, 59, tzinfo=dt.timezone.utc)

C = lambda p: re.compile(p, re.I)  # noqa: E731
IND = {k: C(v) for k, v in L.INDUSTRIES.items()}
COM = {k: C(v[2]) for k, v in L.COMMODITIES.items()}
EVT = [(k, C(v)) for k, v in L.EVENT_TYPES]
CTY = {k: C(v) for k, v in L.COUNTRIES.items()}
ENT = [(e, re.compile(r"(?<![\w-])" + re.escape(e) + r"(?![\w-])")) for e in sorted(L.ENTITIES, key=len, reverse=True)]
ENT_CANON = {"Hon Hai": "Foxconn", "Alphabet": "Google", "AWS": "Amazon", "U.S. Steel": "US Steel", "Exxon": "ExxonMobil",
             "Aramco": "Saudi Aramco", "Ørsted": "Orsted", "General Motors": "GM"}
STOP = set("a an the of to in on for and or with as at by from is are be its it this that new after over amid says said will may could "
           "into up down out more than vs via why how what who report reports week year years us u.s s".split())


def entities_in(text):
    found, masked = [], text
    for name, rx in ENT:
        if rx.search(masked):
            found.append(ENT_CANON.get(name, name))
            masked = rx.sub(" ", masked)
    return sorted(set(found)), masked


def commodities_in(text):
    hits = {cid for cid, rx in COM.items() if rx.search(text)}
    if "wind_turbines" in hits:
        hits.discard("gas_turbines")
    if "humanoid_robots" in hits and not re.search(r"industrial robot|robot arm|cobot|\bamr", text, re.I):
        hits.discard("industrial_robots")
    if "lng" in hits and re.search(r"lng carriers?", text, re.I) and not re.search(r"lng (price|supply|export|import|cargo)", text, re.I):
        hits.discard("lng")
    return hits


def tokens(title):
    out = set()
    for w in re.findall(r"[a-z0-9$%.]+", title.lower()):
        w = w.strip(".")
        if not w or w in STOP or len(w) < 2:
            continue
        for suf in ("ing", "ies", "es", "ed", "s"):
            if len(w) > 4 and w.endswith(suf):
                w = w[: -len(suf)]
                break
        out.add(w)
    return out


def date_from_url(url):
    m = re.search(r"/(20\d\d)[/-](\d\d)[/-](\d\d)", url)
    return dt.datetime(int(m[1]), int(m[2]), int(m[3]), 12, tzinfo=dt.timezone.utc) if m else None


def load_raw(exclude):
    recs = []
    for f in sorted((RAW / "rss").glob("*.jsonl")):
        for line in f.read_text().splitlines():
            r = json.loads(line)
            if r["source_id"] in exclude:
                continue
            r["access_mode"] = "rss_direct"
            recs.append(r)
    names = {"bloomberg.com": ("bloomberg", "Bloomberg"), "cnbc.com": ("cnbc", "CNBC"), "asia.nikkei.com": ("nikkei_asia", "Nikkei Asia")}
    tsv = RAW / "search/search_results.tsv"
    if tsv.exists():
        for line in tsv.read_text().splitlines():
            q, title, url = line.split("\t")
            host = re.sub(r"^https?://(www\.)?", "", url).split("/")[0]
            sid, name = names[host]
            if sid in exclude:
                continue
            d = date_from_url(url)
            recs.append({"source_id": sid, "source": name, "feed_label": f"web search: {q}", "title": title, "url": url,
                         "published_at": d.isoformat() if d else None, "description": "", "categories": [],
                         "access_mode": "search_metadata_only", "date_from_url": True})
    return recs


def classify(r):
    title, desc = r["title"], r.get("description", "")
    cats = " ".join(r.get("categories", []))
    ents_t, masked_t = entities_in(title)
    ents_d, masked_d = entities_in(desc)
    com_t = commodities_in(masked_t)
    com_d = commodities_in(masked_d + " " + cats) - com_t
    full = f"{masked_t} {masked_d} {cats}"
    inds = sorted({k for k, rx in IND.items() if rx.search(full)} | {L.COMMODITIES[c][1] for c in com_t | com_d})
    evt = next((k for k, rx in EVT if rx.search(title)), None) or next((k for k, rx in EVT if rx.search(desc)), "general_report")
    ctys = sorted(k for k, rx in CTY.items() if rx.search(f"{title} {desc}"))
    return {"commodities_title": sorted(com_t), "commodities_desc": sorted(com_d), "industries": inds, "event_type": evt,
            "countries": ctys, "entities": sorted(set(ents_t) | set(ents_d))}


def summarize(source, date, c, commodities):
    parts = [f"{source} headline ({date[:10] if date else 'date unknown'})", f"classified as {c['event_type'].replace('_', ' ')}"]
    if c["industries"]:
        parts.append("sector: " + ", ".join(i.replace("_", " ") for i in c["industries"][:3]))
    if commodities:
        parts.append("goods: " + ", ".join(L.COMMODITIES[x][0] for x in commodities[:4]))
    if c["countries"]:
        parts.append("places: " + ", ".join(c["countries"][:3]))
    if c["entities"]:
        parts.append("entities: " + ", ".join(c["entities"][:3]))
    return "; ".join(parts) + ". (Auto-generated from headline classification, not from article text.)"


class DSU:
    def __init__(s, n): s.p = list(range(n))
    def f(s, x):
        while s.p[x] != x:
            s.p[x] = s.p[s.p[x]]; x = s.p[x]
        return x
    def u(s, a, b): s.p[s.f(a)] = s.f(b)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--exclude-source", nargs="*", default=[])
    args = ap.parse_args()
    raw = load_raw(set(args.exclude_source))
    stats = collections.Counter()
    by_url, by_title = {}, {}
    arts = []
    for r in raw:
        stats["raw_records"] += 1
        url = r["url"].split("#")[0]
        url = re.sub(r"[?&](utm_[^&]+|srnd=[^&]+|_hs[^&]+|accessToken=[^&]+|leadSource=[^&]+|embedded-checkout=[^&]+)", "", url).rstrip("?&")
        if url in by_url:
            stats["dup_exact_url"] += 1
            continue
        tkey = (r["source_id"], re.sub(r"\W+", " ", r["title"].lower()).strip())
        if tkey in by_title:
            stats["dup_same_source_title"] += 1
            continue
        pub = dt.datetime.fromisoformat(r["published_at"]) if r.get("published_at") else None
        if pub and not (WINDOW_START <= pub <= WINDOW_END):
            stats["outside_window"] += 1
            continue
        c = classify(r)
        coms = c["commodities_title"] + [x for x in c["commodities_desc"] if x not in c["commodities_title"]]
        economic = c["event_type"] != "general_report"
        if not coms and not (c["industries"] and economic):
            stats["not_relevant"] += 1
            continue
        head_industry = re.search(r"|".join(L.INDUSTRIES.values()), r["title"], re.I)
        if not head_industry and not c["commodities_title"]:
            # commodity named only in the feed snippet and the headline is not industrial: not a valid record
            stats["not_relevant"] += 1
            continue
        status = []
        status.append("search_result_metadata" if r["access_mode"] == "search_metadata_only" else "publisher_feed_metadata")
        if r.get("date_from_url"):
            status.append("date_inferred_from_url")
        if not pub:
            status.append("missing_date")
        if c["commodities_desc"] and not c["commodities_title"]:
            status.append("commodity_from_feed_snippet_only")
        aid = "art-" + hashlib.sha1(url.encode()).hexdigest()[:10]
        a = {"article_id": aid, "event_cluster_id": None, "source": r["source"], "source_id": r["source_id"],
             "title": r["title"], "published_at": pub.isoformat() if pub else None, "url": url,
             "short_summary": summarize(r["source"], r.get("published_at"), c, coms),
             "industry_categories": c["industries"], "mentioned_commodities": coms,
             "commodities_in_headline": c["commodities_title"], "mentioned_countries": c["countries"],
             "event_type": c["event_type"], "supply_chain_entities": c["entities"], "evidence_status": status,
             "access_mode": r["access_mode"], "_tok": tokens(r["title"])}
        by_url[url] = a
        by_title[tkey] = a
        arts.append(a)
    stats["kept_articles"] = len(arts)

    # ---- event clustering: same real-world event reported by several outlets / several times ----
    arts.sort(key=lambda a: (a["published_at"] or "9999", a["article_id"]))
    n, dsu = len(arts), DSU(len(arts))
    days = [dt.datetime.fromisoformat(a["published_at"]) if a["published_at"] else None for a in arts]
    for i in range(n):
        for j in range(i + 1, n):
            if days[i] and days[j] and (days[j] - days[i]).days > 4:
                break
            ti, tj = arts[i]["_tok"], arts[j]["_tok"]
            if not ti or not tj:
                continue
            jac = len(ti & tj) / len(ti | tj)
            shared_com = set(arts[i]["commodities_in_headline"]) & set(arts[j]["commodities_in_headline"])
            shared_ctx = (set(arts[i]["supply_chain_entities"]) & set(arts[j]["supply_chain_entities"])) or \
                         (set(arts[i]["mentioned_countries"]) & set(arts[j]["mentioned_countries"]))
            same_evt = arts[i]["event_type"] == arts[j]["event_type"]
            shared_ent = set(arts[i]["supply_chain_entities"]) & set(arts[j]["supply_chain_entities"])
            close = days[i] and days[j] and (days[j] - days[i]).days <= 2
            if jac >= 0.45 or (jac >= 0.22 and shared_com and shared_ctx and same_evt) or \
               (jac >= 0.3 and shared_com and same_evt) or \
               (close and jac >= 0.15 and shared_com and shared_ent and same_evt):
                dsu.u(i, j)
    groups = collections.defaultdict(list)
    for i in range(n):
        groups[dsu.f(i)].append(i)
    clusters = []
    for k, idx in enumerate(sorted(groups.values(), key=lambda g: (arts[g[0]]["published_at"] or "9999")), start=1):
        cid = f"evt-{k:04d}"
        members = [arts[i] for i in idx]
        for a in members:
            a["event_cluster_id"] = cid
        com_ct = collections.Counter(c for a in members for c in a["mentioned_commodities"])
        rep = max(members, key=lambda a: (len(a["commodities_in_headline"]), len(a["_tok"])))
        dates = sorted(a["published_at"] for a in members if a["published_at"])
        evt = collections.Counter(a["event_type"] for a in members).most_common(1)[0][0]
        srcs = sorted({a["source"] for a in members})
        inds = sorted({x for a in members for x in a["industry_categories"]})
        ctys = sorted({x for a in members for x in a["mentioned_countries"]})
        ents = sorted({x for a in members for x in a["supply_chain_entities"]})
        coms = [c for c, _ in com_ct.most_common()]
        clusters.append({"event_cluster_id": cid, "representative_title": rep["title"], "representative_source": rep["source"],
                         "first_published_at": dates[0] if dates else None, "last_published_at": dates[-1] if dates else None,
                         "article_count": len(members), "source_count": len(srcs), "sources": srcs,
                         "article_ids": [a["article_id"] for a in members], "urls": [a["url"] for a in members],
                         "event_type": evt, "industry_categories": inds, "mentioned_commodities": coms,
                         "mentioned_countries": ctys, "supply_chain_entities": ents,
                         "cluster_summary": f"Event cluster of {len(members)} headline(s) from {len(srcs)} outlet(s), "
                                            f"{(dates[0][:10] if dates else '?')} to {(dates[-1][:10] if dates else '?')}; "
                                            f"{evt.replace('_', ' ')} involving " + (", ".join(L.COMMODITIES[c][0] for c in coms[:4]) or "sector-level news") + ".",
                         "evidence_status": "multi_source" if len(srcs) > 1 else ("multi_article_single_source" if len(members) > 1 else "single_article")})
    for a in arts:
        a.pop("_tok")

    # ---- frequency statistics ----
    _log = json.loads((RAW / "collect_log.json").read_text()) if (RAW / "collect_log.json").exists() else {}
    COLLECTED_ON = (max((r.get("finished_at") or "" for r in _log.get("runs", [_log])), default="") or "unknown")[:10]
    freq = {}
    for cid, (name, ind, _) in L.COMMODITIES.items():
        am = [a for a in arts if cid in a["mentioned_commodities"]]
        ah = [a for a in arts if cid in a["commodities_in_headline"]]
        ev = {a["event_cluster_id"] for a in am}
        freq[cid] = {"display_name": name, "industry": ind, "article_mentions": len(am), "headline_mentions": len(ah),
                     "independent_event_count": len(ev), "source_diversity": len({a["source_id"] for a in am}),
                     "priority_outlet_events": len({a["event_cluster_id"] for a in am if a["access_mode"] == "search_metadata_only"})}
    # Source-balanced share: each outlet contributes equally, so feeds with deep pagination
    # (e.g. trade magazines) cannot dominate the ranking by volume alone.
    src_events = collections.defaultdict(set)
    for a in arts:
        src_events[a["source_id"]].add(a["event_cluster_id"])
    for cid in freq:
        shares = []
        for sid, evs in src_events.items():
            hit = {a["event_cluster_id"] for a in arts if a["source_id"] == sid and cid in a["mentioned_commodities"]}
            shares.append(len(hit) / len(evs))
        freq[cid]["source_balanced_share"] = round(sum(shares) / len(shares), 5)
    ind_freq = {k: {"article_count": sum(k in a["industry_categories"] for a in arts),
                    "independent_event_count": len({a["event_cluster_id"] for a in arts if k in a["industry_categories"]})} for k in L.INDUSTRIES}
    by_source = collections.Counter(a["source"] for a in arts)
    by_event = collections.Counter(c["event_type"] for c in clusters)

    OUT.mkdir(parents=True, exist_ok=True)
    (OUT / "articles.jsonl").write_text("".join(json.dumps(a, ensure_ascii=False) + "\n" for a in arts))
    (OUT / "event_clusters.jsonl").write_text("".join(json.dumps(c, ensure_ascii=False) + "\n" for c in clusters))
    (OUT / "frequency_stats.json").write_text(json.dumps({
        "generated_at": COLLECTED_ON, "pipeline_stage": "Stage 3 - commodity extraction (frequency counts)",
        "counting_rule": "article_mentions counts headline or feed-snippet mentions after alias normalization; independent_event_count counts distinct event clusters.",
        "balancing_rule": "source_balanced_share = mean over outlets of (events from that outlet mentioning the commodity / all events from that outlet).",
        "commodities": dict(sorted(freq.items(), key=lambda kv: -kv[1]["source_balanced_share"])),
        "industries": dict(sorted(ind_freq.items(), key=lambda kv: -kv[1]["independent_event_count"])),
        "event_types": dict(by_event.most_common()), "articles_by_source": dict(by_source.most_common())}, indent=1, ensure_ascii=False))

    logd = json.loads((RAW / "collect_log.json").read_text()) if (RAW / "collect_log.json").exists() else {}
    runs = logd.get("runs", [logd] if logd else [])
    log = {"requests": [x for r in runs for x in r.get("requests", [])], "failures": [x for r in runs for x in r.get("failures", [])],
           "robots_skips": [x for r in runs for x in r.get("robots_skips", [])]}
    raw_by_src = collections.Counter(r["source_id"] for r in raw)
    kept_by_src = collections.Counter(a["source_id"] for a in arts)
    dates_by_src = collections.defaultdict(list)
    for a in arts:
        if a["published_at"]:
            dates_by_src[a["source_id"]].append(a["published_at"][:10])
    manifest = {
        "generated_at": max((r.get("finished_at") or "" for r in runs), default="") or None,  # last collection run, keeps rebuilds byte-identical
        "pipeline_stage": "Stages 1-2 - collection and deduplication",
        "collection_window": {"start": WINDOW_START.date().isoformat(), "end": WINDOW_END.date().isoformat(),
                              "note": "RSS feeds reach back only as far as each feed's own history/pagination; per-source coverage below."},
        "methods": ["RSS/Atom feed metadata (scripts/corpus/collect_rss.py)", "Web search result metadata for crawl-blocked priority outlets (recorded in data/raw/search/search_results.tsv)"],
        "rss_runs": [{k: r.get(k) for k in ("started_at", "finished_at", "since", "sources")} for r in runs],
        "rss_requests": len(log.get("requests", [])), "rss_failures": log.get("failures", []), "robots_skips": log.get("robots_skips", []),
        "processing_counts": dict(stats), "event_cluster_count": len(clusters),
        "multi_source_clusters": sum(c["source_count"] > 1 for c in clusters),
        "multi_article_clusters": sum(c["article_count"] > 1 for c in clusters),
        "per_source": {sid: {"raw": raw_by_src[sid], "kept": kept_by_src[sid],
                             "earliest": min(dates_by_src[sid]) if dates_by_src[sid] else None,
                             "latest": max(dates_by_src[sid]) if dates_by_src[sid] else None} for sid in sorted(raw_by_src)},
        "missing_metadata": {"articles_without_date": sum(a["published_at"] is None for a in arts),
                             "articles_with_url_inferred_date": sum("date_inferred_from_url" in a["evidence_status"] for a in arts),
                             "articles_commodity_only_in_snippet": sum("commodity_from_feed_snippet_only" in a["evidence_status"] for a in arts)},
        "excluded_or_unavailable_sources": "see data/corpus/source_registry.json (access_mode == excluded, unreachable_candidates)",
    }
    (OUT / "collection_manifest.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(json.dumps({k: manifest[k] for k in ("processing_counts", "event_cluster_count", "multi_source_clusters", "multi_article_clusters")}, indent=1))


if __name__ == "__main__":
    main()
