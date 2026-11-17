#!/usr/bin/env python3
"""Stage 3: rank candidate commodities and select the tradable list.

Rule (documented in reports/COMMODITY_RANKING.md):
  1. Exclude candidates that are not cargo a trader can buy and resell (transport capacity, aircraft).
  2. Eligibility floor: >= 10 independent events and >= 4 distinct outlets.
  3. Walk candidates in order of source_balanced_share; accept while the category cap allows,
     until TARGET goods are selected.
  4. Stability: repeat the selection leaving out one outlet at a time; report how often each pick survives.

Output: data/economy/commodity_ranking.json
"""
import collections, json, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/corpus"))
import lexicon as L  # noqa: E402

TARGET = 24
MIN_EVENTS, MIN_SOURCES = 10, 4
EXCLUDED = {
    "marine_vessels": "Ships stand for transport capacity; in the game the player's own ship is the transport system, not cargo.",
    "shipping_containers": "News mentions are about freight rates and box capacity (a transport service), not containers traded as goods.",
    "aircraft_engines": "Aerospace capital goods sold by long-term contract, outside the bulk/industrial cargo scope.",
}
GROUP = {
    "memory_chips": "semiconductor", "logic_chips": "semiconductor", "chipmaking_equipment": "semiconductor", "silicon_wafers": "semiconductor",
    "ai_accelerators": "ai_hardware", "ai_servers": "ai_hardware",
    "laptops_pcs": "electronics", "smartphones": "electronics", "display_panels": "electronics", "printed_circuit_boards": "electronics",
    "optical_transceivers": "telecom", "fiber_optic_cable": "telecom", "telecom_equipment": "telecom",
    "battery_cells": "battery", "cathode_materials": "battery",
    "electric_vehicles": "automotive", "auto_parts": "automotive", "tires_rubber": "automotive",
    "lithium": "critical_minerals", "cobalt": "critical_minerals", "nickel": "critical_minerals", "rare_earth_magnets": "critical_minerals",
    "gallium_germanium": "critical_minerals", "tungsten_antimony": "critical_minerals", "graphite": "critical_minerals",
    "copper": "industrial_metals", "aluminum": "industrial_metals", "steel": "industrial_metals", "iron_ore": "industrial_metals", "zinc_tin": "industrial_metals",
    "industrial_robots": "robotics", "humanoid_robots": "robotics", "servo_motors": "robotics",
    "machine_tools": "machinery", "construction_machinery": "machinery", "bearings": "machinery",
    "crude_oil": "energy_fuels", "lng": "energy_fuels", "refined_fuels": "energy_fuels", "coal": "energy_fuels", "uranium": "energy_fuels", "hydrogen": "energy_fuels",
    "solar_panels": "power_equipment", "wind_turbines": "power_equipment", "power_transformers": "power_equipment", "gas_turbines": "power_equipment",
    "specialty_gases": "chemicals", "fertilizer": "chemicals", "polysilicon": "chemicals",
    "marine_vessels": "transport", "shipping_containers": "transport", "aircraft_engines": "aerospace",
}
CAP = {"semiconductor": 3, "ai_hardware": 2, "electronics": 2, "telecom": 1, "battery": 1, "automotive": 1, "critical_minerals": 4,
       "industrial_metals": 2, "robotics": 2, "machinery": 1, "energy_fuels": 3, "power_equipment": 3, "chemicals": 1}


def stats_from(arts, drop=None):
    arts = [a for a in arts if a["source_id"] != drop]
    src_events = collections.defaultdict(set)
    for a in arts:
        src_events[a["source_id"]].add(a["event_cluster_id"])
    out = {}
    for cid in L.COMMODITIES:
        hit = [a for a in arts if cid in a["mentioned_commodities"]]
        per = collections.defaultdict(set)
        for a in hit:
            per[a["source_id"]].add(a["event_cluster_id"])
        share = sum(len(per.get(s, ())) / len(e) for s, e in src_events.items()) / max(1, len(src_events))
        out[cid] = {"share": share, "events": len({a["event_cluster_id"] for a in hit}), "sources": len(per), "articles": len(hit)}
    return out


def select(st):
    order = sorted(st, key=lambda c: -st[c]["share"])
    used, picked, notes = collections.Counter(), [], {}
    for c in order:
        g = GROUP[c]
        if c in EXCLUDED:
            notes[c] = "excluded: " + EXCLUDED[c]
        elif st[c]["events"] < MIN_EVENTS or st[c]["sources"] < MIN_SOURCES:
            notes[c] = f"below evidence floor ({st[c]['events']} events, {st[c]['sources']} outlets)"
        elif len(picked) >= TARGET:
            notes[c] = "eligible, below the selection cut"
        elif used[g] >= CAP[g]:
            notes[c] = f"category cap reached ({g} <= {CAP[g]})"
        else:
            used[g] += 1
            picked.append(c)
            notes[c] = "selected"
    return order, picked, notes


def main():
    arts = [json.loads(l) for l in (ROOT / "data/corpus/articles.jsonl").read_text().splitlines()]
    st = stats_from(arts)
    order, picked, notes = select(st)
    sources = sorted({a["source_id"] for a in arts})
    survive = collections.Counter()
    for s in sources:
        survive.update(select(stats_from(arts, drop=s))[1])
    rows = []
    for rank, c in enumerate(order, 1):
        rows.append({"rank": rank, "commodity_id": c, "display_name": L.COMMODITIES[c][0], "group": GROUP[c],
                     "source_balanced_share": round(st[c]["share"], 5), "independent_event_count": st[c]["events"],
                     "article_mentions": st[c]["articles"], "source_diversity": st[c]["sources"],
                     "decision": notes[c], "leave_one_source_out_selected": f"{survive[c]}/{len(sources)}"})
    doc = {"generated_at": "2026-11-17", "pipeline_stage": "Stage 3 - commodity ranking and selection",
           "rule": {"target_count": TARGET, "min_independent_events": MIN_EVENTS, "min_sources": MIN_SOURCES,
                    "category_caps": CAP, "excluded": EXCLUDED, "ordering": "source_balanced_share (see frequency_stats.json)"},
           "selected": picked, "candidates": rows}
    (ROOT / "data/economy/commodity_ranking.json").write_text(json.dumps(doc, indent=1, ensure_ascii=False))
    for r in rows[:40]:
        print(f"{r['rank']:2} {r['commodity_id']:24} {r['source_balanced_share']:.4f} ev={r['independent_event_count']:4} src={r['source_diversity']:2} "
              f"loso={r['leave_one_source_out_selected']:6} {r['decision'][:60]}")
    print("selected:", len(picked), picked)


if __name__ == "__main__":
    main()
