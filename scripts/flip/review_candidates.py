#!/usr/bin/env python3
"""Mac-side structure check for Flip local-LLM news candidates.

Reads a collected candidates.jsonl (farm queue collect -> ~/HuggingFaceFarm/results/<job>/out/),
parses each raw completion into headline + 3 lines, and flags candidates that break the content rules.
It never writes to data/news/: adoption is a separate, reviewed edit.

Usage: python3 scripts/flip/review_candidates.py <candidates.jsonl> [--out reports/flip_candidate_review.json]
"""
import argparse, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REAL = re.compile(r"\b(China|Chinese|Taiwan|Korea|Japan|America|U\.S\.|USA|Iran|Qatar|Congo|Nvidia|TSMC|Samsung|Micron|"
                  r"Hynix|Maersk|Tesla|Trump|Xi|Apple|Indonesia|Chile|Australia|Germany|Saudi|Russia|India|Europe)\b")


def parse(raw):
    out = []
    for block in re.split(r"^\s*---\s*$", raw, flags=re.M):
        f = dict(re.findall(r"^(HEADLINE|LINE1|LINE2|LINE3):[ \t]*(.*?)[ \t]*$", block, flags=re.M))
        if f:
            out.append({"headline": f.get("HEADLINE", ""), "body": [f.get(k, "") for k in ("LINE1", "LINE2", "LINE3")]})
    return out


def issues(c):
    p = []
    if not c["headline"] or len(c["headline"]) > 110:
        p.append("headline missing or too long")
    if any(not l or len(l) > 160 for l in c["body"]):
        p.append("body must be exactly 3 non-empty lines of <= 160 characters")
    if REAL.search(c["headline"] + " " + " ".join(c["body"])):
        p.append("names a real country, company or person")
    return p


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("candidates")
    ap.add_argument("--out", default=str(ROOT / "reports/flip_candidate_review.json"))
    a = ap.parse_args()
    report = []
    for line in Path(a.candidates).read_text().splitlines():
        r = json.loads(line)
        cands = [dict(c, issues=issues(c)) for c in parse(r.get("raw", ""))]
        report.append({"episode_id": r["episode_id"], "candidates": cands,
                       "structurally_valid": sum(not c["issues"] for c in cands), "adopted": False})
    Path(a.out).write_text(json.dumps(report, indent=1, ensure_ascii=False))
    print(f"{len(report)} episodes, {sum(x['structurally_valid'] > 0 for x in report)} with >=1 valid candidate -> {a.out}")


if __name__ == "__main__":
    sys.exit(main())
