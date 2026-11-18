#!/usr/bin/env python3
"""Validate the news illustration assets (ASSET_SPEC.md §2.3-§2.5) against the episodes and the tracker.

Two modes:
  development (default)  the asset set may be incomplete, but only for episodes the tracker marks as
                         not yet imported. Everything that is present must be valid and correctly mapped.
  --release              all 60 illustrations must be present, imported and validated.

Content validation (validate_data.py) is separate and unchanged; this script never relaxes it.
Standard library only. Exits non-zero on any failure.

Usage: python3 scripts/validate/validate_assets.py [--release] [--json]
"""
import csv, hashlib, json, re, struct, sys, zlib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
ASSET_DIR = "assets/news"
TRACKER = "prompts/midjourney/generation_tracker.csv"
IGNORED = {".DS_Store", "Thumbs.db"}            # OS litter (git-ignored)
DATE = re.compile(r"^\d{4}-\d{2}-\d{2}$")


def png_info(path):
    """Fully decode the PNG container: signature, chunk CRCs, IHDR, complete IDAT stream. Returns (w, h) or raises."""
    b = path.read_bytes()
    if b[:8] != b"\x89PNG\r\n\x1a\n":
        raise ValueError("not a PNG signature")
    i, idat, ihdr, end = 8, [], None, False
    while i + 12 <= len(b):
        ln, = struct.unpack(">I", b[i:i + 4])
        typ, data = b[i + 4:i + 8], b[i + 8:i + 8 + ln]
        if len(data) != ln:
            raise ValueError("truncated chunk")
        crc, = struct.unpack(">I", b[i + 8 + ln:i + 12 + ln])
        if zlib.crc32(typ + data) & 0xFFFFFFFF != crc:
            raise ValueError(f"CRC mismatch in {typ.decode('latin1')}")
        i += 12 + ln
        if typ == b"IHDR":
            ihdr = struct.unpack(">IIBBBBB", data)
        elif typ == b"IDAT":
            idat.append(data)
        elif typ == b"IEND":
            end = True
            break
    if not ihdr or not idat or not end:
        raise ValueError("missing IHDR, IDAT or IEND")
    w, h, depth, ctype, _, _, interlace = ihdr
    raw = zlib.decompress(b"".join(idat))
    if interlace == 0:
        channels = {0: 1, 2: 3, 3: 1, 4: 2, 6: 4}[ctype]
        if len(raw) != h * (1 + (w * channels * depth + 7) // 8):
            raise ValueError("pixel data length does not match dimensions")
    return w, h


def validate(root=ROOT, release=False):
    root = Path(root)
    results = []

    def check(name, ok, detail=""):
        results.append({"check": name, "passed": bool(ok), "detail": detail})

    eps = [json.loads(l) for l in (root / "data/news/episodes.jsonl").read_text().splitlines()]
    expected = {e["image_asset_filename"]: e["episode_id"] for e in eps}
    with (root / TRACKER).open(newline="") as f:
        rows = list(csv.DictReader(f))
    by_file = {r["image_asset_filename"]: r for r in rows}

    # --- mapping: episodes <-> canonical filenames <-> tracker ---
    check("60 episodes, one canonical filename each (<episode_id>.png, unique)",
          len(eps) == 60 and len(expected) == 60 and all(fn == eid + ".png" for fn, eid in expected.items()))
    check("tracker has one row per episode, same order, same filename",
          [(r["episode_id"], r["image_asset_filename"]) for r in rows] == [(e["episode_id"], e["image_asset_filename"]) for e in eps],
          f"{len(rows)} rows")

    # --- prompts preserved for every episode (pending ones must stay generatable) ---
    pj = root / "prompts/midjourney/prompts.jsonl"
    prompts = {r["episode_id"]: r["midjourney_prompt"] for r in map(json.loads, pj.read_text().splitlines())} if pj.exists() else {}
    missing_prompt = [e["episode_id"] for e in eps if prompts.get(e["episode_id"]) != e["image_prompt_suggestion"]]
    check("every episode keeps its Midjourney prompt in prompts.jsonl", not missing_prompt, ", ".join(missing_prompt))

    # --- approved content dataset unchanged (content_manifest.json hashes) ---
    man = json.loads((root / "data/manifests/content_manifest.json").read_text())
    drift = [f["path"] for f in man["files"]
             if (root / f["path"]).exists() and hashlib.sha256((root / f["path"]).read_bytes()).hexdigest() != f["sha256"]]
    check("approved content dataset matches content_manifest.json hashes", not drift, ", ".join(drift))

    # --- files on disk ---
    adir = root / ASSET_DIR
    on_disk = sorted(p.name for p in adir.iterdir() if p.is_file() and p.name not in IGNORED) if adir.is_dir() else []
    unexpected = [n for n in on_disk if n not in expected]
    check(f"{ASSET_DIR}/ holds only canonical episode filenames", not unexpected, ", ".join(unexpected))
    present = [n for n in on_disk if n in expected]

    bad, not_square, hash_mismatch, dup = [], [], [], {}
    for n in present:
        p = adir / n
        try:
            w, h = png_info(p)
            if w != h:
                not_square.append(f"{n} {w}x{h}")
        except Exception as ex:                                   # noqa: BLE001 - report any decode failure
            bad.append(f"{n}: {ex}")
        digest = hashlib.sha256(p.read_bytes()).hexdigest()
        dup.setdefault(digest, []).append(n)
        if by_file.get(n, {}).get("sha256") != digest:
            hash_mismatch.append(n)
    check("every present image is a readable, uncorrupted PNG", not bad, "; ".join(bad))
    check("every present image is square (1:1)", not not_square, ", ".join(not_square))
    dups = [" = ".join(v) for v in dup.values() if len(v) > 1]
    check("no image is used for more than one episode", not dups, "; ".join(dups))
    check("every present image matches the sha256 recorded in the tracker", not hash_mismatch, ", ".join(hash_mismatch))

    # --- tracker stages agree with disk ---
    incons = []
    for r in rows:
        fn, here = r["image_asset_filename"], r["image_asset_filename"] in present
        imported = bool(r.get("imported_on"))
        if here and not imported:
            incons.append(f"{fn}: file present but tracker says not imported (placeholder or stray file?)")
        if imported and not here:
            incons.append(f"{fn}: tracker says imported but file is missing")
        if r.get("validated_on") and not imported:
            incons.append(f"{fn}: validated without import")
        if imported and not (r.get("generated_on") and r.get("status") == "approved"):
            incons.append(f"{fn}: imported but not generated/approved")
        for c in ("generated_on", "imported_on", "validated_on", "expected_on"):
            if r.get(c) and not DATE.match(r[c]):
                incons.append(f"{fn}: {c} is not YYYY-MM-DD")
        if r.get("ui_integrated") not in ("no", "yes"):
            incons.append(f"{fn}: ui_integrated must be yes or no")
        if r.get("ui_integrated") == "yes" and not here:
            incons.append(f"{fn}: marked UI-integrated but file is missing")
        if not imported and not r.get("expected_on"):
            incons.append(f"{fn}: pending image has no expected_on date")
    check("tracker stages (generated / imported / validated / UI) agree with assets on disk", not incons, "; ".join(incons))

    pending = [r["image_asset_filename"] for r in rows if r["image_asset_filename"] not in present]
    if release:
        not_validated = [r["image_asset_filename"] for r in rows if not r.get("validated_on")]
        check("RELEASE: all 60 illustrations present", not pending, "missing: " + ", ".join(pending))
        check("RELEASE: all 60 illustrations validated in the tracker", not not_validated, ", ".join(not_validated))
    return {"mode": "release" if release else "development", "present": len(present), "expected": len(expected),
            "pending": pending, "results": results, "ok": all(r["passed"] for r in results)}


def main(argv=None):
    argv = sys.argv[1:] if argv is None else argv
    rep = validate(release="--release" in argv)
    if "--json" in argv:
        print(json.dumps(rep, indent=1))
    else:
        for r in rep["results"]:
            print(("PASS " if r["passed"] else "FAIL ") + r["check"] + (f"  [{r['detail']}]" if r["detail"] and not r["passed"] else ""))
        print(f"\nmode: {rep['mode']}  |  illustrations: {rep['present']}/{rep['expected']} present")
        if rep["pending"]:
            print("pending (UI shows the missing-image placeholder): " + ", ".join(rep["pending"]))
        print(f"{sum(r['passed'] for r in rep['results'])}/{len(rep['results'])} checks passed")
    return 0 if rep["ok"] else 1


if __name__ == "__main__":
    sys.exit(main())
