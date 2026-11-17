# Supply Chain Report

Generated from [supply_chain.json](../data/economy/supply_chain.json). Implements stage 8 of DATA_PIPELINE.md and the one-step model in ECONOMIC_ALGORITHM.md section 3:
`s[i,t] = sum_j W[i,j] x d[j,t]`, where an edge `source -> target` stores `W[target, source]`.

**Weights are game heuristics** chosen for readable, bounded ripples. They are not measured elasticities or estimated economic coefficients.

## Summary

| Measure | Value |
|---|---|
| Edges | 45 |
| Goods with outgoing edges | 20 |
| Max outgoing edges per good | 5 (limit 5) |
| Max total incoming abs weight | 0.55 on AI Servers (limit 0.9) |
| Weight range used | -0.05 to +0.28 (allowed [-0.35, 0.35]) |
| Largest ripple produced by any episode | 0.045 (news-005, AI Servers); cap 0.15 |
| Confidence | {'high': 11, 'medium': 19, 'low': 15} |
| Relationship types | {'component_dependency': 14, 'shared_demand_driver': 6, 'production_bottleneck': 3, 'complement_demand_drag': 2, 'raw_material_dependency': 15, 'substitute': 3, 'energy_dependency': 2} |

Sign convention: positive means the target moves with the source's direct effect (inputs, energy, bottlenecks, substitutes, shared demand drivers). Negative is used only for `complement_demand_drag`, where a dearer complement cools demand for the target. Substitutes are positive: if gas spikes, utilities switch to coal and coal rises too.

## Edges

| Source | Target | Type | Weight | Confidence | Rationale | Evidence (clusters) |
|---|---|---|---|---|---|---|
| Memory Chips | AI Servers | component_dependency | +0.22 | high | HBM and DRAM are a large share of AI server bill of materials. | evt-1505, evt-0927, evt-0865 |
| Memory Chips | Laptops & PCs | component_dependency | +0.16 | high | Corpus headlines report DRAM price doubling squeezing PC makers. | evt-0417, evt-4759, evt-4565 |
| AI Accelerator Chips | AI Servers | component_dependency | +0.28 | high | Accelerators are the single largest AI server component. | evt-4715, evt-4615, evt-0746 |
| AI Accelerator Chips | Memory Chips | shared_demand_driver | +0.10 | medium | Each accelerator ships with stacks of HBM, so accelerator demand pulls memory. | evt-4565, evt-0404, evt-4740 |
| Logic Chips | Electric Vehicles | component_dependency | +0.12 | high | Mature-node microcontrollers and power chips gate vehicle output. | evt-1153, evt-0870 |
| Logic Chips | Laptops & PCs | component_dependency | +0.10 | high | CPUs and controllers are core PC components. | evt-4477, evt-4472, evt-4463 |
| Logic Chips | Industrial Robots | component_dependency | +0.06 | medium | Motion controllers and drives rely on mature-node chips. | evt-4380, evt-4257, evt-4142 |
| Chipmaking Equipment | Memory Chips | production_bottleneck | +0.08 | medium | Tool availability limits new memory capacity. | evt-4601, evt-4712, evt-2977 |
| Chipmaking Equipment | Logic Chips | production_bottleneck | +0.08 | medium | Tool availability limits foundry capacity. | evt-2353, evt-1587 |
| Chipmaking Equipment | AI Accelerator Chips | production_bottleneck | +0.08 | medium | Advanced-node and packaging tools gate accelerator supply. | evt-2387, evt-0404, evt-0390 |
| AI Servers | Power Transformers | shared_demand_driver | +0.10 | medium | Data-center build-outs drive transformer orders and lead times. | evt-4735, evt-0023 |
| AI Servers | Copper | shared_demand_driver | +0.04 | low | Data centers add copper demand for power and cabling. | evt-4735, evt-3620 |
| Power Transformers | AI Servers | complement_demand_drag | -0.05 | low | When grid equipment is scarce or dear, data-center projects slip and server demand cools. | evt-0023, evt-4735 |
| Copper | Power Transformers | raw_material_dependency | +0.16 | high | Transformer windings are copper-intensive. | evt-3620, evt-0023 |
| Copper | Electric Vehicles | raw_material_dependency | +0.05 | medium | EVs use several times more copper than combustion cars. | evt-4758 |
| Copper | Battery Cells | raw_material_dependency | +0.04 | low | Copper foil is the anode current collector. | evt-4530, evt-4328, evt-4197 |
| Copper | Construction Machinery | shared_demand_driver | +0.04 | low | High copper prices fund mine expansion and heavy-equipment orders. | evt-2180 |
| Lithium | Battery Cells | raw_material_dependency | +0.20 | high | Lithium salts are the key cathode and electrolyte input. | evt-1869, evt-1154, evt-0026 |
| Nickel | Battery Cells | raw_material_dependency | +0.09 | medium | High-nickel cathodes link nickel to cell costs. | evt-4530, evt-4328, evt-3718 |
| Nickel | Steel | raw_material_dependency | +0.05 | medium | Stainless steel is the largest nickel use. | evt-2049, evt-4678 |
| Battery Cells | Electric Vehicles | component_dependency | +0.18 | high | The battery pack is the largest EV cost item. | evt-0026, evt-4068, evt-3831 |
| Battery Cells | Humanoid Robots | component_dependency | +0.05 | low | Humanoids carry battery packs. | evt-1447, evt-3423, evt-2388 |
| Battery Cells | Solar Panels | complement_demand_drag | -0.04 | low | Dearer storage batteries delay solar-plus-storage projects, cooling module demand. | evt-4575, evt-4455, evt-4317 |
| Solar Panels | Battery Cells | shared_demand_driver | +0.04 | low | Solar build-outs bundle storage batteries. | evt-4575, evt-4455, evt-4317 |
| Rare Earth Magnets | Electric Vehicles | component_dependency | +0.08 | high | Traction motors use NdFeB magnets; magnet shortages idled car plants. | evt-0010, evt-3480, evt-1524 |
| Rare Earth Magnets | Industrial Robots | component_dependency | +0.09 | medium | Servo motors in robot joints use permanent magnets. | evt-0551 |
| Rare Earth Magnets | Humanoid Robots | component_dependency | +0.12 | medium | Humanoids use dozens of magnet-based actuators. | evt-3472, evt-2837 |
| Steel | Power Transformers | raw_material_dependency | +0.07 | medium | Grain-oriented electrical steel forms transformer cores. | evt-4678, evt-0023 |
| Steel | Industrial Robots | raw_material_dependency | +0.04 | low | Robot structures and bases use steel castings. | evt-4678, evt-0604 |
| Steel | Construction Machinery | raw_material_dependency | +0.08 | medium | Excavator booms, frames and tracks are steel-heavy. | evt-4678, evt-4569 |
| Thermal Coal | Steel | raw_material_dependency | +0.08 | medium | Coking coal feeds blast furnaces; coal price swings move steel costs. | evt-3824, evt-3329, evt-1223 |
| LNG | Thermal Coal | substitute | +0.10 | medium | Utilities switch from gas to coal when LNG spikes, lifting coal prices. | evt-4610, evt-4450, evt-3908 |
| Thermal Coal | LNG | substitute | +0.05 | low | Expensive coal pushes some generation back to gas. | evt-4610, evt-4450, evt-3908 |
| Crude Oil | LNG | energy_dependency | +0.10 | medium | Many long-term LNG contracts are oil-indexed. | evt-4643, evt-3925, evt-4253 |
| LNG | Steel | energy_dependency | +0.03 | low | Gas-based reheating and DRI raise steel costs when gas spikes. | evt-2783 |
| Display Panels | Laptops & PCs | component_dependency | +0.08 | high | The panel is one of the costliest laptop components. | evt-0208 |
| Logic Chips | Display Panels | component_dependency | +0.05 | medium | Display driver ICs and timing controllers are mature-node chips. | evt-2247 |
| Tungsten & Antimony | Solar Panels | raw_material_dependency | +0.04 | low | Antimony is used in solar glass. | evt-2959, evt-2841 |
| Tungsten & Antimony | Construction Machinery | raw_material_dependency | +0.04 | low | Tungsten carbide wear parts and cutting edges. | evt-2959, evt-4569 |
| Tungsten & Antimony | Logic Chips | raw_material_dependency | +0.03 | low | Tungsten fills chip contacts and vias. | evt-2959, evt-4698 |
| Steel | Wind Turbines | raw_material_dependency | +0.10 | high | Towers and nacelle frames are steel-heavy. | evt-4678, evt-4581 |
| Copper | Wind Turbines | raw_material_dependency | +0.05 | medium | Generators and array cables use copper. | evt-3620, evt-4581 |
| Rare Earth Magnets | Wind Turbines | component_dependency | +0.07 | medium | Direct-drive generators use permanent magnets. | evt-3480 |
| Wind Turbines | Power Transformers | shared_demand_driver | +0.05 | low | Wind farm grid connections need step-up transformers. | evt-2496 |
| Humanoid Robots | Industrial Robots | substitute | +0.04 | low | Humanoids compete for some factory tasks, so their price moves spill over to conventional robots. | evt-0782, evt-4639, evt-4257 |

## Validation performed

Missing goods, self-references, duplicate edges, out-of-range or zero weights, the sign convention, the out-degree limit, the incoming-weight limit, per-episode ripple size and (direct + ripple + maximum drift) against the single-day sanity threshold are all checked by `scripts/validate/validate_data.py`. See [DATA_VALIDATION_REPORT.md](DATA_VALIDATION_REPORT.md).

## Limits

- Evidence links point to corpus clusters that mention both goods, or each good separately when no joint mention exists. A shared headline shows co-occurrence, not a measured dependency.
- One propagation step only, as specified. Multi-step cascades (for example lithium to cells to EVs) reach only one hop per day.
- Low-confidence edges (15) are the first candidates for Balance Lab tuning or removal. Ripple strength is recorded as OP-BAL-04.
