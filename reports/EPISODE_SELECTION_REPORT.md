# Episode Selection Report

Generated from [episodes.jsonl](../data/news/episodes.jsonl). Episodes are authored in `scripts/news/episode_source.py` and built by `scripts/news/build_episodes.py`.

## Counts

| Tier | Days | Episodes | Direct effects each | Goods available |
|---|---|---|---|---|
| 1 | 1-30 | 30 | 3 | 14 |
| 2 | 31-40 | 10 | 4 | 17 |
| 3 | 41-50 | 10 | 5 | 20 |
| 4 | 51-60 | 10 | 6 | 24 |

Total direct effects: 240.

## Selection criteria applied

- **Real, distinct events.** Every episode cites a corpus record and its event cluster; no cluster is used twice (validated). Recurring 2026 themes (memory prices, Gulf energy shocks, rare-earth curbs) appear as several different events, each with a different angle and effect set, rather than as repeats of one event.
- **Clear price direction** for each directly affected good, with a one-line `effect_rationale`.
- **Supply-chain reach.** Most episodes touch goods linked in the supply-chain graph, so ripples reach further goods. The largest single ripple is small (see SUPPLY_CHAIN_REPORT.md).
- **Tier-legal effects.** Only goods tradable in the episode's tier are affected, and the fictional text names only countries active in that tier.
- **Mixed directions.** Tiers 2-4 always include at least one rising and one falling good.
- **Balance.** No good exceeds 12% of all direct effects, and every good is affected at least once.
- **Humor.** Headlines and three-line bodies are short English parodies set in the six fictional countries. Real companies, people and countries are not named (checked against a spot list).

## Direct effects by good

| Good | Effects | Up | Down |
|---|---|---|---|
| Battery Cells | 22 | 10 | 12 |
| Electric Vehicles | 20 | 10 | 10 |
| Steel | 19 | 14 | 5 |
| Logic Chips | 18 | 12 | 6 |
| AI Servers | 15 | 7 | 8 |
| LNG | 14 | 7 | 7 |
| Memory Chips | 13 | 7 | 6 |
| Solar Panels | 12 | 7 | 5 |
| Industrial Robots | 12 | 8 | 4 |
| Copper | 11 | 10 | 1 |
| AI Accelerator Chips | 10 | 3 | 7 |
| Crude Oil | 9 | 5 | 4 |
| Rare Earth Magnets | 8 | 5 | 3 |
| Nickel | 7 | 5 | 2 |
| Laptops & PCs | 6 | 3 | 3 |
| Lithium | 6 | 3 | 3 |
| Wind Turbines | 6 | 5 | 1 |
| Power Transformers | 6 | 5 | 1 |
| Display Panels | 5 | 2 | 3 |
| Tungsten & Antimony | 5 | 4 | 1 |
| Thermal Coal | 5 | 1 | 4 |
| Construction Machinery | 5 | 4 | 1 |
| Humanoid Robots | 4 | 1 | 3 |
| Chipmaking Equipment | 2 | 1 | 1 |

Copper (10 up of 11) and steel (14 up of 19) lean upward, reflecting the 2026 copper and steel rallies in the corpus. Balance Lab should check whether this makes them too predictable.

## Source outlets behind the episodes

| Outlet | Episodes |
|---|---|
| Bloomberg | 11 |
| CNBC | 8 |
| EE Times | 5 |
| Hellenic Shipping News | 5 |
| The Northern Miner | 5 |
| Semiconductor Digest | 4 |
| Just Auto | 3 |
| FreightWaves | 3 |
| pv magazine | 3 |
| The Robot Report | 3 |
| electrive | 2 |
| South China Morning Post | 2 |
| Power Technology | 2 |
| DIGITIMES Asia | 1 |
| The Register | 1 |
| Automotive World | 1 |
| Nikkei Asia | 1 |

## Episode list

| ID | Tier | Fictional headline | Direct effects | Inspired by | Event cluster |
|---|---|---|---|---|---|
| news-001 | 1 | Wafervale Memory Fabs Sold Out Until The Heat Death Of The Universe | Memory Chips +16%, AI Servers +8%, Laptops & PCs +6% | CNBC 2026-01-10 | evt-0006 |
| news-002 | 1 | Wafervale Chipmaker Pours 38 Billion Into Two Fabs, Neighbors Ask For Quieter Concrete | Memory Chips -9%, Laptops & PCs -5%, AI Servers -5% | CNBC 2026-08-07 | evt-0868 |
| news-003 | 1 | Kilnmark Phone Makers Squeezed So Hard They Now Ship In Smaller Boxes | Logic Chips +8%, Memory Chips +6%, Display Panels -6% | EE Times 2026-08-13 | evt-0949 |
| news-004 | 1 | Westhaven PC Giant Reports 'Plunge'; Laptops Seen Diving Off Desks Nationwide | Laptops & PCs -10%, Logic Chips -7%, Display Panels -6% | EE Times 2026-10-30 | evt-3163 |
| news-005 | 1 | Wafervale Adds AI Chips To Its 'Do Not Ship To Kilnmark' List | AI Accelerator Chips +12%, AI Servers +7%, Memory Chips +5% | Bloomberg 2026-10-16 | evt-2449 |
| news-006 | 1 | Westhaven Bans Renting AI Brains By The Hour; Chip Stocks Take A Nap | AI Accelerator Chips -9%, AI Servers -7%, Memory Chips -5% | Bloomberg 2026-11-17 | evt-4752 |
| news-007 | 1 | Tankers Attacked In The Narrows; Oil Traders Spill Their Coffee | Crude Oil +15%, LNG +8%, Electric Vehicles +5% | CNBC 2026-07-07 | evt-0509 |
| news-008 | 1 | Forecasters Spot Oil Glut On The Horizon, Possibly Just A Very Large Puddle | Crude Oil -12%, LNG -6%, Steel -5% | CNBC 2026-11-16 | evt-4571 |
| news-009 | 1 | World's Largest Gas Plant Hits Pause; Westhaven Exporters Hit Refresh On Prices | LNG +18%, Crude Oil +7%, Solar Panels +6% | Bloomberg 2026-03-02 | evt-0011 |
| news-010 | 1 | Gas Hub Price Crosses 100; Shopkeepers Start Pricing Bread In Therms | LNG +12%, Steel +6%, Battery Cells +5% | Hellenic Shipping News 2026-10-29 | evt-3078 |
| news-011 | 1 | Copper Hits All-Time High; Pennies Demand To Be Called 'Assets' | Copper +15%, Electric Vehicles +5%, AI Servers +5% | CNBC 2026-08-06 | evt-0848 |
| news-012 | 1 | Copper Slumps To Five-Month Low As Traders Remember Gravity | Copper -12%, Steel -5%, Crude Oil -5% | Hellenic Shipping News 2026-11-16 | evt-4555 |
| news-013 | 1 | Wafervale Steelmaker Builds Giant Mill In Westhaven, Brings Own Sense Of Punctuality | Steel -7%, Industrial Robots +6%, Copper +5% | Just Auto 2026-10-28 | evt-2968 |
| news-014 | 1 | Factory Backlogs Pile Up So High They Need Their Own Forklift | Steel +10%, Industrial Robots +6%, Crude Oil +5% | FreightWaves 2026-10-08 | evt-2157 |
| news-015 | 1 | Westhaven Solar Gets Pricier As Tariffs Shade The Panels | Solar Panels +8%, Battery Cells +5%, Steel +5% | pv magazine 2026-11-05 | evt-3568 |
| news-016 | 1 | Solar Price War Breaks Out; Casualties Include Margins And One Inflatable Sun | Solar Panels -10%, Battery Cells -6%, LNG -5% | pv magazine 2026-11-10 | evt-3944 |
| news-017 | 1 | Grid Batteries Become The Hottest Gadget Nobody Can Fit In Their Pocket | Battery Cells +10%, Solar Panels +5%, LNG -5% | Bloomberg 2026-08-31 | evt-1154 |
| news-018 | 1 | Westhaven Carmaker Shutters Battery Plant, Leaves Note Saying 'Gone Charging' | Battery Cells -7%, Electric Vehicles -6%, Industrial Robots -5% | electrive 2026-10-21 | evt-2644 |
| news-019 | 1 | EV Tariff Deadline Delayed Again; Calendar Manufacturers Thrilled | Electric Vehicles -6%, Battery Cells -5%, Logic Chips +5% | electrive 2026-11-12 | evt-4241 |
| news-020 | 1 | Online Retail Titan Spends 10 Billion On Robots, Promises Humans Can Keep The Break Room | Industrial Robots +12%, Logic Chips +5%, AI Servers +5% | FreightWaves 2026-06-08 | evt-0235 |
| news-021 | 1 | Robot Orders Jump A Quarter; Robots Reportedly 'Not Surprised' | Industrial Robots +10%, Steel +5%, Logic Chips +5% | The Robot Report 2026-10-28 | evt-3004 |
| news-022 | 1 | Experts Warn Power Chips May Be The Next Shortage; Power Chips Agree | Logic Chips +10%, Electric Vehicles +6%, Industrial Robots +5% | Semiconductor Digest 2026-06-11 | evt-0271 |
| news-023 | 1 | World's Biggest Power-Chip Fab Opens; Ribbon Cut With Very Precise Scissors | Logic Chips -8%, Electric Vehicles -5%, Laptops & PCs -5% | Semiconductor Digest 2026-07-02 | evt-0484 |
| news-024 | 1 | Westhaven Data Centers Short On Power; Engineers Consider Hamster Wheels | Logic Chips +7%, AI Servers -6%, LNG +6% | DIGITIMES Asia 2026-11-16 | evt-4698 |
| news-025 | 1 | Companies Rediscover Owning Servers, Say It's 'Like Vinyl, But Louder' | AI Servers +10%, AI Accelerator Chips +6%, Memory Chips +5% | The Register 2026-11-04 | evt-3519 |
| news-026 | 1 | Social Media Giant Recycles Old Memory, Forgets To Buy New Servers | AI Servers -7%, Memory Chips -7%, AI Accelerator Chips -5% | EE Times 2026-08-12 | evt-0927 |
| news-027 | 1 | Everything Store Now Sells AI Chips, Includes Free Two-Day Shipping | AI Accelerator Chips -8%, AI Servers -5%, Logic Chips +5% | EE Times 2026-06-19 | evt-0343 |
| news-028 | 1 | Big OLED Screens Boom; Living Rooms Report Feeling Watched | Display Panels +9%, Laptops & PCs +5%, Logic Chips +5% | Semiconductor Digest 2026-07-15 | evt-0623 |
| news-029 | 1 | Westhaven Approves Floating Gas Factory; Seagulls File Noise Complaint | LNG -8%, Steel +5%, AI Servers +5% | FreightWaves 2026-06-11 | evt-0278 |
| news-030 | 1 | Kilnmark Tech Titan Launches Yet Another Phone Brand; Marketing Team Runs Out Of Names | Display Panels +6%, Logic Chips +5%, Memory Chips +5% | South China Morning Post 2026-11-11 | evt-4107 |
| news-031 | 2 | Lithium Drops A Quarter In A Month; Salt Flats Report Feeling Undervalued | Lithium -18%, Battery Cells -7%, Electric Vehicles -5%, Copper +5% | Bloomberg 2026-09-30 | evt-1869 |
| news-032 | 2 | Court Shuts Lodestone Lithium Mine; Miners Told To Put The Rocks Back | Lithium +14%, Battery Cells +5%, Electric Vehicles +5%, Solar Panels -5% | The Northern Miner 2026-10-01 | evt-1936 |
| news-033 | 2 | Rare Earths Cost A Fortune Abroad; Magnets Start Asking For Raises | Rare Earth Magnets +18%, Tungsten & Antimony +8%, Electric Vehicles +5%, Battery Cells -5% | Bloomberg 2026-11-10 | evt-3970 |
| news-034 | 2 | Table Salt Battery Breakthrough Leaves Lithium Feeling Salty | Lithium -10%, Battery Cells -6%, Electric Vehicles -5%, Solar Panels +6% | Bloomberg 2026-04-21 | evt-0026 |
| news-035 | 2 | Westhaven Carmaker Ghosts Magnet Factory; Magnets Feel Repelled | Rare Earth Magnets +8%, Lithium -6%, Electric Vehicles -5%, Battery Cells -5% | Automotive World 2026-10-26 | evt-2855 |
| news-036 | 2 | Energy Shock Hits Chip Demand; Data Centers Switch To 'Eco Mode' | Crude Oil +12%, LNG +10%, Memory Chips -7%, AI Servers -6% | CNBC 2026-03-10 | evt-0017 |
| news-037 | 2 | Battery Projects Stuck In Grid Traffic; Utilities Honk At Each Other | Battery Cells -8%, Solar Panels -6%, Copper +7%, Steel +5% | Bloomberg 2026-08-15 | evt-0966 |
| news-038 | 2 | Westhaven Defense Ministry Funds Tungsten Mine Reboot, Insists It Is Not A Heavy-Metal Band | Tungsten & Antimony -12%, Rare Earth Magnets -5%, Steel +5%, Crude Oil +5% | The Northern Miner 2026-09-14 | evt-1435 |
| news-039 | 2 | Laptop Prices Rise; Shoppers Asked To Remember The Good Old Days | Laptops & PCs +8%, Memory Chips +6%, Display Panels -5%, Logic Chips -5% | CNBC 2026-06-26 | evt-0417 |
| news-040 | 2 | Lodestone Bankrolls Rare-Earth Project; Magnets Breathe Easier | Rare Earth Magnets -7%, Industrial Robots -5%, Electric Vehicles -5%, Steel +5% | The Northern Miner 2026-10-27 | evt-2877 |
| news-041 | 3 | Monsoon Straits Hints At Nickel Cuts; Smelters Turn Down The Volume | Nickel +16%, Thermal Coal -6%, Battery Cells +5%, Steel +5%, Electric Vehicles +5% | Bloomberg 2026-10-21 | evt-2637 |
| news-042 | 3 | Nickel Shortage Cancelled; Surplus Arrives Wearing The Same Hat | Nickel -12%, Battery Cells -5%, Steel -5%, Electric Vehicles -5%, Tungsten & Antimony +5% | The Northern Miner 2026-10-14 | evt-2361 |
| news-043 | 3 | Straits Coal Gets Tight; Even The Coal Is Holding Its Breath | Thermal Coal +12%, LNG +6%, Nickel +5%, Solar Panels +5%, AI Servers -5% | Hellenic Shipping News 2026-11-04 | evt-3484 |
| news-044 | 3 | Kilnmark Buys Less Imported Coal; Coal Ships Take A Long Lunch | Thermal Coal -8%, LNG -5%, Steel -5%, Solar Panels +6%, Battery Cells +5% | Hellenic Shipping News 2026-11-04 | evt-3486 |
| news-045 | 3 | Sixteen Billion For Offshore Wind; Seagulls Demand Royalties | Wind Turbines +10%, Steel +6%, Copper +5%, Thermal Coal -5%, LNG -5% | Power Technology 2026-11-11 | evt-4099 |
| news-046 | 3 | Kilnmark Hints It Could Squeeze Magnets If Westhaven Squeezes Chips | Rare Earth Magnets +14%, Tungsten & Antimony +10%, Electric Vehicles +5%, Wind Turbines +5%, AI Accelerator Chips -6% | South China Morning Post 2026-11-13 | evt-4362 |
| news-047 | 3 | Westhaven Gets Its Own Nickel Refinery; Straits Smelters Raise An Eyebrow | Nickel -7%, Battery Cells -5%, Electric Vehicles -5%, Steel +5%, Thermal Coal -5% | The Northern Miner 2026-10-06 | evt-2049 |
| news-048 | 3 | Battery Busy Season Arrives; Lithium Bulls Polish Their Horns | Lithium +10%, Battery Cells +6%, Nickel +5%, Electric Vehicles +5%, Solar Panels -5% | Bloomberg 2026-06-18 | evt-0331 |
| news-049 | 3 | Kilnmark Cell Giant Opens Factory Abroad; Batteries Now Come With A Passport | Battery Cells -7%, Electric Vehicles -5%, Lithium +5%, Nickel +5%, Industrial Robots +5% | Just Auto 2026-09-25 | evt-1742 |
| news-050 | 3 | Solar Industry Breaks Up With Silver, Starts Dating Copper | Copper +8%, Nickel +5%, Solar Panels -5%, Wind Turbines +5%, Electric Vehicles +5% | pv magazine 2026-11-16 | evt-4568 |
| news-051 | 4 | Gearhold Lithography Maker Raises Outlook; Chip Tools Now Booked Like Concert Tickets | Chipmaking Equipment +12%, Memory Chips -5%, Logic Chips -5%, AI Accelerator Chips -5%, Tungsten & Antimony +5%, Power Transformers +5% | EE Times 2026-07-17 | evt-0643 |
| news-052 | 4 | Humanoid Startup Reveals Revenue; Investors Count It Twice To Be Sure | Humanoid Robots -12%, Industrial Robots +6%, Rare Earth Magnets -5%, Battery Cells -5%, AI Accelerator Chips -5%, Logic Chips -5% | The Robot Report 2026-09-07 | evt-1285 |
| news-053 | 4 | Gearhold Carmaker Hires Humanoids; Union Asks If They Want Dental | Humanoid Robots +15%, Rare Earth Magnets +6%, Battery Cells +5%, Logic Chips +5%, AI Accelerator Chips +5%, Industrial Robots -6% | Just Auto 2026-09-21 | evt-1600 |
| news-054 | 4 | Transformer Wait Times Hit 30 Months; Customers Advised To Bring Snacks | Power Transformers +18%, Copper +6%, Steel +5%, AI Servers -6%, Wind Turbines -5%, Construction Machinery -5% | Nikkei Asia undated | evt-4754 |
| news-055 | 4 | Electrical Gear Maker Builds New Plant; Transformers Line Up To Be Born | Power Transformers -8%, Copper +5%, Steel +5%, AI Servers +5%, Construction Machinery +5%, LNG +5% | Bloomberg 2026-11-12 | evt-4228 |
| news-056 | 4 | Driverless Excavators Raise A Billion; Shovels Feel Underqualified | Construction Machinery +12%, Industrial Robots +5%, Logic Chips +5%, Crude Oil -5%, Battery Cells +5%, Humanoid Robots -5% | The Robot Report 2026-10-26 | evt-2862 |
| news-057 | 4 | Chip-Tool Maker Expands Factory; Tools Now Making Tools That Make Chips | Chipmaking Equipment -6%, AI Accelerator Chips -5%, Logic Chips -5%, Memory Chips -5%, Power Transformers +5%, Construction Machinery +5% | Semiconductor Digest 2026-06-10 | evt-0265 |
| news-058 | 4 | Kilnmark Ships Humanoids By The Boatload; Prices Fall, Magnets Rise | Humanoid Robots -8%, Rare Earth Magnets +6%, Battery Cells +5%, Logic Chips +5%, Memory Chips +5%, Industrial Robots -5% | CNBC 2026-04-21 | evt-0025 |
| news-059 | 4 | Grid Upgrade Orders 398 Million In Transformers; Electrons Get A Wider Highway | Power Transformers +8%, Copper +6%, Steel +5%, Wind Turbines +5%, Solar Panels +5%, LNG -5% | Power Technology 2026-09-28 | evt-1790 |
| news-060 | 4 | Big Bank Predicts Copper To Fifteen Thousand; Copper Begins Shopping For Yachts | Copper +10%, Construction Machinery +6%, Power Transformers +5%, Wind Turbines +5%, Electric Vehicles +5%, Crude Oil -5% | Hellenic Shipping News 2026-11-13 | evt-4423 |

## Field names

Episode records use the field names requested for this content task (`episode_id`, `tier`, `fictional_headline`, `fictional_body`, `direct_effects[].commodity_id/direction/rate`, `image_asset_filename`, `source_note` and so on). The CONTENT_SPEC §3 example (`id`, `band`, `title`, `body`, `effects[].commodity`, `image`) is marked "field names not final"; the engine loader should map one to the other or the spec example should be updated.

## Text generation

All 60 headlines and bodies were written on the Mac in this session. The optional Flip local-LLM candidate job was prepared but not run (see [flip2_jobs.json](../data/manifests/flip2_jobs.json)), so no LLM output was adopted. Images are pending: the owner generates them in Midjourney (ASSET_SPEC.md); each episode carries `visual_concept`, an `image_prompt_suggestion` and its `image_asset_filename`.

## Limits

- Factual summaries restate only what the cited headline (and, for search records, the search result) reports. Article bodies were not read, so details beyond the headline are not asserted.
- `news-054` cites a Nikkei Asia record whose URL carries no date.
- Effect rates are game estimates within the proposed per-tier ranges, not forecasts.
