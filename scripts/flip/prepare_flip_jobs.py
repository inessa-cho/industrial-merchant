#!/usr/bin/env python3
"""Prepare (never submit) the local-LLM job package for optional fictional-news candidate expansion.

Writes:
  data/manifests/flip/im_news_candidates.jsonl   one work unit per episode (inputs for im_news_worker.py)
  data/manifests/flip/industrial_merchant.json   project config mirroring the farm's AHF project format
  data/manifests/flip2_jobs.json                 job manifest: status, gates, observed farm state, commands

Nothing here talks to the farm. Submitting requires the owner's approval because it needs new files
deployed into the hugging-face-farm LLM home (a change to an existing system).
"""
import json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
WORLD = {"A": "Arvenia", "B": "Belvaria", "C": "Corvantis", "D": "Dalmora", "E": "Estovia", "F": "Feronica"}
ACTIVE = {1: "ABC", 2: "ABCD", 3: "ABCDE", 4: "ABCDEF"}

# Read-only snapshot taken on 2026-11-17 ~18:08 KST with `farm queue ls`, `farm mode` and the flip2 health.json.
OBSERVED = {
    "observed_at": "2026-11-17T18:08+09:00",
    "flip1": {"role": "only LLM node (Qwen3.5-4B Q4_K_M, llama.cpp) per hugging-face-farm docs/LOCAL_LLM.md",
              "mode": "secondary", "worker": "running",
              "running_job": "t14-flip1-stageA-B05-ws (AHF blind test Stage A, approved, local only)",
              "llm_concurrency": 1},
    "flip2": {"role": "low-power CPU simulation node; excluded from LLM work (Android /moderate cpuset, 4 little cores)",
              "mode": "secondary", "worker": "idle", "battery_temp_c": 24.5, "llm_home_present": False},
    "queue_totals": {"pending": 0, "running": 1, "paused": 0, "completed": 37, "failed": 7, "cancelled": 8},
}


def main():
    eps = [json.loads(l) for l in (ROOT / "data/news/episodes.jsonl").read_text().splitlines()]
    out = ROOT / "data/manifests/flip"
    out.mkdir(parents=True, exist_ok=True)
    units = []
    for e in eps:
        units.append({"unit_id": f"{e['episode_id']}-cand", "episode_id": e["episode_id"], "tier": e["tier"],
                      "factual_event_summary": e["factual_event_summary"],
                      "fictional_world": {"active_countries": [WORLD[c] for c in ACTIVE[e["tier"]]],
                                          "do_not_name": "real countries, companies or people"},
                      "direct_effects": e["direct_effects"],
                      "style": {"tone": "light, humorous, plausible industry logic", "headline_max_chars": 90, "body_lines": 3, "line_max_chars": 140},
                      "current_mac_version": {"headline": e["fictional_headline"], "body": e["fictional_body"]},
                      "n_candidates": 3})
    (out / "im_news_candidates.jsonl").write_text("".join(json.dumps(u, ensure_ascii=False) + "\n" for u in units))
    project = {"project": "industrial-merchant", "workers": ["flip1"], "language": "en", "priority": "secondary", "concurrency": 1,
               "model": {"name": "Qwen3.5-4B", "quantization": "Q4_K_M", "runtime": "llama.cpp", "key": "qwen3.5-4b-q4_k_m", "threads": 4, "ctx": 4096},
               "generation": {"max_tokens": 500, "temperature": 0.8, "seed_base": 6000, "thinking": False, "throttle_pause_s": 120},
               "session": {"max_session_minutes": 180, "min_cooldown_minutes": 30, "checkpoint_every_units": 1, "unload_model_on_pause": True,
                           "session_end_policy": "finish_current_unit", "pause_policy": "finish_current_unit"},
               "thermal_policy": {"throttle_battery_c": 35, "pause_battery_c": 40, "resume_battery_c": 33, "poll_interval_seconds": 10},
               "external_stages": {}}
    (out / "industrial_merchant.json").write_text(json.dumps(project, indent=1))
    manifest = {
        "generated_at": "2026-11-17", "file_name_note": "Named flip2_jobs.json per the content task; the target node is flip1 because Flip-2 has no LLM runtime by farm policy.",
        "purpose": "Optional expansion: 3 alternative headline/body candidates per episode from the local LLM, for editorial comparison only.",
        "status": "prepared_not_submitted",
        "owner_decision": "2026-11-17: do not submit these jobs, do not deploy a new LLM worker, do not modify the Flip Farm. The 60 Mac-authored episodes are the initial content dataset. Kept for possible future use only.",
        "why_not_submitted": [
            "Flip-2, the node named in the task, is excluded from LLM work by the farm's own policy and has no ~/farm/llm runtime; running an LLM there would change the existing system.",
            "Flip-1, the only LLM node, is busy with an approved AHF Secondary job (concurrency 1), so there is no free slot under the existing scheduler.",
            "The farm LLM worker is project-specific (ahf_worker.py loads only the AHF project config). Running Industrial Merchant work needs im_news_worker.py and a project config deployed into ~/farm/llm via `farm llm-deploy`, which changes the farm and needs the owner's approval.",
            "The 60 episodes are already complete and validated on the Mac, so nothing is blocked on this job."],
        "observed_farm_state": OBSERVED,
        "jobs": [{"job_name": "im-news-candidates-01", "node": "flip1", "class": "secondary", "project": "industrial-merchant",
                  "cpu_workers": 4, "units": len(units), "input": "data/manifests/flip/im_news_candidates.jsonl",
                  "worker": "scripts/flip/im_news_worker.py", "project_config": "data/manifests/flip/industrial_merchant.json",
                  "estimated_runtime": "about 60 units x ~2-4 min each at Qwen3.5-4B Q4_K_M speeds on flip1, i.e. 2-4 h, spread over at least two 180-minute sessions with a 30-minute cooldown",
                  "output": "candidates.jsonl (status candidate_local), collected to ~/HuggingFaceFarm/results/<job_id>/"}],
        "execution_conditions": [
            "Owner approves adding im_news_worker.py and industrial_merchant.json to the farm LLM home (farm llm-deploy).",
            "flip1 has no running or assigned job of higher priority; AHF Stage A work has drained.",
            "flip1 in Secondary mode, battery <= 35 C (start), thermal policy not in cooldown/sensor_check/fault, model registry verify OK.",
            "Only one model loaded at a time (active.json guard)."],
        "commands_after_approval": [
            "cp scripts/flip/im_news_worker.py ~/Development/hugging-face-farm/node/llm/ && cp data/manifests/flip/industrial_merchant.json ~/Development/hugging-face-farm/node/llm/projects/",
            "farm llm-deploy",
            "scp data/manifests/flip/im_news_candidates.jsonl flip1:farm/llm/inputs/",
            "farm queue submit --class secondary --project industrial-merchant --node flip1 --cpu-workers 4 -- python ~/farm/llm/im_news_worker.py --input ~/farm/llm/inputs/im_news_candidates.jsonl",
            "farm queue collect && python3 scripts/flip/review_candidates.py ~/HuggingFaceFarm/results/<job_id>/out/candidates.jsonl"],
        "adoption_policy": "Local LLM output is never adopted automatically. review_candidates.py structure-checks it; any adoption is a separate reviewed edit to scripts/news/episode_source.py followed by build_episodes.py and validate_data.py.",
    }
    (ROOT / "data/manifests/flip2_jobs.json").write_text(json.dumps(manifest, indent=1, ensure_ascii=False))
    print(f"{len(units)} units prepared; status prepared_not_submitted")


if __name__ == "__main__":
    sys.exit(main())
