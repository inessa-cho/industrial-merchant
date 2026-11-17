#!/usr/bin/env python3
"""Stage 1: collect headline metadata from RSS/Atom feeds listed in source_registry.json.

Only feeds with access_mode == "rss_direct" are fetched. Before every request the URL is
checked against the host's robots.txt for the Claude-User agent; disallowed URLs are skipped
and logged. Article pages are never fetched.

Raw feed items (including description snippets used only for local classification) are
written to the git-ignored data/raw/rss/ cache. Nothing from this cache is committed.

Usage: python3 scripts/corpus/collect_rss.py [--since 2026-05-17] [--max-pages 60]
"""
import argparse, datetime as dt, email.utils, html, json, re, sys, time
import urllib.error, urllib.parse, urllib.request, urllib.robotparser
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
REGISTRY = ROOT / "data/corpus/source_registry.json"
RAW_DIR = ROOT / "data/raw/rss"
LOG_PATH = ROOT / "data/raw/collect_log.json"
UA = "Mozilla/5.0 (compatible; industrial-merchant-research/0.1; Claude-User; metadata-only)"
AGENT = "Claude-User"
MIN_DELAY = 2.0

_robots = {}


def robots_for(url):
    host = urllib.parse.urlsplit(url).netloc
    if host not in _robots:
        rp = urllib.robotparser.RobotFileParser()
        try:
            req = urllib.request.Request(f"https://{host}/robots.txt", headers={"User-Agent": UA})
            rp.parse(urllib.request.urlopen(req, timeout=20).read().decode("utf-8", "replace").splitlines())
        except urllib.error.HTTPError as e:
            # 4xx on robots.txt conventionally means "no restrictions"; 5xx means "assume disallow".
            rp.parse([] if 400 <= e.code < 500 else ["User-agent: *", "Disallow: /"])
        except Exception:
            rp.parse(["User-agent: *", "Disallow: /"])
        _robots[host] = rp
    return _robots[host]


def fetch(url):
    req = urllib.request.Request(url, headers={"User-Agent": UA, "Accept": "application/rss+xml, application/atom+xml, application/xml, text/xml"})
    return urllib.request.urlopen(req, timeout=30).read()


def strip_tags(s):
    s = re.sub(r"<[^>]+>", " ", s or "")
    return re.sub(r"\s+", " ", html.unescape(s)).strip()


def parse_date(s):
    if not s:
        return None
    s = s.strip()
    try:
        d = email.utils.parsedate_to_datetime(s)
    except Exception:
        try:
            d = dt.datetime.fromisoformat(s.replace("Z", "+00:00"))
        except Exception:
            return None
    if d.tzinfo is None:
        d = d.replace(tzinfo=dt.timezone.utc)
    return d.astimezone(dt.timezone.utc)


def local(tag):
    return tag.rsplit("}", 1)[-1]


def parse_feed(data):
    try:
        root = ET.fromstring(data)
    except ET.ParseError:
        # tolerate stray entities/control chars
        text = data.decode("utf-8", "replace")
        text = re.sub(r"&(?!#?\w+;)", "&amp;", text)
        text = re.sub(r"[\x00-\x08\x0b\x0c\x0e-\x1f]", "", text)
        root = ET.fromstring(text.encode("utf-8"))
    items = []
    for el in root.iter():
        name = local(el.tag)
        if name not in ("item", "entry"):
            continue
        rec = {"title": None, "link": None, "date": None, "description": "", "categories": []}
        for ch in el:
            n = local(ch.tag)
            if n == "title":
                rec["title"] = strip_tags("".join(ch.itertext()))
            elif n == "link":
                href = ch.get("href")
                if href and (ch.get("rel") in (None, "alternate")):
                    rec["link"] = href.strip()
                elif not href and ch.text:
                    rec["link"] = ch.text.strip()
            elif n in ("pubDate", "published", "updated", "date") and not rec["date"]:
                rec["date"] = (ch.text or "").strip()
            elif n in ("description", "summary") and not rec["description"]:
                rec["description"] = strip_tags("".join(ch.itertext()))[:600]
            elif n == "category":
                c = ch.get("term") or (ch.text or "")
                if c.strip():
                    rec["categories"].append(strip_tags(c))
            elif n == "guid" and not rec["link"] and (ch.text or "").startswith("http"):
                rec["link"] = ch.text.strip()
        if rec["title"] and rec["link"]:
            items.append(rec)
    return items


def page_url(base, page):
    if page == 1:
        return base
    sep = "&" if "?" in base else "?"
    return f"{base}{sep}paged={page}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--since", default="2026-05-17")
    ap.add_argument("--max-pages", type=int, default=60)
    ap.add_argument("--only", nargs="*")
    args = ap.parse_args()
    since = dt.datetime.fromisoformat(args.since).replace(tzinfo=dt.timezone.utc)
    reg = json.loads(REGISTRY.read_text())
    RAW_DIR.mkdir(parents=True, exist_ok=True)
    log = {"started_at": dt.datetime.now(dt.timezone.utc).isoformat(), "since": args.since, "requests": [], "failures": [], "robots_skips": []}
    last = 0.0
    for src in reg["sources"]:
        if src["access_mode"] != "rss_direct" or (args.only and src["source_id"] not in args.only):
            continue
        seen, out = set(), []
        for feed in src["feeds"]:
            pages = args.max_pages if feed.get("paging") == "wordpress" else 1
            for p in range(1, pages + 1):
                url = page_url(feed["url"], p)
                rp = robots_for(url)
                if not rp.can_fetch(AGENT, url):
                    log["robots_skips"].append({"source_id": src["source_id"], "url": url})
                    break
                delay = max(MIN_DELAY, float(rp.crawl_delay(AGENT) or 0))
                wait = last + delay - time.time()
                if wait > 0:
                    time.sleep(wait)
                last = time.time()
                try:
                    items = parse_feed(fetch(url))
                    log["requests"].append({"source_id": src["source_id"], "url": url, "status": "ok", "items": len(items)})
                except urllib.error.HTTPError as e:
                    if p > 1 and e.code == 404:  # ran past the last page
                        log["requests"].append({"source_id": src["source_id"], "url": url, "status": "end_of_paging"})
                    else:
                        log["failures"].append({"source_id": src["source_id"], "url": url, "error": f"HTTP {e.code}"})
                    break
                except Exception as e:
                    log["failures"].append({"source_id": src["source_id"], "url": url, "error": f"{type(e).__name__}: {e}"[:200]})
                    break
                new, oldest = 0, None
                for it in items:
                    d = parse_date(it["date"])
                    if d is None:
                        it["date_missing"] = True
                    else:
                        oldest = d if oldest is None or d < oldest else oldest
                        if d < since:
                            continue
                    if it["link"] in seen:
                        continue
                    seen.add(it["link"])
                    new += 1
                    out.append({"source_id": src["source_id"], "source": src["name"], "feed_label": feed["label"],
                                "title": it["title"], "url": it["link"],
                                "published_at": d.isoformat() if d else None,
                                "description": it["description"], "categories": it["categories"][:12]})
                if new == 0 or (oldest and oldest < since):
                    break
        (RAW_DIR / f"{src['source_id']}.jsonl").write_text("".join(json.dumps(r, ensure_ascii=False) + "\n" for r in out))
        print(f"{src['source_id']:22} {len(out):5} items", flush=True)
    log["finished_at"] = dt.datetime.now(dt.timezone.utc).isoformat()
    log["sources"] = args.only or "all rss_direct"
    prev = json.loads(LOG_PATH.read_text()) if LOG_PATH.exists() else {"runs": []}
    if "runs" not in prev:  # legacy single-run log
        prev = {"runs": [prev]}
    prev["runs"].append(log)
    LOG_PATH.write_text(json.dumps(prev, indent=1))


if __name__ == "__main__":
    sys.exit(main())
