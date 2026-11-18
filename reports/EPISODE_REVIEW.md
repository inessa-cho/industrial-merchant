# Episode Review

Human-readable copy of all 60 finalized news episodes (content dataset v1.0.3); all 60 are owner-approved, and their Midjourney prompts are in [prompts/midjourney/](../prompts/midjourney/ALL_60_PROMPTS.md). Source of truth: [episodes.jsonl](../data/news/episodes.jsonl); regenerate with `scripts/run_pipeline.sh`. To change an episode, edit `scripts/news/episode_source.py` and rebuild.

- Arrows show the direct effect on each good's reference price (`d[i,t]`); supply-chain ripples are computed by the engine and not shown.
- Countries active by tier: 1 Arvenia (A), Belvaria (B), Corvantis (C); 2 + Dalmora (D); 3 + Estovia (E); 4 + Feronica (F).
- Each episode shows its review status.

## Human review record

Manual review of v1.0.1 by the owner on 2026-11-18: 60/60 reviewed, 56 approved as originally written, 4 approved after editorial revision (`news-010`, `news-015`, `news-016`, `news-019`), 0 pending, 0 rejected, 0 deferred. **All 60 episodes are fully approved by the owner.**

Revision scope: headline/body wording only (news-010 also visual_concept); direct effects, IDs, days, sources and image filenames unchanged. Final editorial review: 2026-11-18: revised text of the four episodes approved by the owner; all 60 episodes fully approved.

Fictional additions not taken from the source: `news-019`: The battery-cell tariff postponement is part of the fictional scenario; the inspiration headline mentions electric vehicles only.

Retained by owner decision: existing commodity taxonomy, country definitions, tier progression, supply chain and economic engine.


## Tier 1 - days 1-30 (30 episodes, 3 effects each)

Active countries: Arvenia (A), Belvaria (B), Corvantis (C) 

### news-001 · Arvenia Memory Fabs Sold Out Until The Heat Death Of The Universe

> Every memory chip Arvenia can make has been reserved by Corvantis data centers, including the ones not yet made.  
> Belvaria laptop builders were offered a waiting list, then a waiting list for the waiting list.  
> Analysts advise buying memory now, or at least remembering to.  

- **Effects:** Memory Chips ▲ +16% · AI Servers ▲ +8% · Laptops & PCs ▲ +6%
- **Why:** Sold-out memory lifts memory prices directly; servers and laptops carry memory-heavy bills of materials.
- **Visual concept:** A clean-room vending machine with every slot flashing SOLD OUT while a tiny engineer in a bunny suit presses buttons.
- **Image file:** `news-001.png`
- **Inspired by:** CNBC, 2026-01-10: "AI memory is sold out, causing an unprecedented surge in prices"
- **Review:** Approved (owner review 2026-11-18)

### news-002 · Arvenia Chipmaker Pours 38 Billion Into Two Fabs, Neighbors Ask For Quieter Concrete

> An Arvenia memory giant will build two new fabs to end the great memory drought.  
> Traders instantly priced in a future where memory is merely expensive instead of absurd.  
> The fabs open in years; the price chart reacted in seconds.  

- **Effects:** Memory Chips ▼ -9% · Laptops & PCs ▼ -5% · AI Servers ▼ -5%
- **Why:** Announced capacity eases expected scarcity, cooling memory and the devices that depend on it.
- **Visual concept:** Two giant fab buildings rising behind scaffolding, cranes shaped like tweezers lowering a glowing memory chip onto a roof.
- **Image file:** `news-002.png`
- **Inspired by:** CNBC, 2026-08-07: "SK Hynix to invest $38 billion building new memory chip plants as demand soars"
- **Review:** Approved (owner review 2026-11-18)

### news-003 · Belvaria Phone Makers Squeezed So Hard They Now Ship In Smaller Boxes

> Soaring chip bills have Belvaria handset brands trimming everything except the price tag.  
> Screen orders were the first casualty, followed closely by the free charger.  
> Chip sellers in Arvenia report record smiles.  

- **Effects:** Logic Chips ▲ +8% · Memory Chips ▲ +6% · Display Panels ▼ -6%
- **Why:** Chip costs rise; phone makers cut unit plans, which reduces display panel orders.
- **Visual concept:** A smartphone being squeezed in a giant vice, chips popping out like seeds, a sad display panel waving goodbye.
- **Image file:** `news-003.png`
- **Inspired by:** EE Times, 2026-08-13: "Smartphone Makers Squeezed by Soaring Chip Costs"
- **Review:** Approved (owner review 2026-11-18)

### news-004 · Corvantis PC Giant Reports 'Plunge'; Laptops Seen Diving Off Desks Nationwide

> A Corvantis processor titan blamed supply snags and shy shoppers for a slump in PC sales.  
> Retailers are stacking unsold laptops into decorative pyramids.  
> Display panel makers quietly cancelled their celebration cake.  

- **Effects:** Laptops & PCs ▼ -10% · Logic Chips ▼ -7% · Display Panels ▼ -6%
- **Why:** Weak PC demand lowers laptop prices and the processors and panels that go into them.
- **Visual concept:** Laptops leaping off an office desk like lemmings into a pile, a stern CPU mascot holding a falling sales chart.
- **Image file:** `news-004.png`
- **Inspired by:** EE Times, 2026-10-30: "Intel’s Q3 Results Show Supply Chain Disruptions and PC Plunge"
- **Review:** Approved (owner review 2026-11-18)

### news-005 · Arvenia Adds AI Chips To Its 'Do Not Ship To Belvaria' List

> Under a new pact with Corvantis, Arvenia will license exports of top AI chips and servers to Belvaria.  
> Belvaria buyers report sudden interest in long-lost cousins living abroad.  
> Accelerator crates now travel with more paperwork than cargo.  

- **Effects:** AI Accelerator Chips ▲ +12% · AI Servers ▲ +7% · Memory Chips ▲ +5%
- **Why:** Licensing restricts supply into a large market, raising scarcity premiums for accelerators, servers and attached HBM.
- **Visual concept:** A customs officer stamping a huge red DENIED on a crate of glowing AI chips at a harbor gate, paperwork piled taller than the crate.
- **Image file:** `news-005.png`
- **Inspired by:** Bloomberg, 2026-10-16: "Taiwan to Curb AI Chip Exports to China as Part of US Trade Deal"
- **Review:** Approved (owner review 2026-11-18)

### news-006 · Corvantis Bans Renting AI Brains By The Hour; Chip Stocks Take A Nap

> Corvantis now requires licences before Belvaria labs can rent advanced compute in third-country data centers.  
> Accelerator sellers lost a whole category of customers who never technically existed.  
> Server lessors are rewriting contracts in very small print.  

- **Effects:** AI Accelerator Chips ▼ -9% · AI Servers ▼ -7% · Memory Chips ▼ -5%
- **Why:** Losing rental demand from a restricted market lowers expected demand for accelerators, servers and HBM.
- **Visual concept:** A data-center rack with a coin slot and a 'CLOSED FOR RENT' sign, chip stock tickers sleeping in hammocks.
- **Image file:** `news-006.png`
- **Inspired by:** Bloomberg, 2026-11-17: "Chip Stocks Slide as US Sets New Curbs on China’s Compute Access"
- **Review:** Approved (owner review 2026-11-18)

### news-007 · Tankers Attacked In The Narrows; Oil Traders Spill Their Coffee

> Attacks on tankers in a crucial shipping strait sent crude prices climbing again.  
> Corvantis shale drillers were spotted high-fiving their pumpjacks.  
> Arvenia, which imports every barrel, has started heating offices with spreadsheets.  

- **Effects:** Crude Oil ▲ +15% · LNG ▲ +8% · Electric Vehicles ▲ +5%
- **Why:** Supply risk on a key route lifts crude and gas; dearer fuel strengthens EV demand.
- **Visual concept:** A pixel tanker in a narrow strait with smoke puffs, oil barrels bouncing upward on a price arrow, a trader spilling coffee.
- **Image file:** `news-007.png`
- **Inspired by:** CNBC, 2026-07-07: "Oil prices rise after attacks on tankers in Strait of Hormuz, U.S. revokes Iran sale authorization"
- **Review:** Approved (owner review 2026-11-18)

### news-008 · Forecasters Spot Oil Glut On The Horizon, Possibly Just A Very Large Puddle

> Energy forecasters expect more crude than anyone can burn next quarter.  
> Prices slid as tankers queued up like shoppers at a closing-down sale.  
> Steel mills welcomed cheaper fuel with a celebratory blast furnace.  

- **Effects:** Crude Oil ▼ -12% · LNG ▼ -6% · Steel ▼ -5%
- **Why:** An expected surplus lowers crude; oil-indexed gas and energy-intensive steel follow.
- **Visual concept:** A meteorologist pointing at a map covered in oil-drop icons labelled GLUT, a queue of tankers stretching to the horizon.
- **Image file:** `news-008.png`
- **Inspired by:** CNBC, 2026-11-16: "Oil prices fall on expectations of coming supply surplus"
- **Review:** Approved (owner review 2026-11-18)

### news-009 · World's Largest Gas Plant Hits Pause; Corvantis Exporters Hit Refresh On Prices

> The biggest LNG export complex abroad halted output after regional strikes, removing a huge slice of supply.  
> Arvenia utilities began bidding for cargoes like it was a celebrity auction.  
> Belvaria solar factories reported a sudden flood of fan mail.  

- **Effects:** LNG ▲ +18% · Crude Oil ▲ +7% · Solar Panels ▲ +6%
- **Why:** A large LNG outage spikes gas; oil rises in sympathy; energy-security buying lifts solar demand.
- **Visual concept:** A colossal gas plant with a giant PAUSE button pressed, LNG carriers circling, auctioneer with a gavel in the foreground.
- **Image file:** `news-009.png`
- **Inspired by:** Bloomberg, 2026-03-02: "Gas Prices Surge as Qatar Shuts World’s Largest LNG Export Plant"
- **Review:** Approved (owner review 2026-11-18)

### news-010 · Gas Hub Price Crosses 100 Per MWh; Shopkeepers Start Pricing Bread In Therms

> Winter worries pushed the benchmark gas price above 100 per megawatt-hour for the first time this season.  
> Factories with rooftop solar and battery storage suddenly look very smug.  
> Belvaria steelmakers are shopping for very warm sweaters.  

- **Effects:** LNG ▲ +12% · Steel ▲ +6% · Battery Cells ▲ +5%
- **Why:** High gas prices raise energy-intensive steel costs and boost demand for storage batteries.
- **Visual concept:** A frosty gas price board shooting past 100 per megawatt-hour (shown by a soaring needle, no readable text needed), a shopkeeper weighing bread against a gas flame.
- **Image file:** `news-010.png`
- **Inspired by:** Hellenic Shipping News, 2026-10-29: "European gas price tops €100/MWh intraday: ICE"
- **Review:** Approved after editorial revision in v1.0.2 (owner, 2026-11-18)

### news-011 · Copper Hits All-Time High; Pennies Demand To Be Called 'Assets'

> The red metal hit a record as data centers, grids and electric cars fight over every coil.  
> Corvantis miners now give tours to people who just want to touch the ore.  
> EV makers asked whether wires could be made of good intentions instead.  

- **Effects:** Copper ▲ +15% · Electric Vehicles ▲ +5% · AI Servers ▲ +5%
- **Why:** Record copper raises costs for copper-intensive EVs and data-center hardware.
- **Visual concept:** A copper coil on a podium wearing a crown, pennies lined up with tiny briefcases, a rising orange price arrow.
- **Image file:** `news-011.png`
- **Inspired by:** CNBC, 2026-08-06: "Copper jumps to its highest level ever. What the metal is telling us"
- **Review:** Approved (owner review 2026-11-18)

### news-012 · Copper Slumps To Five-Month Low As Traders Remember Gravity

> After its record run, copper slid back to its lowest level in five months.  
> Belvaria smelters are restocking at prices they call 'emotionally reasonable'.  
> Steel and crude joined the slide, out of solidarity.  

- **Effects:** Copper ▼ -12% · Steel ▼ -5% · Crude Oil ▼ -5%
- **Why:** A broad metals pullback lowers copper; steel and crude soften with risk appetite.
- **Visual concept:** A copper ingot on a playground slide zooming down a price chart, a steel beam and an oil barrel following behind.
- **Image file:** `news-012.png`
- **Inspired by:** Hellenic Shipping News, 2026-11-16: "Copper Sinks to Near Five-Month Low"
- **Review:** Approved (owner review 2026-11-18)

### news-013 · Arvenia Steelmaker Builds Giant Mill In Corvantis, Brings Own Sense Of Punctuality

> An Arvenia steel champion will spend 3 billion on a brand-new mill inside Corvantis's tariff wall.  
> Local buyers expect more steel and fewer import duties to complain about.  
> Robot-arm suppliers have already measured the factory floor.  

- **Effects:** Steel ▼ -7% · Industrial Robots ▲ +6% · Copper ▲ +5%
- **Why:** New domestic capacity eases steel prices; mill construction lifts robot and copper demand.
- **Visual concept:** A steel mill under construction with a clock tower, robot arms lined up at the gate holding measuring tapes.
- **Image file:** `news-013.png`
- **Inspired by:** Just Auto, 2026-10-28: "Nippon Steel to invest $3 billion in new US steel mill"
- **Review:** Approved (owner review 2026-11-18)

### news-014 · Factory Backlogs Pile Up So High They Need Their Own Forklift

> Corvantis manufacturers report growing order backlogs as steel and freight costs climb.  
> Plant managers are buying robots, mainly so someone listens to their complaints.  
> Fuel bills rose too, as did the managers' blood pressure.  

- **Effects:** Steel ▲ +10% · Industrial Robots ▲ +6% · Crude Oil ▲ +5%
- **Why:** Rising steel costs and backlogs push automation spending; freight fuel demand firms crude.
- **Visual concept:** A towering stack of order papers on a forklift, a factory manager talking to a patient robot arm.
- **Image file:** `news-014.png`
- **Inspired by:** FreightWaves, 2026-10-08: "Factory backlogs build as freight and steel costs climb"
- **Review:** Approved (owner review 2026-11-18)

### news-015 · Corvantis Solar Gets Pricier As Tariffs Shade The Panels

> New tariffs pushed up the price of solar power contracts across Corvantis last quarter.  
> Belvaria module makers now ship panels with a sad little sun sticker, while mounting steel arrives with an equally depressing price tag.  
> Developers turned to batteries to squeeze more value from every panel.  

- **Effects:** Solar Panels ▲ +8% · Battery Cells ▲ +5% · Steel ▲ +5%
- **Why:** Tariffs raise landed module and mounting-steel costs; storage pairing demand firms batteries.
- **Visual concept:** A solar panel under a giant tariff umbrella casting shade, a frowning cartoon sun sticker on a shipping crate.
- **Image file:** `news-015.png`
- **Inspired by:** pv magazine, 2026-11-05: "U.S. solar PPA prices rose in Q3 as Section 232 tariffs began to take effect"
- **Review:** Approved after editorial revision in v1.0.2 (owner, 2026-11-18)

### news-016 · Solar Price War Breaks Out; Casualties Include Margins And One Inflatable Sun

> Installers report brutal price cutting as cheap modules flood the market.  
> Drowning in surplus panels and batteries, Belvaria factories offered solar-and-storage bundles at buy-one-get-a-roof-free prices.  
> Cheap sunshine, now stored for later, is nudging gas plants off the evening schedule.  

- **Effects:** Solar Panels ▼ -10% · Battery Cells ▼ -6% · LNG ▼ -5%
- **Why:** Oversupply drives module and bundled-battery prices down; cheap solar displaces some gas generation.
- **Visual concept:** Two installers jousting with solar panels as lances, a deflating inflatable sun in the background.
- **Image file:** `news-016.png`
- **Inspired by:** pv magazine, 2026-11-10: "Price wars emerge as biggest challenge for Philippines solar installers"
- **Review:** Approved after editorial revision in v1.0.2 (owner, 2026-11-18)

### news-017 · Grid Batteries Become The Hottest Gadget Nobody Can Fit In Their Pocket

> Demand for grid-scale battery storage surged, and profits climbed all along the supply chain.  
> Belvaria cell factories added third shifts and a fourth coffee break.  
> Solar farms ride the same wave, while gas peaker plants feel left out.  

- **Effects:** Battery Cells ▲ +10% · Solar Panels ▲ +5% · LNG ▼ -5%
- **Why:** A storage boom lifts battery cells and paired solar demand; batteries displace some gas peaker generation.
- **Visual concept:** A row of giant battery containers wearing sunglasses at a beach party, solar panels and copper spools dancing.
- **Image file:** `news-017.png`
- **Inspired by:** Bloomberg, 2026-08-31: "Lithium Miners Post Big Profits as Battery Storage Demand Surges"
- **Review:** Approved (owner review 2026-11-18)

### news-018 · Corvantis Carmaker Shutters Battery Plant, Leaves Note Saying 'Gone Charging'

> A major Corvantis automaker closed a battery assembly site as electric-car plans cooled.  
> Cell orders from Belvaria were trimmed overnight.  
> Robot arms at the plant are being retrained as very expensive coat racks.  

- **Effects:** Battery Cells ▼ -7% · Electric Vehicles ▼ -6% · Industrial Robots ▼ -5%
- **Why:** A plant closure cuts cell demand and signals softer EV output and automation spending.
- **Visual concept:** A factory door with a handwritten note 'GONE CHARGING', a robot arm holding a coat and hat inside.
- **Image file:** `news-018.png`
- **Inspired by:** electrive, 2026-10-21: "GM shutters US battery assembly near Detroit"
- **Review:** Approved (owner review 2026-11-18)

### news-019 · EV Tariff Deadline Delayed Again; Calendar Manufacturers Thrilled

> Two trading partners agreed to push back planned tariffs on each other's electric cars and battery cells once more.  
> Car carriers stopped circling the harbor and finally docked.  
> Chip suppliers expect fresh orders for cars that can now actually be sold.  

- **Effects:** Electric Vehicles ▼ -6% · Battery Cells ▼ -5% · Logic Chips ▲ +5%
- **Why:** Avoided tariffs lower landed EV and battery costs; more car sales pull automotive chips.
- **Visual concept:** A giant desk calendar with dates crossed out and re-written, a car carrier ship finally docking with confetti.
- **Image file:** `news-019.png`
- **Inspired by:** electrive, 2026-11-12: "EU and UK could delay mutual EV tariffs once more"
- **Review:** Approved after editorial revision in v1.0.2 (owner, 2026-11-18)

### news-020 · Online Retail Titan Spends 10 Billion On Robots, Promises Humans Can Keep The Break Room

> A Corvantis e-commerce giant will pour 10 billion into robot-run warehouses.  
> Robot makers in Belvaria and Arvenia are hiring people to build things that don't need hiring.  
> Each robot needs chips, plus a server to tell it where the socks are.  

- **Effects:** Industrial Robots ▲ +12% · Logic Chips ▲ +5% · AI Servers ▲ +5%
- **Why:** A large automation order lifts robot demand and the chips and servers that run them.
- **Visual concept:** A warehouse full of small robots carrying boxes, one robot guarding a break room door with a 'HUMANS ONLY' sign.
- **Image file:** `news-020.png`
- **Inspired by:** FreightWaves, 2026-06-08: "Robots drive $10B Amazon investment for European fulfillment centers"
- **Review:** Approved (owner review 2026-11-18)

### news-021 · Robot Orders Jump A Quarter; Robots Reportedly 'Not Surprised'

> Corvantis factories ordered a quarter more robots last quarter than a year ago.  
> Robot builders in Belvaria are working overtime, which the robots find ironic.  
> Steel and chip suppliers report brisk business in arms, joints and tiny brains.  

- **Effects:** Industrial Robots ▲ +10% · Steel ▲ +5% · Logic Chips ▲ +5%
- **Why:** Strong robot orders raise robot prices and pull steel structures and controller chips.
- **Visual concept:** A robot standing on a podium holding an order form, rising bar chart behind it, robot-arm crowd cheering.
- **Image file:** `news-021.png`
- **Inspired by:** The Robot Report, 2026-10-28: "North American robot orders climb 24.8% in Q3 of 2026, says A3"
- **Review:** Approved (owner review 2026-11-18)

### news-022 · Experts Warn Power Chips May Be The Next Shortage; Power Chips Agree

> Industry watchers flagged tightening supply of power chips used in cars, grids and factories.  
> Corvantis automakers began hoarding chips in their glove compartments.  
> Robot builders checked their drawers, then checked them again.  

- **Effects:** Logic Chips ▲ +10% · Electric Vehicles ▲ +6% · Industrial Robots ▲ +5%
- **Why:** A feared power-chip shortage lifts mature-node chip prices and the vehicles and robots that need them.
- **Visual concept:** A tiny power chip on a stage with a megaphone, a car glovebox stuffed with chips, worried robot peeking.
- **Image file:** `news-022.png`
- **Inspired by:** Semiconductor Digest, 2026-06-11: "Will Power Semiconductors Become the Next Component Crisis?"
- **Review:** Approved (owner review 2026-11-18)

### news-023 · World's Biggest Power-Chip Fab Opens; Ribbon Cut With Very Precise Scissors

> A huge new fab for power and analog chips started production in Arvenia, easing fears of a squeeze.  
> Corvantis carmakers quietly released the chips hidden in their glove compartments.  
> Laptop makers expect fewer excuses from suppliers.  

- **Effects:** Logic Chips ▼ -8% · Electric Vehicles ▼ -5% · Laptops & PCs ▼ -5%
- **Why:** Large new mature-node capacity lowers chip prices and eases component costs for cars and PCs.
- **Visual concept:** A ribbon-cutting at a giant fab with oversized precision scissors, chips streaming out like confetti.
- **Image file:** `news-023.png`
- **Inspired by:** Semiconductor Digest, 2026-07-02: "Infineon Opens the World’s Largest Fab for Power Semiconductors and Analog/Mixed-Signal Technologies in Dresden"
- **Review:** Approved (owner review 2026-11-18)

### news-024 · Corvantis Data Centers Short On Power; Engineers Consider Hamster Wheels

> Planned data centers in Corvantis need nearly twice the power the grid can supply.  
> Power-chip makers see a bright future, unlike the dimmed server halls.  
> Gas suppliers have started sending flowers to data-center landlords.  

- **Effects:** Logic Chips ▲ +7% · AI Servers ▼ -6% · LNG ▲ +6%
- **Why:** Power scarcity delays server deployments but lifts power-electronics chips and gas-fired generation demand.
- **Visual concept:** A dark server hall powered by a line of hamster wheels, a gas delivery man carrying a bouquet.
- **Image file:** `news-024.png`
- **Inspired by:** DIGITIMES Asia, 2026-11-16: "North American data center power deficit nears 100%, opening opportunity for power chips"
- **Review:** Approved (owner review 2026-11-18)

### news-025 · Companies Rediscover Owning Servers, Say It's 'Like Vinyl, But Louder'

> Sales of on-premises servers for AI and supercomputing jumped by a fifth this year.  
> Arvenia server assemblers are running out of screws, and nerve.  
> Accelerator and memory suppliers report a pleasant burning smell of demand.  

- **Effects:** AI Servers ▲ +10% · AI Accelerator Chips ▲ +6% · Memory Chips ▲ +5%
- **Why:** Strong server demand raises server prices and pulls accelerators and memory.
- **Visual concept:** A server rack styled as a jukebox spinning a vinyl record, hipster sysadmins nodding along.
- **Image file:** `news-025.png`
- **Inspired by:** The Register, 2026-11-04: "Bare metal boom: On-prem server sales for HPC and AI up 20% this year"
- **Review:** Approved (owner review 2026-11-18)

### news-026 · Social Media Giant Recycles Old Memory, Forgets To Buy New Servers

> A Corvantis platform shrank its server fleet by a quarter by pooling and reusing older memory.  
> Memory sellers are nervously checking who else read the blog post.  
> Accelerator vendors insist their chips cannot be reused as coasters.  

- **Effects:** AI Servers ▼ -7% · Memory Chips ▼ -7% · AI Accelerator Chips ▼ -5%
- **Why:** Reuse reduces new server and memory purchases and slightly cools accelerator demand.
- **Visual concept:** A recycling bin overflowing with memory sticks, a server rack sweating nervously, a chip being used as a coaster.
- **Image file:** `news-026.png`
- **Inspired by:** EE Times, 2026-08-12: "Meta Cuts Server Count 25% by Reusing Old Memory: Can Anyone Else Do It?"
- **Review:** Approved (owner review 2026-11-18)

### news-027 · Everything Store Now Sells AI Chips, Includes Free Two-Day Shipping

> A Corvantis cloud giant will sell its in-house AI chips to outside customers.  
> Established accelerator vendors called the move 'cute', then called an emergency meeting.  
> Foundries in Arvenia welcomed another very large order for custom silicon.  

- **Effects:** AI Accelerator Chips ▼ -8% · AI Servers ▼ -5% · Logic Chips ▲ +5%
- **Why:** New accelerator competition lowers accelerator and server pricing; custom chips add foundry demand.
- **Visual concept:** A cardboard delivery box with an arrow smile opening to reveal a glowing AI chip, rival chip CEOs gasping.
- **Image file:** `news-027.png`
- **Inspired by:** EE Times, 2026-06-19: "Amazon’s Newest Gambit: Selling AI Chips"
- **Review:** Approved (owner review 2026-11-18)

### news-028 · Big OLED Screens Boom; Living Rooms Report Feeling Watched

> Shipments of large OLED panels are set to grow almost a fifth this year.  
> Arvenia panel lines are running so hot the night shift wears sunglasses.  
> Laptop makers are upgrading screens to distract from the memory bill.  

- **Effects:** Display Panels ▲ +9% · Laptops & PCs ▲ +5% · Logic Chips ▲ +5%
- **Why:** Panel demand growth lifts panel prices, premium laptop prices and display-driver chip demand.
- **Visual concept:** A giant glowing OLED screen in a cozy living room with cartoon eyes, factory workers in sunglasses.
- **Image file:** `news-028.png`
- **Inspired by:** Semiconductor Digest, 2026-07-15: "Large-area OLED Shipments to Increase 18.8% YoY in 2026 Despite Economic Uncertainty and Component Price Hike"
- **Review:** Approved (owner review 2026-11-18)

### news-029 · Corvantis Approves Floating Gas Factory; Seagulls File Noise Complaint

> Regulators cleared a 5-billion offshore gas export platform, the first of its kind in Corvantis.  
> Gas buyers in Arvenia and Belvaria expect more cargoes and slightly less panic.  
> Data-center developers are already sketching gas turbines on napkins.  

- **Effects:** LNG ▼ -8% · Steel ▲ +5% · AI Servers ▲ +5%
- **Why:** More export capacity lowers expected LNG prices; platform construction uses steel; cheaper gas power aids data centers.
- **Visual concept:** A floating LNG platform at sea with seagulls holding protest signs, a napkin sketch of a data center.
- **Image file:** `news-029.png`
- **Inspired by:** FreightWaves, 2026-06-11: "FreightWaves Today: U.S. approves $5B offshore LNG export platform"
- **Review:** Approved (owner review 2026-11-18)

### news-030 · Belvaria Tech Titan Launches Yet Another Phone Brand; Marketing Team Runs Out Of Names

> A Belvaria electronics giant is reviving a budget phone line six years after selling its last one.  
> Panel and chip suppliers in Arvenia were told to 'make it cheap but make it shiny'.  
> Memory makers raised prices, out of habit.  

- **Effects:** Display Panels ▲ +6% · Logic Chips ▲ +5% · Memory Chips ▲ +5%
- **Why:** A new high-volume phone line adds demand for panels, processors and memory.
- **Visual concept:** A brainstorming whiteboard covered with crossed-out brand names, a shiny budget phone on a pedestal.
- **Image file:** `news-030.png`
- **Inspired by:** South China Morning Post, 2026-11-11: "China’s Huawei to roll out new smartphone brand Osta, 6 years after giving up Honor"
- **Review:** Approved (owner review 2026-11-18)


## Tier 2 - days 31-40 (10 episodes, 4 effects each)

Active countries: Arvenia (A), Belvaria (B), Corvantis (C) + Dalmora (D)

### news-031 · Lithium Drops A Quarter In A Month; Salt Flats Report Feeling Undervalued

> Lithium futures in Belvaria slumped 25% on worries that battery demand is cooling.  
> Dalmora's salt-flat ministers held an emergency meeting in hard hats.  
> Funds fleeing battery metals parked their money in copper instead.  

- **Effects:** Lithium ▼ -18% · Battery Cells ▼ -7% · Electric Vehicles ▼ -5% · Copper ▲ +5%
- **Why:** A lithium sell-off lowers cell and EV costs; money rotating out of battery metals supports copper.
- **Visual concept:** A lithium crystal sliding down a salt-flat slope, ministers in hard hats around a tiny table, a copper coil sunbathing.
- **Image file:** `news-031.png`
- **Inspired by:** Bloomberg, 2026-09-30: "Lithium Plunges 25% in China on Fears Over Battery Demand Growth"
- **Review:** Approved (owner review 2026-11-18)

### news-032 · Court Shuts Dalmora Lithium Mine; Miners Told To Put The Rocks Back

> A Dalmora court ordered a major lithium mine to halt operations.  
> Battery makers in Arvenia and Belvaria started counting their stockpiles twice.  
> Solar developers who bundle storage quietly postponed a few projects.  

- **Effects:** Lithium ▲ +14% · Battery Cells ▲ +5% · Electric Vehicles ▲ +5% · Solar Panels ▼ -5%
- **Why:** Lost mine supply lifts lithium and battery costs; dearer storage delays some solar-plus-storage projects.
- **Visual concept:** A judge's gavel coming down on a mine entrance, miners carrying rocks back inside, a stockpile counter clicking.
- **Image file:** `news-032.png`
- **Inspired by:** The Northern Miner, 2026-10-01: "Brazil court shuts Sigma Lithium mine"
- **Review:** Approved (owner review 2026-11-18)

### news-033 · Rare Earths Cost A Fortune Abroad; Magnets Start Asking For Raises

> Rare earths and minor metals outside Belvaria now cost many times more than inside it, as export curbs bite.  
> Dalmora's new magnet plants have become the most popular venue for business dinners.  
> EV makers short on motors are ordering fewer battery packs for now.  

- **Effects:** Rare Earth Magnets ▲ +18% · Tungsten & Antimony ▲ +8% · Electric Vehicles ▲ +5% · Battery Cells ▼ -5%
- **Why:** Export curbs widen scarcity premiums for magnets and minor metals; motor shortages slow EV builds and cell orders.
- **Visual concept:** A horseshoe magnet in a business suit holding a sign 'PAY ME', a split price board showing cheap vs expensive.
- **Image file:** `news-033.png`
- **Inspired by:** Bloomberg, 2026-11-10: "Rare Earth Price Gap Flags Supply Strains Ahead of Trump-Xi Meet"
- **Review:** Approved (owner review 2026-11-18)

### news-034 · Table Salt Battery Breakthrough Leaves Lithium Feeling Salty

> Belvaria cell makers say sodium-ion batteries are finally good enough for cars and grid storage.  
> Dalmora's lithium miners were seen Googling 'how to mine table salt'.  
> Cheaper storage has solar developers dusting off shelved projects.  

- **Effects:** Lithium ▼ -10% · Battery Cells ▼ -6% · Electric Vehicles ▼ -5% · Solar Panels ▲ +6%
- **Why:** A substitute chemistry cuts lithium demand and cell costs; cheaper storage revives solar demand.
- **Visual concept:** A salt shaker plugged into a car like a battery, a lithium rock frowning, solar panels unfolding happily.
- **Image file:** `news-034.png`
- **Inspired by:** Bloomberg, 2026-04-21: "Lithium Rival Sodium Is Making a Battery Breakthrough For EVs, Energy Storage"
- **Review:** Approved (owner review 2026-11-18)

### news-035 · Corvantis Carmaker Ghosts Magnet Factory; Magnets Feel Repelled

> A Corvantis automaker backed out of a deal to buy from a planned domestic magnet plant.  
> Magnet buyers fear fewer non-Belvaria suppliers, so magnet prices ticked up.  
> The automaker is also trimming battery and lithium plans, saying 'we just need space'.  

- **Effects:** Rare Earth Magnets ▲ +8% · Lithium ▼ -6% · Electric Vehicles ▼ -5% · Battery Cells ▼ -5%
- **Why:** A lost offtake deal threatens future magnet supply diversity, while cooling EV plans reduce battery-metal demand.
- **Visual concept:** A magnet sitting alone at a restaurant table with flowers, a car driving away, phone screen showing 'read 9:41'.
- **Image file:** `news-035.png`
- **Inspired by:** Automotive World, 2026-10-26: "GM walks away from US rare-earth magnet plant deal"
- **Review:** Approved (owner review 2026-11-18)

### news-036 · Energy Shock Hits Chip Demand; Data Centers Switch To 'Eco Mode'

> War-driven energy prices are rising fast enough to scare chip buyers in every active market.  
> Corvantis drillers are delighted; Arvenia fabs are pricing electricity per electron.  
> Server buyers are delaying orders until their power bills stop shouting.  

- **Effects:** Crude Oil ▲ +12% · LNG ▲ +10% · Memory Chips ▼ -7% · AI Servers ▼ -6%
- **Why:** An energy shock raises oil and gas while denting demand for memory and data-center servers.
- **Visual concept:** A data center with a big green 'ECO MODE' leaf button, oil and gas price arrows shooting up past the window.
- **Image file:** `news-036.png`
- **Inspired by:** CNBC, 2026-03-10: "How the Iran war and rising energy prices are threatening semiconductor demand"
- **Review:** Approved (owner review 2026-11-18)

### news-037 · Battery Projects Stuck In Grid Traffic; Utilities Honk At Each Other

> Corvantis storage projects are waiting years for grid connections.  
> Battery and solar sellers are holding inventory like very heavy umbrellas.  
> Utilities are buying copper and steel to finally widen the road.  

- **Effects:** Battery Cells ▼ -8% · Solar Panels ▼ -6% · Copper ▲ +7% · Steel ▲ +5%
- **Why:** Interconnection delays cut battery and solar demand while grid upgrades raise copper and steel demand.
- **Visual concept:** A traffic jam of battery containers on a highway leading to a tiny substation, utility trucks honking.
- **Image file:** `news-037.png`
- **Inspired by:** Bloomberg, 2026-08-15: "US Battery Storage Projects Stall as Utilities Struggle With Grid Upgrades"
- **Review:** Approved (owner review 2026-11-18)

### news-038 · Corvantis Defense Ministry Funds Tungsten Mine Reboot, Insists It Is Not A Heavy-Metal Band

> Corvantis's defense ministry is backing a 150-million restart of a shuttered tungsten mine.  
> Traders expect more supply outside Belvaria's tightly licensed refineries.  
> The reboot needs steel, diesel and roughly one thousand safety vests.  

- **Effects:** Tungsten & Antimony ▼ -12% · Rare Earth Magnets ▼ -5% · Steel ▲ +5% · Crude Oil ▲ +5%
- **Why:** State-backed supply eases minor-metal and critical-mineral risk premiums; restart works consume steel and fuel.
- **Visual concept:** A mine entrance with a power button being pressed by a general, a heavy-metal band poster crossed out.
- **Image file:** `news-038.png`
- **Inspired by:** The Northern Miner, 2026-09-14: "Pentagon backs $150M Blue Moon tungsten restart"
- **Review:** Approved (owner review 2026-11-18)

### news-039 · Laptop Prices Rise; Shoppers Asked To Remember The Good Old Days

> Memory costs are now showing up on laptop price tags across Corvantis.  
> Retailers are selling fewer units, so panel and processor orders are shrinking.  
> Dalmora shoppers report the cheapest laptop now costs one small copper ingot.  

- **Effects:** Laptops & PCs ▲ +8% · Memory Chips ▲ +6% · Display Panels ▼ -5% · Logic Chips ▼ -5%
- **Why:** Memory costs pass through to laptops, while lower unit sales trim panel and processor orders.
- **Visual concept:** A laptop with a price tag growing like Pinocchio's nose, shoppers holding nostalgic photos.
- **Image file:** `news-039.png`
- **Inspired by:** CNBC, 2026-06-26: "Rise in memory chip costs puts pressure on retailers of laptops and smartphones"
- **Review:** Approved (owner review 2026-11-18)

### news-040 · Dalmora Bankrolls Rare-Earth Project; Magnets Breathe Easier

> Dalmora's government will put 180 million into a new rare-earth processing project.  
> Robot and EV makers expect a second source of magnets in a few years.  
> Construction crews are ordering steel by the shipload.  

- **Effects:** Rare Earth Magnets ▼ -7% · Industrial Robots ▼ -5% · Electric Vehicles ▼ -5% · Steel ▲ +5%
- **Why:** New non-dominant supply eases magnet prices and motor costs; plant construction uses steel.
- **Visual concept:** A treasury vault door opening onto a rare-earth plant, a magnet doing breathing exercises on a yoga mat.
- **Image file:** `news-040.png`
- **Inspired by:** The Northern Miner, 2026-10-27: "Australia to fund rare earths project with A$180M"
- **Review:** Approved (owner review 2026-11-18)


## Tier 3 - days 41-50 (10 episodes, 5 effects each)

Active countries: Arvenia (A), Belvaria (B), Corvantis (C) + Dalmora (D) + Estovia (E)

### news-041 · Estovia Hints At Nickel Cuts; Smelters Turn Down The Volume

> Estovia may curb nickel output, sending prices past a nine-month range.  
> Smelters there burn coal for power, so less smelting means less coal demand.  
> Battery, stainless-steel and EV makers checked their budgets nervously.  

- **Effects:** Nickel ▲ +16% · Thermal Coal ▼ -6% · Battery Cells ▲ +5% · Steel ▲ +5% · Electric Vehicles ▲ +5%
- **Why:** Output cuts lift nickel and nickel-using goods; captive coal-fired smelting demand falls.
- **Visual concept:** A nickel smelter with a giant volume knob being turned down, coal carts rolling away unused.
- **Image file:** `news-041.png`
- **Inspired by:** Bloomberg, 2026-10-21: "Nickel Rallies Past $16,000 on Prospect of Indonesia Output Cuts"
- **Review:** Approved (owner review 2026-11-18)

### news-042 · Nickel Shortage Cancelled; Surplus Arrives Wearing The Same Hat

> Forecasters now expect too much nickel instead of too little.  
> Battery and stainless buyers stopped panic-buying and started haggling.  
> Funds dumped nickel for scarcer minor metals, which enjoyed the attention.  

- **Effects:** Nickel ▼ -12% · Battery Cells ▼ -5% · Steel ▼ -5% · Electric Vehicles ▼ -5% · Tungsten & Antimony ▲ +5%
- **Why:** A surplus outlook lowers nickel and nickel-using goods; speculative money rotates into tighter minor metals.
- **Visual concept:** A forecaster flipping a sign from SHORTAGE to SURPLUS, both words wearing the same top hat.
- **Image file:** `news-042.png`
- **Inspired by:** The Northern Miner, 2026-10-14: "Nickel shortage forecast flips to surplus"
- **Review:** Approved (owner review 2026-11-18)

### news-043 · Estovian Coal Gets Tight; Even The Coal Is Holding Its Breath

> Coal supply from Estovia is tightening as stockpiles and loading slow.  
> Utilities are switching to gas and hurrying solar orders, nudging both up.  
> Estovian data campuses delayed openings until their power bills calm down.  

- **Effects:** Thermal Coal ▲ +12% · LNG ▲ +6% · Nickel ▲ +5% · Solar Panels ▲ +5% · AI Servers ▼ -5%
- **Why:** Tight coal lifts coal and gas (fuel switching) and coal-powered nickel smelting costs, pushes utilities toward solar, and delays power-hungry servers.
- **Visual concept:** A lump of coal holding its breath with puffed cheeks, a jetty with only a few loaders moving.
- **Image file:** `news-043.png`
- **Inspired by:** Hellenic Shipping News, 2026-11-04: "Indonesia thermal coal tightness shifts from underground to above ground"
- **Review:** Approved (owner review 2026-11-18)

### news-044 · Belvaria Buys Less Imported Coal; Coal Ships Take A Long Lunch

> Belvaria's coal imports fell as more domestic power came from the sun.  
> Coal carriers from Estovia are idling at anchor, playing cards.  
> Solar and battery suppliers were invited to the next energy ministry meeting.  

- **Effects:** Thermal Coal ▼ -8% · LNG ▼ -5% · Steel ▼ -5% · Solar Panels ▲ +6% · Battery Cells ▲ +5%
- **Why:** Weaker import demand lowers coal and gas; renewables gain share, lifting solar and storage demand.
- **Visual concept:** Coal ships anchored in a row with sailors playing cards on deck, a solar panel holding a meeting invitation.
- **Image file:** `news-044.png`
- **Inspired by:** Hellenic Shipping News, 2026-11-04: "India: Coal Imports Decline 5.83% To 104.57 MT, Blending Purchases Fall 35.23%"
- **Review:** Approved (owner review 2026-11-18)

### news-045 · Sixteen Billion For Offshore Wind; Seagulls Demand Royalties

> Investors finalised a 16-billion plan for giant offshore wind farms.  
> Turbine, tower-steel and cable makers are booking orders into next decade.  
> Coal and gas plants were asked to start thinking about retirement hobbies.  

- **Effects:** Wind Turbines ▲ +10% · Steel ▲ +6% · Copper ▲ +5% · Thermal Coal ▼ -5% · LNG ▼ -5%
- **Why:** A large wind pipeline lifts turbine, steel and copper demand while displacing future fossil generation.
- **Visual concept:** A row of offshore wind turbines at sunset with seagulls holding royalty invoices, a coal plant knitting.
- **Image file:** `news-045.png`
- **Inspired by:** Power Technology, 2026-11-11: "RWE, KKR finalise $16bn investment for UK offshore wind projects"
- **Review:** Approved (owner review 2026-11-18)

### news-046 · Belvaria Hints It Could Squeeze Magnets If Corvantis Squeezes Chips

> Analysts say Belvaria may tighten rare-earth exports if Corvantis escalates chip curbs.  
> Magnet and minor-metal prices jumped on the mere hint.  
> Corvantis, worried, is said to be softening talk of new chip restrictions.  

- **Effects:** Rare Earth Magnets ▲ +14% · Tungsten & Antimony ▲ +10% · Electric Vehicles ▲ +5% · Wind Turbines ▲ +5% · AI Accelerator Chips ▼ -6%
- **Why:** Retaliation risk lifts magnets and minor metals plus magnet-using goods; expected easing of chip curbs trims accelerator scarcity.
- **Visual concept:** Two giant hands arm-wrestling over a table, one holding a magnet, the other a chip, nervous traders watching.
- **Image file:** `news-046.png`
- **Inspired by:** South China Morning Post, 2026-11-13: "China could tighten rare earths exports if US escalates chip curbs over Nvidia: analysts"
- **Review:** Approved (owner review 2026-11-18)

### news-047 · Corvantis Gets Its Own Nickel Refinery; Estovian Smelters Raise An Eyebrow

> A 502-million nickel refinery is planned in Corvantis to cut reliance on imports.  
> Battery and EV makers expect cheaper, closer nickel in a few years.  
> Builders ordered steel before the ink dried; coal jetties that feed Estovian smelters sighed.  

- **Effects:** Nickel ▼ -7% · Battery Cells ▼ -5% · Electric Vehicles ▼ -5% · Steel ▲ +5% · Thermal Coal ▼ -5%
- **Why:** New refining capacity eases nickel and cell costs; construction uses steel; less reliance on coal-powered smelting trims coal demand.
- **Visual concept:** A shiny nickel refinery with a ribbon, an Estovian smelter raising one pixel eyebrow across the sea.
- **Image file:** `news-047.png`
- **Inspired by:** The Northern Miner, 2026-10-06: "Westwin to build $502M nickel refinery in Mississippi"
- **Review:** Approved (owner review 2026-11-18)

### news-048 · Battery Busy Season Arrives; Lithium Bulls Polish Their Horns

> Belvaria battery factories are heading into their busiest months.  
> Lithium and nickel sellers in Dalmora and Estovia raised prices to match.  
> Solar developers paying more for storage put a few projects back in the drawer.  

- **Effects:** Lithium ▲ +10% · Battery Cells ▲ +6% · Nickel ▲ +5% · Electric Vehicles ▲ +5% · Solar Panels ▼ -5%
- **Why:** Seasonal cell demand lifts lithium, nickel and cells; dearer storage delays some solar projects.
- **Visual concept:** A bull with lithium-crystal horns being polished in front of a busy battery factory.
- **Image file:** `news-048.png`
- **Inspired by:** Bloomberg, 2026-06-18: "Lithium Bulls Eye Demand Support as China Heads For Busy Season"
- **Review:** Approved (owner review 2026-11-18)

### news-049 · Belvaria Cell Giant Opens Factory Abroad; Batteries Now Come With A Passport

> Belvaria's largest cell maker started trial production at a new overseas plant.  
> More cells mean cheaper packs for carmakers, who pretended to be unsurprised.  
> The plant is buying lithium, nickel and a small army of robot arms.  

- **Effects:** Battery Cells ▼ -7% · Electric Vehicles ▼ -5% · Lithium ▲ +5% · Nickel ▲ +5% · Industrial Robots ▲ +5%
- **Why:** New cell capacity lowers cell and EV costs while raising demand for battery metals and automation.
- **Visual concept:** A battery cell holding a tiny passport at an airport gate, robot arms waving from a new factory.
- **Image file:** `news-049.png`
- **Inspired by:** Just Auto, 2026-09-25: "CATL starts trial battery cell production at new plant in Hungary"
- **Review:** Approved (owner review 2026-11-18)

### news-050 · Solar Industry Breaks Up With Silver, Starts Dating Copper

> Panel makers are racing to replace pricey silver contacts with copper and nickel.  
> Copper demand ticked up; nickel got a surprise invitation too.  
> Cheaper contacts mean cheaper panels, which the panels find flattering.  

- **Effects:** Copper ▲ +8% · Nickel ▲ +5% · Solar Panels ▼ -5% · Wind Turbines ▲ +5% · Electric Vehicles ▲ +5%
- **Why:** Solar metallization shifts to copper and nickel, lifting their prices and copper-heavy goods while trimming module costs.
- **Visual concept:** A solar panel handing back a silver ring and holding hands with a copper wire, a nickel coin photobombing.
- **Image file:** `news-050.png`
- **Inspired by:** pv magazine, 2026-11-16: "Silver prices find $50 floor as solar industry seeks to accelerate shift toward copper"
- **Review:** Approved (owner review 2026-11-18)


## Tier 4 - days 51-60 (10 episodes, 6 effects each)

Active countries: Arvenia (A), Belvaria (B), Corvantis (C) + Dalmora (D) + Estovia (E) + Feronica (F)

### news-051 · Feronica Lithography Maker Raises Outlook; Chip Tools Now Booked Like Concert Tickets

> Feronica's lithography champion raised its forecast and will build more extreme-ultraviolet machines.  
> Tool prices firmed while chip buyers expect more supply once the new fabs light up.  
> Fabs need tungsten for wiring and transformers for power, so those rose too.  

- **Effects:** Chipmaking Equipment ▲ +12% · Memory Chips ▼ -5% · Logic Chips ▼ -5% · AI Accelerator Chips ▼ -5% · Tungsten & Antimony ▲ +5% · Power Transformers ▲ +5%
- **Why:** Strong tool demand lifts equipment prices; expected chip capacity eases chip prices; fab build-outs pull tungsten and grid gear.
- **Visual concept:** A giant lithography machine on a concert stage with fans holding glow-sticks, a ticket booth labelled SOLD OUT.
- **Image file:** `news-051.png`
- **Inspired by:** EE Times, 2026-07-17: "ASML Raises Outlook, Plans More EUV Capacity"
- **Review:** Approved (owner review 2026-11-18)

### news-052 · Humanoid Startup Reveals Revenue; Investors Count It Twice To Be Sure

> A celebrated humanoid maker disclosed revenue smaller than its marketing budget.  
> Factory buyers in every active market went back to trusty robot arms.  
> Magnet, battery and AI-chip suppliers trimmed their humanoid forecasts.  

- **Effects:** Humanoid Robots ▼ -12% · Industrial Robots ▲ +6% · Rare Earth Magnets ▼ -5% · Battery Cells ▼ -5% · AI Accelerator Chips ▼ -5% · Logic Chips ▼ -5%
- **Why:** A hype check lowers humanoid prices and their component demand; buyers favor proven industrial robots.
- **Visual concept:** A humanoid robot holding a tiny coin on stage, investors with magnifying glasses, a robot arm smugly folding arms.
- **Image file:** `news-052.png`
- **Inspired by:** The Robot Report, 2026-09-07: "Agility Robotics reports $1.8M revenue ahead of humanoid SPAC"
- **Review:** Approved (owner review 2026-11-18)

### news-053 · Feronica Carmaker Hires Humanoids; Union Asks If They Want Dental

> A leading carmaker will put humanoid robots on assembly lines in every plant.  
> Humanoid makers in Feronica and Belvaria expect a long order book.  
> Classic robot-arm orders wobbled as planners redrew factory floors.  

- **Effects:** Humanoid Robots ▲ +15% · Rare Earth Magnets ▲ +6% · Battery Cells ▲ +5% · Logic Chips ▲ +5% · AI Accelerator Chips ▲ +5% · Industrial Robots ▼ -6%
- **Why:** A large humanoid program lifts humanoid and component demand while displacing some conventional robot orders.
- **Visual concept:** Humanoid robots in hard hats lined up on a car assembly line, a union rep handing one a dental plan brochure.
- **Image file:** `news-053.png`
- **Inspired by:** Just Auto, 2026-09-21: "Toyota to deploy humanoid robots at its global plants from 2028"
- **Review:** Approved (owner review 2026-11-18)

### news-054 · Transformer Wait Times Hit 30 Months; Customers Advised To Bring Snacks

> Feronica's biggest transformer maker now quotes waits of more than two and a half years.  
> Copper and electrical steel are booked as fast as the factories can coil them.  
> Data centers and wind farms are stuck waiting for a plug, and their excavators sit idle.  

- **Effects:** Power Transformers ▲ +18% · Copper ▲ +6% · Steel ▲ +5% · AI Servers ▼ -6% · Wind Turbines ▼ -5% · Construction Machinery ▼ -5%
- **Why:** Transformer scarcity raises transformer, copper and steel prices and delays grid-connected projects and their construction work.
- **Visual concept:** A long queue of data centers and wind turbines holding numbered tickets at a transformer counter, snacks in hand.
- **Image file:** `news-054.png`
- **Inspired by:** Nikkei Asia, publication date unverified: "Wait times for Hitachi Energy transformers hit more than 30 months"
- **Review:** Approved (owner review 2026-11-18)

### news-055 · Electrical Gear Maker Builds New Plant; Transformers Line Up To Be Born

> A large electrical-equipment maker will spend 250 million on new transformer and generator lines.  
> Transformer buyers expect shorter queues, if not shorter tempers.  
> The build-out needs copper, steel, excavators and gas-fired backup for the data centers it serves.  

- **Effects:** Power Transformers ▼ -8% · Copper ▲ +5% · Steel ▲ +5% · AI Servers ▲ +5% · Construction Machinery ▲ +5% · LNG ▲ +5%
- **Why:** New capacity eases transformer prices; the build-out and data-center backup power lift copper, steel, machinery, servers and gas.
- **Visual concept:** A factory conveyor belt producing baby transformers in tiny cribs, excavators digging foundations nearby.
- **Image file:** `news-055.png`
- **Inspired by:** Bloomberg, 2026-11-12: "Brazil’s WEG to Invest $250 Million in Mexico for Data Center Infrastructure"
- **Review:** Approved (owner review 2026-11-18)

### news-056 · Driverless Excavators Raise A Billion; Shovels Feel Underqualified

> A startup turning excavators into self-driving diggers has raised nearly a billion.  
> Construction-machinery sellers in Feronica and Belvaria report surging orders.  
> The new diggers run on batteries, and investors cooled on humanoids: 'robots with buckets are more relatable'.  

- **Effects:** Construction Machinery ▲ +12% · Industrial Robots ▲ +5% · Logic Chips ▲ +5% · Crude Oil ▼ -5% · Battery Cells ▲ +5% · Humanoid Robots ▼ -5%
- **Why:** Autonomy demand lifts excavator prices and their chips and batteries; electric diggers trim diesel demand; capital shifts away from humanoids.
- **Visual concept:** A yellow excavator wearing VR goggles digging alone, a shovel leaning on a wall reading a self-help book.
- **Image file:** `news-056.png`
- **Inspired by:** The Robot Report, 2026-10-26: "Bedrock Robotics nears $1B in total funding as demand for autonomous heavy equipment surges"
- **Review:** Approved (owner review 2026-11-18)

### news-057 · Chip-Tool Maker Expands Factory; Tools Now Making Tools That Make Chips

> A Corvantis equipment giant is expanding its Estovian factory to make more chip tools.  
> More tools now means more chips later, so chip prices eased a touch.  
> The expansion needs excavators for the foundations and a substation's worth of transformers.  

- **Effects:** Chipmaking Equipment ▼ -6% · AI Accelerator Chips ▼ -5% · Logic Chips ▼ -5% · Memory Chips ▼ -5% · Power Transformers ▲ +5% · Construction Machinery ▲ +5%
- **Why:** More tool capacity eases equipment and future chip prices; factory construction lifts machinery and grid equipment.
- **Visual concept:** A robot tool building a smaller robot tool which builds a chip, Russian-doll style, under a factory roof.
- **Image file:** `news-057.png`
- **Inspired by:** Semiconductor Digest, 2026-06-10: "Applied Materials Expands Singapore Manufacturing to Support AI Chip Demand"
- **Review:** Approved (owner review 2026-11-18)

### news-058 · Belvaria Ships Humanoids By The Boatload; Prices Fall, Magnets Rise

> Belvaria factories are now shipping more humanoids than anyone else.  
> Mass production is pushing humanoid prices down fast.  
> Each one needs magnets, batteries, chips and memory, so those suppliers cheered.  

- **Effects:** Humanoid Robots ▼ -8% · Rare Earth Magnets ▲ +6% · Battery Cells ▲ +5% · Logic Chips ▲ +5% · Memory Chips ▲ +5% · Industrial Robots ▼ -5%
- **Why:** Scale lowers humanoid prices while raising demand for their components; cheap humanoids compete with robot arms.
- **Visual concept:** A cargo ship stacked with humanoid robots waving from the containers, a magnet cheering on the dock.
- **Image file:** `news-058.png`
- **Inspired by:** CNBC, 2026-04-21: "China ships more humanoid robots than the U.S."
- **Review:** Approved (owner review 2026-11-18)

### news-059 · Grid Upgrade Orders 398 Million In Transformers; Electrons Get A Wider Highway

> A national grid operator signed a 398-million deal for new transformers.  
> Copper, steel, wind and solar suppliers all expect to plug into the expansion.  
> Gas peaker plants were told the grid may need them a little less.  

- **Effects:** Power Transformers ▲ +8% · Copper ▲ +6% · Steel ▲ +5% · Wind Turbines ▲ +5% · Solar Panels ▲ +5% · LNG ▼ -5%
- **Why:** Grid orders lift transformers, copper and steel and enable renewables, trimming expected gas peaker demand.
- **Visual concept:** Electrons in tiny cars driving on a widened highway built of transformers, wind turbines and solar panels cheering.
- **Image file:** `news-059.png`
- **Inspired by:** Power Technology, 2026-09-28: "Hitachi signs $398m transformer deal to support France’s grid expansion"
- **Review:** Approved (owner review 2026-11-18)

### news-060 · Big Bank Predicts Copper To Fifteen Thousand; Copper Begins Shopping For Yachts

> A major bank forecasts copper climbing well above today's prices by the end of next year.  
> Miners ordered more excavators; grid and wind builders braced for pricier wire.  
> The bank says electrons are the new barrels, which oil did not appreciate.  

- **Effects:** Copper ▲ +10% · Construction Machinery ▲ +6% · Power Transformers ▲ +5% · Wind Turbines ▲ +5% · Electric Vehicles ▲ +5% · Crude Oil ▼ -5%
- **Why:** A bullish copper outlook lifts copper and copper-intensive goods and mine equipment; the electrification narrative weighs on oil.
- **Visual concept:** A copper ingot in sunglasses browsing a yacht catalogue, an oil barrel looking offended in the background.
- **Image file:** `news-060.png`
- **Inspired by:** Hellenic Shipping News, 2026-11-13: "Goldman sees copper climbing to $15,600 per ton by December 2027"
- **Review:** Approved (owner review 2026-11-18)
