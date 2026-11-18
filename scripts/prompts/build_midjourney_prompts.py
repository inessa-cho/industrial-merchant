#!/usr/bin/env python3
"""Render prompts/midjourney/ from data/news/episodes.jsonl (image_prompt_suggestion is the single prompt source).

Writes ALL_60_PROMPTS.md, TIER_1..4_PROMPTS.md and prompts.jsonl (fully regenerated), and generation_tracker.csv,
which is merged: the owner's progress columns are kept for every existing episode row, so a rebuild never wipes
manual tracking. Nothing here calls Midjourney or generates images.
"""
import csv, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
OUT = ROOT / "prompts/midjourney"
BANDS = {1: "1-30", 2: "31-40", 3: "41-50", 4: "51-60"}
TRACK_COLS = ["episode_id", "tier", "image_asset_filename", "fictional_headline",
              "status", "selected_variant", "midjourney_job_url", "generated_on",
              # Asset pipeline stages (ASSET_SPEC §2.3): imported into assets/news/, validated by
              # scripts/validate/validate_assets.py, integrated into the runtime UI (no UI exists yet).
              "imported_on", "validated_on", "ui_integrated", "expected_on", "source_file", "sha256", "notes"]
OWNER_COLS = TRACK_COLS[4:]
STATUSES = "not_started | generating | selected | approved | redo"


def block(e):
    return f"""### {e['episode_id']} · {e['fictional_headline']}

- **Image file:** `{e['image_asset_filename']}`
- **Tier / days:** {e['tier']} / {e['days']}

```text
{e['image_prompt_suggestion']}
```
"""


def doc(title, intro, eps):
    return f"# {title}\n\n{intro}\n\n" + "\n".join(block(e) for e in eps)


def main():
    eps = [json.loads(l) for l in (ROOT / "data/news/episodes.jsonl").read_text().splitlines()]
    man = json.loads((ROOT / "data/manifests/content_manifest.json").read_text())
    OUT.mkdir(parents=True, exist_ok=True)
    intro = (f"Midjourney prompts for the 60 owner-approved news episodes (content dataset v{man['content_version']}). "
             "Each code block is one complete prompt: copy it into Midjourney as is. Generate and select images manually, "
             "save the chosen image as the listed file name, and track progress in [generation_tracker.csv](generation_tracker.csv).\n\n"
             "Style: simple newspaper editorial cartoon spot illustration, square 1:1, shown at thumbnail size next to the headline "
             "(see [ASSET_SPEC.md](../../docs/ASSET_SPEC.md) §2). Generated from `data/news/episodes.jsonl` by "
             "`scripts/prompts/build_midjourney_prompts.py`; edit subjects in `scripts/prompts/thumbnail_subjects.py`.")
    (OUT / "ALL_60_PROMPTS.md").write_text(doc("Midjourney Prompts - All 60 Episodes", intro, eps))
    for t, days in BANDS.items():
        te = [e for e in eps if e["tier"] == t]
        (OUT / f"TIER_{t}_PROMPTS.md").write_text(doc(f"Midjourney Prompts - Tier {t} (days {days}, {len(te)} episodes)", intro, te))
    (OUT / "prompts.jsonl").write_text("".join(json.dumps({
        "episode_id": e["episode_id"], "tier": e["tier"], "days": e["days"], "image_asset_filename": e["image_asset_filename"],
        "fictional_headline": e["fictional_headline"], "visual_concept": e["visual_concept"], "midjourney_prompt": e["image_prompt_suggestion"],
        "content_version": man["content_version"]}, ensure_ascii=False) + "\n" for e in eps))

    tpath = OUT / "generation_tracker.csv"
    old = {}
    if tpath.exists():
        with tpath.open(newline="") as f:
            old = {r["episode_id"]: r for r in csv.DictReader(f)}
    with tpath.open("w", newline="") as f:
        w = csv.DictWriter(f, TRACK_COLS, lineterminator="\n")
        w.writeheader()
        for e in eps:
            prev = old.get(e["episode_id"], {})
            row = {"episode_id": e["episode_id"], "tier": e["tier"], "image_asset_filename": e["image_asset_filename"],
                   "fictional_headline": e["fictional_headline"]}
            row.update({c: prev.get(c) or ("not_started" if c == "status" else "") for c in OWNER_COLS})
            w.writerow(row)
    print(f"{len(eps)} prompts written to {OUT.relative_to(ROOT)} (tracker status values: {STATUSES})")


if __name__ == "__main__":
    sys.exit(main())
