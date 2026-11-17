#!/usr/bin/env python
"""Industrial Merchant - local fictional-news candidate worker (Secondary job, flip1 only).

STATUS: PREPARED, NOT DEPLOYED. This file lives in the industrial-merchant repository. Running it
requires (with the owner's approval) copying it and data/manifests/flip/industrial_merchant.json into the
hugging-face-farm LLM home (~/farm/llm/ and ~/farm/llm/projects/) via `farm llm-deploy`, which is a change
to the existing farm system and is therefore NOT done by the content pipeline.

    farm queue submit --class secondary --project industrial-merchant --node flip1 --cpu-workers 4 \\
        -- python ~/farm/llm/im_news_worker.py --input ~/farm/llm/inputs/im_news_candidates.jsonl

Interface mirrors ahf_worker.py (farmjob.work_loop, checkpoint per unit, model unloaded on drain/pause,
cooperative thermal throttle, SIGTERM aborts the running unit, which is redone on resume).

Each input line is one episode (work unit):
    {"unit_id": "news-001-cand", "episode_id": "news-001", "tier": 1, "factual_event_summary": "...",
     "fictional_world": {...country names...}, "direct_effects": [...], "style": {...}, "n_candidates": 3}
Direct effects are authoritative and passed through verbatim; the model only writes text.
Output: FARM_OUTPUT_DIR/candidates.jsonl - one record per episode with raw candidates and
status="candidate_local". Candidates are NEVER adopted automatically: scripts/flip/review_candidates.py
structure-checks them on the Mac and a human/editor pass picks or rewrites before data/news is changed.
"""
import argparse, json, os, sys, time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import farmjob                                           # noqa: E402  (farm runtime, present on flip1)
from llm_runtime import open_model, registry, LLM_HOME   # noqa: E402

PROJECT = json.load(open(os.path.join(LLM_HOME, "projects", "industrial_merchant.json")))

SYSTEM = ("You write short, humorous fictional business news for a retro trading game. Write in English. "
          "Use only the fictional country names provided. Never name real countries, companies or people. "
          "Never change which goods are affected or the direction of any price effect.")


def prompt_for(u):
    return ("Real-world event this is loosely inspired by (do not copy wording):\n" + u["factual_event_summary"] +
            "\n\nFictional world:\n" + json.dumps(u["fictional_world"], ensure_ascii=False) +
            "\n\nAuthoritative price effects (do not alter):\n" + json.dumps(u["direct_effects"], ensure_ascii=False) +
            f"\n\nWrite {u.get('n_candidates', 3)} candidates. For each, output exactly:\n"
            "HEADLINE: <max 90 characters>\nLINE1: <max 140 characters>\nLINE2: <max 140 characters>\nLINE3: <max 140 characters>\n"
            "Separate candidates with a line containing only ---")


def throttle_pause(seconds):
    t0 = time.time()
    while farmjob.throttled() and time.time() - t0 < seconds:
        if farmjob.drain_requested() or farmjob.stop_requested():
            return
        farmjob.report(phase="throttled")
        time.sleep(5)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--input", required=True)
    ap.add_argument("--max-tokens", type=int, default=PROJECT["generation"]["max_tokens"])
    a = ap.parse_args()
    node = json.load(open(os.path.expanduser("~/farm/state/node.json"))).get("node")
    if node not in PROJECT["workers"]:
        sys.exit(f"industrial-merchant runs only on {PROJECT['workers']} (this node: {node})")
    units = [json.loads(l) for l in open(os.path.expanduser(a.input)) if l.strip()]
    key = PROJECT["model"]["key"]
    spec = registry()[key]
    threads = int(os.environ.get("FARM_CPU_WORKERS", PROJECT["model"]["threads"]))
    out_path = farmjob.output("candidates.jsonl")

    def load():
        m = open_model(key, threads=threads, ctx=PROJECT["model"]["ctx"], log_name=f"im-{farmjob.JOB_ID}")
        m.load()
        farmjob.report(model=key, model_load_s=round(m.load_s, 1))
        return m

    def unload(m):
        m.unload()
        farmjob.report(model_unload_s=round(m.unload_s, 2), model_peak_rss_mb=round(m.peak_rss_mb or 0))

    def process(i, m, st):
        throttle_pause(PROJECT["generation"].get("throttle_pause_s", 120))
        u = units[i]
        r = m.chat([{"role": "system", "content": SYSTEM}, {"role": "user", "content": prompt_for(u)}],
                   max_tokens=a.max_tokens, temperature=PROJECT["generation"]["temperature"],
                   seed=PROJECT["generation"]["seed_base"] + i, chat_template_kwargs={"enable_thinking": False})
        rec = {"unit_id": u["unit_id"], "episode_id": u["episode_id"], "status": "candidate_local", "raw": r.text,
               "direct_effects": u["direct_effects"],
               "model": {"key": key, "name": spec["name"], "quantization": spec["quantization"], "sha256": spec["sha256"],
                         "source_revision": spec["source_revision"], "runtime": spec["runtime"], "threads": threads},
               "timings": {"ttft_s": r.ttft_s, "gen_tokens": r.gen_tokens, "gen_tps": r.gen_tps, "total_s": r.total_s},
               "created": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "review": None}
        with open(out_path, "a") as f:
            f.write(json.dumps(rec, ensure_ascii=False) + "\n")

    st = farmjob.load(None)
    if st and os.path.exists(out_path):
        keep = [l for l in open(out_path) if l.strip()][: st["next"]]
        open(out_path, "w").writelines(keep)
    farmjob.work_loop(total=len(units), process=process, project=PROJECT["project"],
                      load_model=load, unload_model=unload, unit_name=lambda i: units[i]["unit_id"])


if __name__ == "__main__":
    main()
