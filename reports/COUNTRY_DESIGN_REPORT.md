# Country Design Report

Generated from [countries.json](../data/economy/countries.json) and [country_markets.json](../data/economy/country_markets.json) (`scripts/economy/build_economy.py`). Proposal for `OP-DATA-07`, `OP-DATA-08` and the base values of `OP-ECON-05/06`.

## Design rules

- Six fictional countries; no real country names. Each is a composite modelled loosely on real production and trade patterns; real scale is not reproduced.
- Market coefficient K is per (country, good), set from the market's role: producer 0.76-0.88, exporter hub 0.88-0.96, balanced 0.96-1.04, importer 1.06-1.16, scarce importer 1.17-1.28.
- Base stock = the good's base stock x a role multiplier (producer 1.6, exporter_hub 1.2, balanced 0.9, importer 0.5, scarce_importer 0.25).
- A market can have `available_from_tier` later than its country's unlock: early countries start trading a mineral only once the mining country opens. This keeps rule 4 below.
- Validated rules: (1) countries are exactly A-F with the spec's unlock days; (2) no two countries sell the same list; (3) every good has a base-K spread of at least 0.08 when it unlocks; (4) no good is open in any market before at least two markets trade it, so there is never a good you can buy but nowhere to sell, and no tier-1 good depends on a locked country; (5) every active country has at least 6 open markets in every tier.

## Unlock progression

| Tier | Active countries | Tradable goods | New goods this tier |
|---|---|---|---|
| 1 | A, B, C | 14 | AI Accelerator Chips, AI Servers, Battery Cells, Copper, Crude Oil, Display Panels, Electric Vehicles, Industrial Robots, Laptops & PCs, LNG, Logic Chips, Memory Chips, Solar Panels, Steel |
| 2 | A, B, C, D | 17 | Lithium, Rare Earth Magnets, Tungsten & Antimony |
| 3 | A, B, C, D, E | 20 | Thermal Coal, Nickel, Wind Turbines |
| 4 | A, B, C, D, E, F | 24 | Chipmaking Equipment, Construction Machinery, Humanoid Robots, Power Transformers |

## Alignment with the confirmed rules

- **Registered commodities (OP-GAME-07).** `countries.json` `sells` is each country's fixed registered list. Some registered markets open only from a later tier (`available_from_tier`): for example Wafervale registers lithium but starts trading it when Lodestone unlocks. **This is a design addition that needs owner sign-off**, because GAME_SPEC §5 describes a fixed list without timing. If it is rejected, those markets must either open from day 1 (moving those goods to tier 1) or be removed.
- **Final valuation (OP-EVAL-01).** T(i) is the registered list. Every market is open on Day 60, so all of T(i) has a Day-60 price.
- **Per-pair coefficients (OP-ECON-05).** `base_k` is K0[i,c] for each registered pair only.

## Opening spreads for each good

The cheapest and dearest base K among open markets when the good unlocks (daily K variation and news move these):

| Tier | Good | Cheapest | Dearest | Spread |
|---|---|---|---|---|
| 1 | AI Accelerator Chips | A (0.9) | B (1.27) | +41% |
| 1 | AI Servers | A (0.91) | C (1.13) | +24% |
| 1 | Battery Cells | B (0.78) | C (1.15) | +47% |
| 1 | Copper | C (0.88) | A (1.13) | +28% |
| 1 | Crude Oil | C (0.84) | A (1.22) | +45% |
| 1 | Display Panels | B (0.8) | C (1.14) | +42% |
| 1 | Electric Vehicles | B (0.8) | C (1.16) | +45% |
| 1 | Industrial Robots | B (0.86) | C (1.12) | +30% |
| 1 | Laptops & PCs | B (0.8) | C (1.12) | +40% |
| 1 | LNG | C (0.82) | A (1.24) | +51% |
| 1 | Logic Chips | A (0.83) | C (1.1) | +33% |
| 1 | Memory Chips | A (0.8) | C (1.12) | +40% |
| 1 | Solar Panels | B (0.76) | C (1.22) | +61% |
| 1 | Steel | B (0.78) | C (1.15) | +47% |
| 2 | Lithium | D (0.78) | A (1.14) | +46% |
| 2 | Rare Earth Magnets | D (0.8) | C (1.25) | +56% |
| 2 | Tungsten & Antimony | D (0.78) | C (1.24) | +59% |
| 3 | Thermal Coal | E (0.8) | A (1.12) | +40% |
| 3 | Nickel | E (0.78) | A (1.12) | +44% |
| 3 | Wind Turbines | E (0.82) | C (1.14) | +39% |
| 4 | Chipmaking Equipment | F (0.78) | B (1.28) | +64% |
| 4 | Construction Machinery | F (0.8) | D (1.15) | +44% |
| 4 | Humanoid Robots | F (0.8) | C (1.18) | +47% |
| 4 | Power Transformers | F (0.82) | C (1.26) | +54% |

## Countries

### A - Wafervale (unlocks day 1)

Mountainous island republic that runs on clean rooms and night-shift coffee.

*Modelled on:* Production/export structure modelled loosely on East Asian chip and electronics exporters (foundry, memory, ODM server assembly); energy and minerals almost entirely imported.

Exports (producer or hub): AI Accelerator Chips, AI Servers, Display Panels, Industrial Robots, Logic Chips, Memory Chips, Steel. Imports: Battery Cells, Chipmaking Equipment, Thermal Coal, Copper, Crude Oil, Lithium, LNG, Nickel, Rare Earth Magnets, Tungsten & Antimony, Wind Turbines.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| Memory Chips | producer | 0.8 | 240 | 1 | home of the memory fabs |
| Display Panels | producer | 0.82 | 320 | 1 | OLED panel makers |
| Logic Chips | producer | 0.83 | 416 | 1 | foundry capital |
| AI Accelerator Chips | exporter_hub | 0.9 | 48 | 1 | accelerators are fabbed and packaged here |
| AI Servers | exporter_hub | 0.91 | 29 | 1 | ODM server assembly |
| Industrial Robots | exporter_hub | 0.92 | 42 | 1 | highest robot density in the world |
| Steel | exporter_hub | 0.93 | 240 | 1 | integrated mills |
| Electric Vehicles | balanced | 0.99 | 27 | 1 | one national EV champion |
| Laptops & PCs | balanced | 1.0 | 72 | 1 |  |
| Battery Cells | importer | 1.08 | 60 | 1 |  |
| Copper | importer | 1.13 | 45 | 1 |  |
| Crude Oil | scarce_importer | 1.22 | 55 | 1 | imports every barrel |
| LNG | scarce_importer | 1.24 | 30 | 1 | imports every molecule |
| Lithium | importer | 1.14 | 30 | 2 | cell makers start buying once Lodestone opens |
| Rare Earth Magnets | importer | 1.15 | 25 | 2 |  |
| Tungsten & Antimony | importer | 1.16 | 22 | 2 | fabs need tungsten for contacts |
| Wind Turbines | importer | 1.1 | 6 | 3 | offshore wind build-out |
| Thermal Coal | importer | 1.12 | 80 | 3 | coal-fired backup plants |
| Nickel | importer | 1.12 | 30 | 3 |  |
| Chipmaking Equipment | scarce_importer | 1.2 | 2 | 4 | fabs queue for tools |

### B - Kilnmark (unlocks day 1)

Continental factory state whose skyline is mostly cranes.

*Modelled on:* Modelled loosely on large-scale manufacturing economies: batteries, solar, EVs, steel, consumer electronics assembly and robot output; imports energy and advanced chips.

Exports (producer or hub): Battery Cells, Construction Machinery, Display Panels, Electric Vehicles, Humanoid Robots, Industrial Robots, Laptops & PCs, Lithium, Logic Chips, Nickel, Power Transformers, Rare Earth Magnets, Solar Panels, Steel, Tungsten & Antimony, Wind Turbines. Imports: AI Accelerator Chips, Chipmaking Equipment, Thermal Coal, Copper, Crude Oil, LNG.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| Solar Panels | producer | 0.76 | 256 | 1 | module overcapacity |
| Battery Cells | producer | 0.78 | 192 | 1 | dominant cell maker |
| Steel | producer | 0.78 | 320 | 1 | half the world's steel |
| Display Panels | producer | 0.8 | 320 | 1 | LCD capacity glut |
| Electric Vehicles | producer | 0.8 | 48 | 1 | price-war EV makers |
| Laptops & PCs | producer | 0.8 | 128 | 1 |  |
| Industrial Robots | producer | 0.86 | 56 | 1 | largest robot builder |
| Logic Chips | exporter_hub | 0.92 | 312 | 1 | mature-node volume |
| Memory Chips | balanced | 1.0 | 135 | 1 | assembly lines consume memory |
| AI Servers | balanced | 1.02 | 22 | 1 |  |
| Copper | importer | 1.1 | 45 | 1 | smelters import concentrate |
| Crude Oil | importer | 1.12 | 110 | 1 |  |
| LNG | importer | 1.12 | 60 | 1 |  |
| AI Accelerator Chips | scarce_importer | 1.27 | 10 | 1 | export controls keep accelerators scarce |
| Tungsten & Antimony | exporter_hub | 0.88 | 54 | 2 | dominant refiner, licence-gated |
| Rare Earth Magnets | exporter_hub | 0.9 | 60 | 2 | magnet exports resume under licences |
| Lithium | exporter_hub | 0.92 | 72 | 2 | refines Lodestone ore |
| Wind Turbines | exporter_hub | 0.88 | 14 | 3 | giant turbine makers |
| Nickel | exporter_hub | 0.95 | 72 | 3 | refines Straits ore |
| Thermal Coal | importer | 1.1 | 80 | 3 |  |
| Construction Machinery | exporter_hub | 0.9 | 24 | 4 |  |
| Humanoid Robots | exporter_hub | 0.9 | 22 | 4 | mass-produced humanoids |
| Power Transformers | exporter_hub | 0.92 | 18 | 4 |  |
| Chipmaking Equipment | scarce_importer | 1.28 | 2 | 4 | tool imports restricted |

### C - Westhaven Union (unlocks day 1)

Federation of data-center deserts and shale plains with an insatiable appetite for gadgets.

*Modelled on:* Modelled loosely on large consumer markets that design AI chips, produce oil, LNG and copper, and import consumer electronics, batteries, steel and solar under tariffs.

Exports (producer or hub): Thermal Coal, Copper, Crude Oil, LNG. Imports: AI Servers, Battery Cells, Display Panels, Electric Vehicles, Humanoid Robots, Industrial Robots, Laptops & PCs, Logic Chips, Memory Chips, Power Transformers, Rare Earth Magnets, Solar Panels, Steel, Tungsten & Antimony, Wind Turbines.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| LNG | producer | 0.82 | 192 | 1 | export terminals |
| Crude Oil | producer | 0.84 | 352 | 1 | shale fields |
| Copper | producer | 0.88 | 144 | 1 | domestic mines |
| AI Accelerator Chips | balanced | 0.99 | 36 | 1 | designs the chips, does not fab them |
| Logic Chips | importer | 1.1 | 130 | 1 |  |
| Industrial Robots | importer | 1.12 | 18 | 1 | reshoring factories |
| Laptops & PCs | importer | 1.12 | 40 | 1 |  |
| Memory Chips | importer | 1.12 | 75 | 1 | hyperscalers buy everything |
| AI Servers | importer | 1.13 | 12 | 1 | data-center build-out |
| Display Panels | importer | 1.14 | 100 | 1 |  |
| Battery Cells | importer | 1.15 | 60 | 1 | grid storage boom, tariffs |
| Steel | importer | 1.15 | 100 | 1 | tariffs |
| Electric Vehicles | importer | 1.16 | 15 | 1 | tariff-walled |
| Solar Panels | scarce_importer | 1.22 | 40 | 1 | tariffs on modules |
| Lithium | balanced | 1.0 | 54 | 2 | small domestic output |
| Tungsten & Antimony | scarce_importer | 1.24 | 11 | 2 | defense stockpiling |
| Rare Earth Magnets | scarce_importer | 1.25 | 12 | 2 | defense and EV demand |
| Thermal Coal | producer | 0.86 | 256 | 3 | coal export terminals |
| Wind Turbines | importer | 1.14 | 6 | 3 |  |
| Construction Machinery | balanced | 0.98 | 18 | 4 |  |
| Chipmaking Equipment | balanced | 1.0 | 9 | 4 | domestic tool makers |
| Humanoid Robots | importer | 1.18 | 9 | 4 |  |
| Power Transformers | scarce_importer | 1.26 | 4 | 4 | 30-month lead times |

### D - Lodestone Republic (unlocks day 31)

Copper-belt and salt-flat nation where the ministers wear hard hats to dinner.

*Modelled on:* Composite of mineral exporters (copper, lithium, cobalt, nickel, rare earths) that import manufactured goods and fuel.

Exports (producer or hub): Thermal Coal, Copper, Lithium, Rare Earth Magnets, Tungsten & Antimony. Imports: Construction Machinery, Crude Oil, Electric Vehicles, Laptops & PCs, Solar Panels, Steel.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| Lithium | producer | 0.78 | 96 | 2 | salt flats and spodumene |
| Tungsten & Antimony | producer | 0.78 | 72 | 2 | new tungsten and antimony mines |
| Copper | producer | 0.8 | 144 | 2 | copper belt |
| Rare Earth Magnets | producer | 0.8 | 80 | 2 | new magnet plants |
| Battery Cells | balanced | 1.02 | 108 | 2 | first local gigafactory |
| Steel | importer | 1.1 | 100 | 2 |  |
| Solar Panels | importer | 1.12 | 80 | 2 | mine-site solar |
| Crude Oil | importer | 1.14 | 110 | 2 | mining fleets run on diesel |
| Electric Vehicles | importer | 1.15 | 15 | 2 |  |
| Laptops & PCs | importer | 1.15 | 40 | 2 |  |
| Thermal Coal | producer | 0.84 | 256 | 3 | coal exports start with the Straits trade |
| Construction Machinery | importer | 1.15 | 10 | 4 | mine fleets |

### E - Monsoon Straits (unlocks day 41)

Archipelago of nickel smelters, coal jetties, optics clean rooms and one very busy LNG terminal.

*Modelled on:* Composite of Southeast Asian resource and assembly economies: laterite nickel smelting, thermal coal exports, LNG, optical-module and chip back-end assembly, handset assembly; imports AI servers and EVs.

Exports (producer or hub): Thermal Coal, Crude Oil, Display Panels, LNG, Logic Chips, Nickel, Wind Turbines. Imports: AI Servers, Construction Machinery, Copper, Electric Vehicles, Power Transformers.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| Nickel | producer | 0.78 | 96 | 3 | laterite smelters |
| Thermal Coal | producer | 0.8 | 256 | 3 | coal jetties |
| LNG | producer | 0.8 | 192 | 3 |  |
| Wind Turbines | producer | 0.82 | 19 | 3 | tower and blade factories |
| Crude Oil | exporter_hub | 0.92 | 264 | 3 | storage and blending hub |
| Display Panels | exporter_hub | 0.92 | 240 | 3 | module assembly |
| Logic Chips | exporter_hub | 0.93 | 312 | 3 | back-end packaging |
| Steel | balanced | 1.0 | 180 | 3 |  |
| Copper | importer | 1.1 | 45 | 3 |  |
| Electric Vehicles | importer | 1.12 | 15 | 3 |  |
| AI Servers | importer | 1.14 | 12 | 3 | sovereign AI campuses |
| Construction Machinery | importer | 1.12 | 10 | 4 |  |
| Power Transformers | importer | 1.12 | 8 | 4 |  |

### F - Gearhold (unlocks day 51)

Precision-engineering confederation that apologises to its machines before switching them off.

*Modelled on:* Composite of European and Japanese precision-machinery exporters: chip tools, robots, humanoids, grid equipment and cars; imports energy and minerals.

Exports (producer or hub): Chipmaking Equipment, Construction Machinery, Electric Vehicles, Humanoid Robots, Industrial Robots, Power Transformers, Wind Turbines. Imports: Battery Cells, Thermal Coal, Crude Oil, LNG, Memory Chips, Nickel, Rare Earth Magnets, Tungsten & Antimony.

| Good | Role | Base K | Base stock | Opens at tier | Note |
|---|---|---|---|---|---|
| Chipmaking Equipment | producer | 0.78 | 16 | 4 | lithography and etch tools |
| Construction Machinery | producer | 0.8 | 32 | 4 |  |
| Humanoid Robots | producer | 0.8 | 29 | 4 |  |
| Industrial Robots | producer | 0.8 | 56 | 4 |  |
| Power Transformers | producer | 0.82 | 24 | 4 |  |
| Wind Turbines | exporter_hub | 0.9 | 14 | 4 | offshore wind pioneers |
| Electric Vehicles | exporter_hub | 0.95 | 36 | 4 | premium carmakers |
| Steel | balanced | 1.0 | 180 | 4 |  |
| Thermal Coal | importer | 1.08 | 80 | 4 |  |
| Battery Cells | importer | 1.1 | 60 | 4 |  |
| Memory Chips | importer | 1.1 | 75 | 4 |  |
| Nickel | importer | 1.1 | 30 | 4 |  |
| Crude Oil | importer | 1.12 | 110 | 4 |  |
| Tungsten & Antimony | importer | 1.12 | 22 | 4 | tool-steel and carbide makers |
| Rare Earth Magnets | importer | 1.14 | 25 | 4 |  |
| LNG | scarce_importer | 1.2 | 30 | 4 | no domestic gas |

