#!/usr/bin/env python3
"""Stages 3-8: build commodities, countries, markets and the supply-chain graph.

Design tables below are the hand-authored game design (hand_adjusted = true). Frequency ranks,
independent event counts and supporting source IDs are computed from the committed corpus so
every commodity and edge is traceable to collected headlines.

Outputs: data/economy/commodities.json, countries.json, country_markets.json, supply_chain.json
"""
import collections, json, re, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
sys.path.insert(0, str(ROOT / "scripts/corpus"))
import lexicon as L  # noqa: E402

GEN = {"generated_at": "2026-11-17", "hand_adjusted": True}

# ---------------------------------------------------------------- commodities
# id: (category, trading_unit, base_price_credits, base_stock_units, unlock_tier, rationale)
# 1 credit is a game abstraction of roughly USD 1,000 of real-world value; values are rounded game estimates.
COMMODITIES = {
    "memory_chips": ("semiconductor", "tray lot of 2,000 DRAM/HBM chips", 42, 150, 1,
        "Blended DRAM/HBM lot; headlines in the corpus report 2026 DRAM prices roughly doubling, so the base sits above a 2025 commodity-DRAM level."),
    "logic_chips": ("semiconductor", "reel lot of 10,000 mature-node chips", 22, 260, 1,
        "Microcontrollers and power/analog chips sell for low single-digit dollars each; cheapest, highest-volume good in the game."),
    "ai_accelerators": ("ai_hardware", "crate of 8 AI accelerator cards", 240, 40, 1,
        "Data-center accelerator cards sell for tens of thousands of dollars each; scarce, high-value cargo."),
    "ai_servers": ("ai_hardware", "one 8-accelerator AI server node", 310, 24, 1,
        "Server node priced above an accelerator crate because it contains one plus memory, networking and chassis."),
    "laptops_pcs": ("electronics", "pallet of 200 laptops", 140, 80, 1,
        "Mainstream laptop near USD 700 wholesale; tracks memory costs (corpus: PC makers squeezed by DRAM prices)."),
    "battery_cells": ("battery_storage", "container of 1 MWh of lithium-ion cells", 72, 120, 1,
        "LFP/NMC cell prices near USD 70/kWh after 2024-2025 declines; storage demand reported rising in 2026."),
    "electric_vehicles": ("automotive", "car-carrier lot of 10 EVs", 350, 30, 1,
        "Average EV at about USD 35k; bulky, high-value cargo with strong tariff sensitivity."),
    "solar_panels": ("energy_infrastructure", "container of 700 solar modules (~0.4 MW)", 40, 160, 1,
        "Module prices near USD 0.10/W after overcapacity; cheap per lot, abundant in the producer country."),
    "display_panels": ("electronics", "pallet of 500 LCD/OLED display panels", 32, 200, 1,
        "Average notebook/monitor panel around USD 60; cheap per lot, abundant in panel-making countries."),
    "lithium": ("critical_minerals", "10 t lot of lithium carbonate", 150, 60, 2,
        "Carbonate near USD 15k/t; corpus shows 2026 swings (rallies, a 25% September plunge), so it is a volatile mineral."),
    "copper": ("industrial_metals", "10 t lot of copper cathode", 115, 90, 1,
        "Copper near USD 11-14k/t with record highs reported in 2026; core grid and electronics metal."),
    "steel": ("industrial_metals", "100 t lot of hot-rolled coil", 75, 200, 1,
        "Hot-rolled coil around USD 700-1,000/t depending on tariffs; bulk, low value density."),
    "crude_oil": ("energy_infrastructure", "parcel of 1,000 barrels of crude", 88, 220, 1,
        "Brent around USD 85-95/bbl in late 2026 after a war-driven spike; the most news-sensitive energy good."),
    "lng": ("energy_infrastructure", "cargo slice of 10,000 MMBtu of LNG", 120, 120, 1,
        "Asian spot LNG roughly USD 12/MMBtu in calm markets, with 2026 spikes above USD 25 reported."),
    "industrial_robots": ("robotics", "lot of 4 robot arms with controllers", 200, 35, 1,
        "Six-axis arm with controller near USD 50k; the most frequent robotics good in the corpus."),
    "tungsten_antimony": ("critical_minerals", "1 t lot of tungsten concentrate / antimony ingot", 58, 45, 2,
        "Minor metals whose prices jumped under export controls; corpus mining headlines cover new supply projects outside the dominant producer."),
    "rare_earth_magnets": ("critical_minerals", "1 t lot of NdFeB permanent magnets", 85, 50, 2,
        "NdFeB magnets tens of USD per kg; corpus reports large price gaps between supply regions, so it is scarce and volatile."),
    "nickel": ("critical_minerals", "10 t lot of class-1 nickel", 160, 60, 3,
        "Nickel near USD 15-16k/t, weak versus copper; supply driven by output cuts in one producer region."),
    "wind_turbines": ("energy_infrastructure", "one turbine blade set (3 blades)", 380, 12, 3,
        "A blade set for a multi-MW turbine costs several hundred thousand USD; bulky, project-driven cargo."),
    "coal": ("energy_infrastructure", "bulk lot of 1,000 t of thermal coal", 110, 160, 3,
        "Seaborne thermal coal near USD 100-120/t; corpus headlines report tight supply in a major exporter and swings with gas prices."),
    "humanoid_robots": ("robotics", "one humanoid robot", 120, 18, 4,
        "Early commercial humanoids priced around USD 100k+; corpus shows high hype but thin orders, so it is speculative."),
    "chipmaking_equipment": ("semiconductor", "chip-tool subsystem module", 520, 10, 4,
        "Represents a deposition/etch tool module (~USD 0.5M); most expensive, lowest-stock good; export-control sensitive."),
    "power_transformers": ("energy_infrastructure", "lot of 10 distribution transformers", 400, 15, 4,
        "Transformer lead times reported above 30 months in 2026; expensive and scarce in importing markets."),
    "construction_machinery": ("industrial_machinery", "one 20-30 t hydraulic excavator", 230, 20, 4,
        "Mid-size excavator near USD 200-250k; demand tied to construction, mining and steel prices."),
}

# ---------------------------------------------------------------- countries
COUNTRIES = [
    {"country_id": "A", "name": "Wafervale", "unlock_day": 1, "unlock_tier": 1,
     "theme": "Mountainous island republic that runs on clean rooms and night-shift coffee.",
     "real_world_analogues": "Production/export structure modelled loosely on East Asian chip and electronics exporters (foundry, memory, ODM server assembly); energy and minerals almost entirely imported.",
     "specialization": ["semiconductor", "ai_hardware", "electronics"]},
    {"country_id": "B", "name": "Kilnmark", "unlock_day": 1, "unlock_tier": 1,
     "theme": "Continental factory state whose skyline is mostly cranes.",
     "real_world_analogues": "Modelled loosely on large-scale manufacturing economies: batteries, solar, EVs, steel, consumer electronics assembly and robot output; imports energy and advanced chips.",
     "specialization": ["battery_storage", "energy_infrastructure", "automotive", "industrial_metals", "electronics", "robotics"]},
    {"country_id": "C", "name": "Westhaven Union", "unlock_day": 1, "unlock_tier": 1,
     "theme": "Federation of data-center deserts and shale plains with an insatiable appetite for gadgets.",
     "real_world_analogues": "Modelled loosely on large consumer markets that design AI chips, produce oil, LNG and copper, and import consumer electronics, batteries, steel and solar under tariffs.",
     "specialization": ["ai_hardware", "energy_infrastructure", "data_center"]},
    {"country_id": "D", "name": "Lodestone Republic", "unlock_day": 31, "unlock_tier": 2,
     "theme": "Copper-belt and salt-flat nation where the ministers wear hard hats to dinner.",
     "real_world_analogues": "Composite of mineral exporters (copper, lithium, cobalt, nickel, rare earths) that import manufactured goods and fuel.",
     "specialization": ["critical_minerals", "industrial_metals"]},
    {"country_id": "E", "name": "Monsoon Straits", "unlock_day": 41, "unlock_tier": 3,
     "theme": "Archipelago of nickel smelters, coal jetties, optics clean rooms and one very busy LNG terminal.",
     "real_world_analogues": "Composite of Southeast Asian resource and assembly economies: laterite nickel smelting, thermal coal exports, LNG, optical-module and chip back-end assembly, handset assembly; imports AI servers and EVs.",
     "specialization": ["critical_minerals", "energy_infrastructure", "telecommunications", "electronics"]},
    {"country_id": "F", "name": "Gearhold", "unlock_day": 51, "unlock_tier": 4,
     "theme": "Precision-engineering confederation that apologises to its machines before switching them off.",
     "real_world_analogues": "Composite of European and Japanese precision-machinery exporters: chip tools, robots, humanoids, grid equipment and cars; imports energy and minerals.",
     "specialization": ["industrial_machinery", "robotics", "semiconductor", "energy_infrastructure", "automotive"]},
]

# (country, commodity): (role, base_k, available_from_tier, note)
MARKETS = {
    "A": {
        "memory_chips": ("producer", 0.80, 1, "home of the memory fabs"),
        "logic_chips": ("producer", 0.83, 1, "foundry capital"),
        "ai_accelerators": ("exporter_hub", 0.90, 1, "accelerators are fabbed and packaged here"),
        "ai_servers": ("exporter_hub", 0.91, 1, "ODM server assembly"),
        "display_panels": ("producer", 0.82, 1, "OLED panel makers"),
        "laptops_pcs": ("balanced", 1.00, 1, ""),
        "battery_cells": ("importer", 1.08, 1, ""),
        "electric_vehicles": ("balanced", 0.99, 1, "one national EV champion"),
        "copper": ("importer", 1.13, 1, ""),
        "steel": ("exporter_hub", 0.93, 1, "integrated mills"),
        "crude_oil": ("scarce_importer", 1.22, 1, "imports every barrel"),
        "lng": ("scarce_importer", 1.24, 1, "imports every molecule"),
        "industrial_robots": ("exporter_hub", 0.92, 1, "highest robot density in the world"),
        "lithium": ("importer", 1.14, 2, "cell makers start buying once Lodestone opens"),
        "rare_earth_magnets": ("importer", 1.15, 2, ""),
        "tungsten_antimony": ("importer", 1.16, 2, "fabs need tungsten for contacts"),
        "nickel": ("importer", 1.12, 3, ""),
        "coal": ("importer", 1.12, 3, "coal-fired backup plants"),
        "wind_turbines": ("importer", 1.10, 3, "offshore wind build-out"),
        "chipmaking_equipment": ("scarce_importer", 1.20, 4, "fabs queue for tools"),
    },
    "B": {
        "memory_chips": ("balanced", 1.00, 1, "assembly lines consume memory"),
        "logic_chips": ("exporter_hub", 0.92, 1, "mature-node volume"),
        "ai_accelerators": ("scarce_importer", 1.27, 1, "export controls keep accelerators scarce"),
        "ai_servers": ("balanced", 1.02, 1, ""),
        "display_panels": ("producer", 0.80, 1, "LCD capacity glut"),
        "laptops_pcs": ("producer", 0.80, 1, ""),
        "battery_cells": ("producer", 0.78, 1, "dominant cell maker"),
        "electric_vehicles": ("producer", 0.80, 1, "price-war EV makers"),
        "solar_panels": ("producer", 0.76, 1, "module overcapacity"),
        "copper": ("importer", 1.10, 1, "smelters import concentrate"),
        "steel": ("producer", 0.78, 1, "half the world's steel"),
        "crude_oil": ("importer", 1.12, 1, ""),
        "lng": ("importer", 1.12, 1, ""),
        "industrial_robots": ("producer", 0.86, 1, "largest robot builder"),
        "lithium": ("exporter_hub", 0.92, 2, "refines Lodestone ore"),
        "rare_earth_magnets": ("exporter_hub", 0.90, 2, "magnet exports resume under licences"),
        "tungsten_antimony": ("exporter_hub", 0.88, 2, "dominant refiner, licence-gated"),
        "nickel": ("exporter_hub", 0.95, 3, "refines Straits ore"),
        "coal": ("importer", 1.10, 3, ""),
        "wind_turbines": ("exporter_hub", 0.88, 3, "giant turbine makers"),
        "humanoid_robots": ("exporter_hub", 0.90, 4, "mass-produced humanoids"),
        "chipmaking_equipment": ("scarce_importer", 1.28, 4, "tool imports restricted"),
        "power_transformers": ("exporter_hub", 0.92, 4, ""),
        "construction_machinery": ("exporter_hub", 0.90, 4, ""),
    },
    "C": {
        "memory_chips": ("importer", 1.12, 1, "hyperscalers buy everything"),
        "logic_chips": ("importer", 1.10, 1, ""),
        "ai_accelerators": ("balanced", 0.99, 1, "designs the chips, does not fab them"),
        "ai_servers": ("importer", 1.13, 1, "data-center build-out"),
        "display_panels": ("importer", 1.14, 1, ""),
        "laptops_pcs": ("importer", 1.12, 1, ""),
        "battery_cells": ("importer", 1.15, 1, "grid storage boom, tariffs"),
        "electric_vehicles": ("importer", 1.16, 1, "tariff-walled"),
        "solar_panels": ("scarce_importer", 1.22, 1, "tariffs on modules"),
        "copper": ("producer", 0.88, 1, "domestic mines"),
        "steel": ("importer", 1.15, 1, "tariffs"),
        "crude_oil": ("producer", 0.84, 1, "shale fields"),
        "lng": ("producer", 0.82, 1, "export terminals"),
        "industrial_robots": ("importer", 1.12, 1, "reshoring factories"),
        "lithium": ("balanced", 1.00, 2, "small domestic output"),
        "rare_earth_magnets": ("scarce_importer", 1.25, 2, "defense and EV demand"),
        "tungsten_antimony": ("scarce_importer", 1.24, 2, "defense stockpiling"),
        "coal": ("producer", 0.86, 3, "coal export terminals"),
        "wind_turbines": ("importer", 1.14, 3, ""),
        "humanoid_robots": ("importer", 1.18, 4, ""),
        "chipmaking_equipment": ("balanced", 1.00, 4, "domestic tool makers"),
        "power_transformers": ("scarce_importer", 1.26, 4, "30-month lead times"),
        "construction_machinery": ("balanced", 0.98, 4, ""),
    },
    "D": {
        "lithium": ("producer", 0.78, 2, "salt flats and spodumene"),
        "copper": ("producer", 0.80, 2, "copper belt"),
        "rare_earth_magnets": ("producer", 0.80, 2, "new magnet plants"),
        "tungsten_antimony": ("producer", 0.78, 2, "new tungsten and antimony mines"),
        "steel": ("importer", 1.10, 2, ""),
        "solar_panels": ("importer", 1.12, 2, "mine-site solar"),
        "battery_cells": ("balanced", 1.02, 2, "first local gigafactory"),
        "crude_oil": ("importer", 1.14, 2, "mining fleets run on diesel"),
        "electric_vehicles": ("importer", 1.15, 2, ""),
        "laptops_pcs": ("importer", 1.15, 2, ""),
        "coal": ("producer", 0.84, 3, "coal exports start with the Straits trade"),
        "construction_machinery": ("importer", 1.15, 4, "mine fleets"),
    },
    "E": {
        "nickel": ("producer", 0.78, 3, "laterite smelters"),
        "coal": ("producer", 0.80, 3, "coal jetties"),
        "wind_turbines": ("producer", 0.82, 3, "tower and blade factories"),
        "lng": ("producer", 0.80, 3, ""),
        "crude_oil": ("exporter_hub", 0.92, 3, "storage and blending hub"),
        "logic_chips": ("exporter_hub", 0.93, 3, "back-end packaging"),
        "display_panels": ("exporter_hub", 0.92, 3, "module assembly"),
        "ai_servers": ("importer", 1.14, 3, "sovereign AI campuses"),
        "electric_vehicles": ("importer", 1.12, 3, ""),
        "copper": ("importer", 1.10, 3, ""),
        "steel": ("balanced", 1.00, 3, ""),
        "power_transformers": ("importer", 1.12, 4, ""),
        "construction_machinery": ("importer", 1.12, 4, ""),
    },
    "F": {
        "chipmaking_equipment": ("producer", 0.78, 4, "lithography and etch tools"),
        "humanoid_robots": ("producer", 0.80, 4, ""),
        "power_transformers": ("producer", 0.82, 4, ""),
        "construction_machinery": ("producer", 0.80, 4, ""),
        "industrial_robots": ("producer", 0.80, 4, ""),
        "wind_turbines": ("exporter_hub", 0.90, 4, "offshore wind pioneers"),
        "electric_vehicles": ("exporter_hub", 0.95, 4, "premium carmakers"),
        "steel": ("balanced", 1.00, 4, ""),
        "lng": ("scarce_importer", 1.20, 4, "no domestic gas"),
        "crude_oil": ("importer", 1.12, 4, ""),
        "rare_earth_magnets": ("importer", 1.14, 4, ""),
        "memory_chips": ("importer", 1.10, 4, ""),
        "battery_cells": ("importer", 1.10, 4, ""),
        "nickel": ("importer", 1.10, 4, ""),
        "coal": ("importer", 1.08, 4, ""),
        "tungsten_antimony": ("importer", 1.12, 4, "tool-steel and carbide makers"),
    },
}
ROLE_STOCK = {"producer": 1.6, "exporter_hub": 1.2, "balanced": 0.9, "importer": 0.5, "scarce_importer": 0.25}
ROLE_FLOW = {"producer": "export", "exporter_hub": "export", "balanced": None, "importer": "import", "scarce_importer": "import"}

# ---------------------------------------------------------------- supply chain
# (source, target, type, weight, confidence, rationale, evidence keywords for source lookup)
EDGES = [
    ("memory_chips", "ai_servers", "component_dependency", 0.22, "high", "HBM and DRAM are a large share of AI server bill of materials.", ["memory_chips", "ai_servers"]),
    ("memory_chips", "laptops_pcs", "component_dependency", 0.16, "high", "Corpus headlines report DRAM price doubling squeezing PC makers.", ["memory_chips", "laptops_pcs"]),
    ("ai_accelerators", "ai_servers", "component_dependency", 0.28, "high", "Accelerators are the single largest AI server component.", ["ai_accelerators", "ai_servers"]),
    ("ai_accelerators", "memory_chips", "shared_demand_driver", 0.10, "medium", "Each accelerator ships with stacks of HBM, so accelerator demand pulls memory.", ["ai_accelerators", "memory_chips"]),
    ("logic_chips", "electric_vehicles", "component_dependency", 0.12, "high", "Mature-node microcontrollers and power chips gate vehicle output.", ["logic_chips", "electric_vehicles"]),
    ("logic_chips", "laptops_pcs", "component_dependency", 0.10, "high", "CPUs and controllers are core PC components.", ["logic_chips", "laptops_pcs"]),
    ("logic_chips", "industrial_robots", "component_dependency", 0.06, "medium", "Motion controllers and drives rely on mature-node chips.", ["logic_chips", "industrial_robots"]),
    ("chipmaking_equipment", "memory_chips", "production_bottleneck", 0.08, "medium", "Tool availability limits new memory capacity.", ["chipmaking_equipment", "memory_chips"]),
    ("chipmaking_equipment", "logic_chips", "production_bottleneck", 0.08, "medium", "Tool availability limits foundry capacity.", ["chipmaking_equipment", "logic_chips"]),
    ("chipmaking_equipment", "ai_accelerators", "production_bottleneck", 0.08, "medium", "Advanced-node and packaging tools gate accelerator supply.", ["chipmaking_equipment", "ai_accelerators"]),
    ("ai_servers", "power_transformers", "shared_demand_driver", 0.10, "medium", "Data-center build-outs drive transformer orders and lead times.", ["ai_servers", "power_transformers"]),
    ("ai_servers", "copper", "shared_demand_driver", 0.04, "low", "Data centers add copper demand for power and cabling.", ["ai_servers", "copper"]),
    ("power_transformers", "ai_servers", "complement_demand_drag", -0.05, "low", "When grid equipment is scarce or dear, data-center projects slip and server demand cools.", ["power_transformers", "ai_servers"]),
    ("copper", "power_transformers", "raw_material_dependency", 0.16, "high", "Transformer windings are copper-intensive.", ["copper", "power_transformers"]),
    ("copper", "electric_vehicles", "raw_material_dependency", 0.05, "medium", "EVs use several times more copper than combustion cars.", ["copper", "electric_vehicles"]),
    ("copper", "battery_cells", "raw_material_dependency", 0.04, "low", "Copper foil is the anode current collector.", ["copper", "battery_cells"]),
    ("copper", "construction_machinery", "shared_demand_driver", 0.04, "low", "High copper prices fund mine expansion and heavy-equipment orders.", ["copper", "construction_machinery"]),
    ("lithium", "battery_cells", "raw_material_dependency", 0.20, "high", "Lithium salts are the key cathode and electrolyte input.", ["lithium", "battery_cells"]),
    ("nickel", "battery_cells", "raw_material_dependency", 0.09, "medium", "High-nickel cathodes link nickel to cell costs.", ["nickel", "battery_cells"]),
    ("nickel", "steel", "raw_material_dependency", 0.05, "medium", "Stainless steel is the largest nickel use.", ["nickel", "steel"]),
    ("battery_cells", "electric_vehicles", "component_dependency", 0.18, "high", "The battery pack is the largest EV cost item.", ["battery_cells", "electric_vehicles"]),
    ("battery_cells", "humanoid_robots", "component_dependency", 0.05, "low", "Humanoids carry battery packs.", ["battery_cells", "humanoid_robots"]),
    ("battery_cells", "solar_panels", "complement_demand_drag", -0.04, "low", "Dearer storage batteries delay solar-plus-storage projects, cooling module demand.", ["battery_cells", "solar_panels"]),
    ("solar_panels", "battery_cells", "shared_demand_driver", 0.04, "low", "Solar build-outs bundle storage batteries.", ["solar_panels", "battery_cells"]),
    ("rare_earth_magnets", "electric_vehicles", "component_dependency", 0.08, "high", "Traction motors use NdFeB magnets; magnet shortages idled car plants.", ["rare_earth_magnets", "electric_vehicles"]),
    ("rare_earth_magnets", "industrial_robots", "component_dependency", 0.09, "medium", "Servo motors in robot joints use permanent magnets.", ["rare_earth_magnets", "industrial_robots"]),
    ("rare_earth_magnets", "humanoid_robots", "component_dependency", 0.12, "medium", "Humanoids use dozens of magnet-based actuators.", ["rare_earth_magnets", "humanoid_robots"]),
    ("steel", "power_transformers", "raw_material_dependency", 0.07, "medium", "Grain-oriented electrical steel forms transformer cores.", ["steel", "power_transformers"]),
    ("steel", "industrial_robots", "raw_material_dependency", 0.04, "low", "Robot structures and bases use steel castings.", ["steel", "industrial_robots"]),
    ("steel", "construction_machinery", "raw_material_dependency", 0.08, "medium", "Excavator booms, frames and tracks are steel-heavy.", ["steel", "construction_machinery"]),
    ("coal", "steel", "raw_material_dependency", 0.08, "medium", "Coking coal feeds blast furnaces; coal price swings move steel costs.", ["coal", "steel"]),
    ("lng", "coal", "substitute", 0.10, "medium", "Utilities switch from gas to coal when LNG spikes, lifting coal prices.", ["lng", "coal"]),
    ("coal", "lng", "substitute", 0.05, "low", "Expensive coal pushes some generation back to gas.", ["coal", "lng"]),
    ("crude_oil", "lng", "energy_dependency", 0.10, "medium", "Many long-term LNG contracts are oil-indexed.", ["crude_oil", "lng"]),
    ("lng", "steel", "energy_dependency", 0.03, "low", "Gas-based reheating and DRI raise steel costs when gas spikes.", ["lng", "steel"]),
    ("display_panels", "laptops_pcs", "component_dependency", 0.08, "high", "The panel is one of the costliest laptop components.", ["display_panels", "laptops_pcs"]),
    ("logic_chips", "display_panels", "component_dependency", 0.05, "medium", "Display driver ICs and timing controllers are mature-node chips.", ["logic_chips", "display_panels"]),
    ("tungsten_antimony", "solar_panels", "raw_material_dependency", 0.04, "low", "Antimony is used in solar glass.", ["tungsten_antimony", "solar_panels"]),
    ("tungsten_antimony", "construction_machinery", "raw_material_dependency", 0.04, "low", "Tungsten carbide wear parts and cutting edges.", ["tungsten_antimony", "construction_machinery"]),
    ("tungsten_antimony", "logic_chips", "raw_material_dependency", 0.03, "low", "Tungsten fills chip contacts and vias.", ["tungsten_antimony", "logic_chips"]),
    ("steel", "wind_turbines", "raw_material_dependency", 0.10, "high", "Towers and nacelle frames are steel-heavy.", ["steel", "wind_turbines"]),
    ("copper", "wind_turbines", "raw_material_dependency", 0.05, "medium", "Generators and array cables use copper.", ["copper", "wind_turbines"]),
    ("rare_earth_magnets", "wind_turbines", "component_dependency", 0.07, "medium", "Direct-drive generators use permanent magnets.", ["rare_earth_magnets", "wind_turbines"]),
    ("wind_turbines", "power_transformers", "shared_demand_driver", 0.05, "low", "Wind farm grid connections need step-up transformers.", ["wind_turbines", "power_transformers"]),
    ("humanoid_robots", "industrial_robots", "substitute", 0.04, "low", "Humanoids compete for some factory tasks, so their price moves spill over to conventional robots.", ["humanoid_robots", "industrial_robots"]),
]


def main():
    arts = [json.loads(l) for l in (ROOT / "data/corpus/articles.jsonl").read_text().splitlines()]
    clus = {c["event_cluster_id"]: c for c in map(json.loads, (ROOT / "data/corpus/event_clusters.jsonl").read_text().splitlines())}
    stats = json.loads((ROOT / "data/corpus/frequency_stats.json").read_text())["commodities"]
    ranked = sorted(stats, key=lambda k: -stats[k]["source_balanced_share"])
    rank = {k: i + 1 for i, k in enumerate(ranked)}

    def evidence(cids, n=4):
        """Best supporting event clusters: headline mentions of all ids, multi-source first, most recent first."""
        cands = []
        for a in arts:
            if all(c in a["mentioned_commodities"] for c in cids):
                c = clus[a["event_cluster_id"]]
                head = all(x in a["commodities_in_headline"] for x in cids)
                cands.append((head, c["source_count"], a["access_mode"] == "search_metadata_only", a["published_at"] or "", c["event_cluster_id"]))
        out = []
        for *_, e in sorted(cands, reverse=True):
            if e not in out:
                out.append(e)
        return out[:n]

    aliases = {}
    for cid, (_, _, rx) in L.COMMODITIES.items():
        parts = [re.sub(r"\\b|\(\?.*?\)|\?|\\", "", p).replace("[- ]", "-").replace("(s)", "s") for p in rx.split("|")]
        aliases[cid] = [p for p in dict.fromkeys(parts) if p and not re.search(r"[\[\]()]", p)][:10]

    coms = []
    for cid, (cat, unit, price, stock, tier, why) in COMMODITIES.items():
        sup = evidence([cid])
        coms.append({"commodity_id": cid, "display_name": L.COMMODITIES[cid][0], "category": cat, "aliases": aliases[cid],
                     "frequency_rank": rank[cid], "independent_event_count": stats[cid]["independent_event_count"],
                     "article_mentions": stats[cid]["article_mentions"], "source_balanced_share": stats[cid]["source_balanced_share"],
                     "trading_unit": unit, "estimated_base_price": price, "estimated_base_stock": stock, "unlock_tier": tier,
                     "supporting_source_ids": sup, "estimation_rationale": why + " Game-scale estimate (1 credit ~ USD 1,000), not a market quote."})
    meta = dict(GEN, pipeline_stage="Stages 3-4, 6-7 - commodity selection, trade units, base prices and stock",
                price_unit="credits (game currency; 1 credit is roughly USD 1,000 of real-world value, rounded)",
                selection_note="See reports/COMMODITY_RANKING.md for the candidate ranking and selection reasoning.")
    (ROOT / "data/economy/commodities.json").write_text(json.dumps({"schema_version": "1.0", **meta, "commodities": coms}, indent=1, ensure_ascii=False))

    ctrs = []
    for c in COUNTRIES:
        m = MARKETS[c["country_id"]]
        ctrs.append({**c, "sells": sorted(m), "exports": sorted(k for k, v in m.items() if ROLE_FLOW[v[0]] == "export"),
                     "imports": sorted(k for k, v in m.items() if ROLE_FLOW[v[0]] == "import"),
                     "market_count_at_unlock": sum(1 for v in m.values() if v[2] <= c["unlock_tier"])})
    (ROOT / "data/economy/countries.json").write_text(json.dumps({"schema_version": "1.0", **GEN, "pipeline_stage": "Stage 5 - country design",
        "note": "Fictional countries; no real country names are used. 'sells' lists every commodity the country ever trades; per-market availability is in country_markets.json (available_from_tier).",
        "countries": ctrs}, indent=1, ensure_ascii=False))

    P = {c["commodity_id"]: c for c in coms}
    mk = []
    for cty, m in MARKETS.items():
        for cid, (role, k, avail, note) in sorted(m.items()):
            mk.append({"country_id": cty, "commodity_id": cid, "role": role, "base_k": k, "available_from_tier": avail,
                       "base_stock": int(round(P[cid]["estimated_base_stock"] * ROLE_STOCK[role])),
                       "base_local_price": round(P[cid]["estimated_base_price"] * k, 1), "note": note})
    (ROOT / "data/economy/country_markets.json").write_text(json.dumps({"schema_version": "1.0", **GEN, "pipeline_stage": "Stages 5-7 - market coefficients and base inventory",
        "formulas": {"base_stock": "round(commodity.estimated_base_stock x role multiplier)", "role_multipliers": ROLE_STOCK,
                     "base_local_price": "commodity.estimated_base_price x base_k (illustrative; engine applies K to P[i,t])"},
        "markets": mk}, indent=1, ensure_ascii=False))

    edges = []
    for s, t, typ, w, conf, why, keys in EDGES:
        edges.append({"source_commodity_id": s, "target_commodity_id": t, "relationship_type": typ, "signed_weight": w,
                      "rationale": why + " Weight is a game heuristic, not an estimated elasticity.",
                      "supporting_source_ids": evidence(keys, 3) or evidence([s], 1) + evidence([t], 1), "confidence": conf})
    (ROOT / "data/economy/supply_chain.json").write_text(json.dumps({"schema_version": "1.0", **GEN, "pipeline_stage": "Stage 8 - supply-chain graph",
        "convention": "Edge source -> target means W[target, source] = signed_weight in s[i,t] = sum_j W[i,j] x d[j,t]. One propagation step.",
        "edges": edges}, indent=1, ensure_ascii=False))
    print(f"{len(coms)} commodities, {len(ctrs)} countries, {len(mk)} markets, {len(edges)} edges")
    print("supporting evidence missing:", [c["commodity_id"] for c in coms if not c["supporting_source_ids"]],
          [f"{e['source_commodity_id']}->{e['target_commodity_id']}" for e in edges if not e["supporting_source_ids"]])


if __name__ == "__main__":
    main()
