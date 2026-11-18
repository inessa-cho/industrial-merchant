#!/usr/bin/env python3
"""Stage 9: build data/news/*.json(l) and data/manifests/content_manifest.json from episode_source.py.

Resolves each cited corpus record (article_id or URL) to its event cluster so every episode is
traceable to collected headlines. Fails loudly if a citation is missing from the corpus.
"""
import datetime as dt, hashlib, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(Path(__file__).resolve().parent))
from episode_source import EPISODES  # noqa: E402
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "prompts"))
from thumbnail_subjects import SUBJECTS, STYLE_SUFFIX  # noqa: E402

CONTENT_VERSION, CONTENT_RELEASE_DATE = "1.0.3", "2026-11-18"  # bump both when episode or economy content changes
BANDS = {1: ("1-30", 3), 2: ("31-40", 4), 3: ("41-50", 5), 4: ("51-60", 6)}
# Owner's manual review of v1.0.1 (2026-11-18); the revised text of the four episodes was approved in final editorial review the same day.
REVISED = ["news-010", "news-015", "news-016", "news-019"]
REVIEW = {
    "reviewed_version": "1.0.1", "reviewed_at": "2026-11-18", "reviewer": "owner",
    "summary": {"reviewed": 60, "approved_as_originally_written": 56, "approved_after_editorial_revision": 4, "pending": 0, "rejected": 0, "deferred": 0},
    "revised_episodes": REVISED,
    "revision_scope": "headline/body wording only (news-010 also visual_concept); direct effects, IDs, days, sources and image filenames unchanged",
    "fictional_additions": {"news-019": "The battery-cell tariff postponement is part of the fictional scenario; the inspiration headline mentions electric vehicles only."},
    "revision_status": "approved", "final_editorial_review": "2026-11-18: revised text of the four episodes approved by the owner; all 60 episodes fully approved",
    "retained_by_owner_decision": "existing commodity taxonomy, country definitions, tier progression, supply chain and economic engine",
}


def date_status(a):
    """How the cited record's publication date is known. Missing dates are never filled in."""
    if not a["published_at"]:
        return "unverified"
    return "inferred_from_url" if "date_inferred_from_url" in a["evidence_status"] else "from_feed"


def main():
    arts = [json.loads(l) for l in (ROOT / "data/corpus/articles.jsonl").read_text().splitlines()]
    by_id = {a["article_id"]: a for a in arts}
    by_url = {a["url"]: a for a in arts}
    clus = {c["event_cluster_id"]: c for c in map(json.loads, (ROOT / "data/corpus/event_clusters.jsonl").read_text().splitlines())}
    out, missing = [], []
    for e in EPISODES:
        cited = []
        for s in e["src"]:
            a = by_id.get(s) or by_url.get(s)
            if not a:
                missing.append(f"{e['id']}: {s}")
                continue
            cited.append(a)
        evts = list(dict.fromkeys(a["event_cluster_id"] for a in cited))
        out.append({
            "episode_id": e["id"], "tier": e["tier"], "days": BANDS[e["tier"]][0],
            "source_event_ids": evts,
            "source_article_ids": [a["article_id"] for a in cited],
            "source_urls": [a["url"] for a in cited],
            "source_refs": [{"outlet": a["source"], "published_at": a["published_at"], "published_at_status": date_status(a), "headline": a["title"],
                             "cluster_outlets": clus[a["event_cluster_id"]]["sources"]} for a in cited],
            "factual_event_summary": e["fact"],
            "fictional_headline": e["head"],
            "fictional_body": e["body"],
            "direct_effects": [{"commodity_id": c, "direction": "up" if r > 0 else "down", "rate": r} for c, r in e["fx"]],
            "effect_rationale": e["why"] + " Rates are game estimates, not forecasts.",
            "visual_concept": e["vis"],
            "image_prompt_suggestion": f"{SUBJECTS[e['id']]}, {STYLE_SUFFIX}",
            "image_asset_filename": f"{e['id']}.png",
            "image_status": "pending_owner_midjourney",
            "text_origin": "authored on Mac (Claude Code) from corpus headlines; local-LLM candidates not used",
            "source_note": f"Inspired by {cited[0]['source']}, {cited[0]['published_at'][:10] if cited[0]['published_at'] else 'publication date unverified'}: {cited[0]['title']}" if cited else None,
        })
    if missing:
        sys.exit("missing corpus citations:\n" + "\n".join(missing))
    news = ROOT / "data/news"
    news.mkdir(parents=True, exist_ok=True)
    (news / "episodes.jsonl").write_text("".join(json.dumps(x, ensure_ascii=False) + "\n" for x in out))
    for t, (days, n) in BANDS.items():
        (news / f"tier_{t}.json").write_text(json.dumps({"tier": t, "days": days, "direct_effects_per_episode": n,
            "episode_count": sum(x["tier"] == t for x in out), "episodes": [x for x in out if x["tier"] == t]}, indent=1, ensure_ascii=False))

    files = ["data/corpus/articles.jsonl", "data/corpus/event_clusters.jsonl", "data/corpus/source_registry.json",
             "data/corpus/collection_manifest.json", "data/corpus/frequency_stats.json", "data/economy/commodity_ranking.json",
             "data/economy/commodities.json", "data/economy/countries.json", "data/economy/country_markets.json",
             "data/economy/supply_chain.json", "data/economy/initial_parameters.json", "data/news/episodes.jsonl"] + \
            [f"data/news/tier_{t}.json" for t in BANDS]
    man = {"generated_at": CONTENT_RELEASE_DATE, "content_version": CONTENT_VERSION,
           "status": "validated by scripts/validate/validate_data.py (see reports/DATA_VALIDATION_REPORT.md)",
           "files": [{"path": f, "sha256": hashlib.sha256((ROOT / f).read_bytes()).hexdigest(), "bytes": (ROOT / f).stat().st_size} for f in files],
           "counts": {"episodes": len(out), "by_tier": {t: sum(x["tier"] == t for x in out) for t in BANDS}},
           "images": {"style": "simple newspaper editorial cartoon spot illustration (ASSET_SPEC.md section 2)", "style_prompt_suffix": STYLE_SUFFIX,
                      "aspect_ratio": "1:1", "prompts": "prompts/midjourney/ (prompts.jsonl, ALL_60_PROMPTS.md, TIER_n_PROMPTS.md, generation_tracker.csv)",
                      "subject_source": "scripts/prompts/thumbnail_subjects.py", "directory": "assets/news/ (not yet created)",
                      "expected": [x["image_asset_filename"] for x in out], "status": "prompts ready; images pending - generated and selected manually by the owner in Midjourney"},
           "human_review": {**REVIEW, "episode_status": {x["episode_id"]: ("approved_after_revision" if x["episode_id"] in REVISED else "approved") for x in out}},
           "text_generation": {"mode": "mac_authored", "local_llm_candidates": "prepared, not run (see data/manifests/flip2_jobs.json)"}}
    (ROOT / "data/manifests").mkdir(parents=True, exist_ok=True)
    (ROOT / "data/manifests/content_manifest.json").write_text(json.dumps(man, indent=1, ensure_ascii=False))
    print(f"{len(out)} episodes written")


if __name__ == "__main__":
    main()
