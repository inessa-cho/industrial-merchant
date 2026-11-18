"""Canonical Midjourney subject per approved episode (hand-written, 2026-11-18).

Each entry simplifies the approved `visual_concept` for a 1:1 thumbnail: one or two central subjects, the same
joke, and no readable text, numbers, signs, real logos or pixel-art references (those were turned into symbols).
build_episodes.py appends STYLE_SUFFIX to form `image_prompt_suggestion`; build_midjourney_prompts.py renders
prompts/midjourney/. Changing a subject changes only that derived prompt field, never the narrative or effects.
"""

STYLE_SUFFIX = ("Simple newspaper editorial cartoon spot illustration, humorous industrial caricature, thick irregular black ink "
                "outlines, loose hand-drawn strokes, rough flat coloring, limited color palette, exaggerated proportions, iconic "
                "composition, plain white background, instantly recognizable at thumbnail size --ar 1:1 --no text, letters, numbers, "
                "speech bubbles, captions, logos, watermark, detailed backgrounds, photorealism, 3d render, pixel art")

SUBJECTS = {
    "news-001": "A tiny engineer in a white cleanroom bunny suit frantically pressing the buttons of a chip vending machine whose every slot glows empty red",
    "news-002": "A giant crane shaped like tweezers lowering a glowing memory chip onto the roof of a huge chip factory, a neighbor in hair curlers covering their ears",
    "news-003": "A smartphone squeezed in a giant workshop vice with bulging eyes and sweat drops, tiny chips popping out like seeds",
    "news-004": "A row of panicked laptops leaping off the edge of an office desk like lemmings, one laptop clutching a plunging arrow",
    "news-005": "A stern customs officer slamming a giant red stamp onto a crate of glowing AI chips, a wobbling stack of paperwork taller than the crate",
    "news-006": "A server rack with its coin slot taped shut with a big X of tape, sleepy chip characters napping in a hammock beside it",
    "news-007": "A small oil tanker squeezed into a narrow rocky strait under cartoon smoke puffs, a startled trader spilling a huge cup of coffee",
    "news-008": "A weather forecaster pointing at an enormous oily puddle on the horizon, a line of tiny oil tankers floating in it",
    "news-009": "A colossal gas plant with a giant round pause button being pressed, an auctioneer banging a gavel beside a small LNG tanker",
    "news-010": "A frosted gas pressure gauge with its needle shooting past the top into the red, a shivering shopkeeper in a scarf weighing a loaf of bread against a blue gas flame on a balance scale",
    "news-011": "A proud copper coil wearing a crown on a winner's podium, tiny copper pennies carrying little briefcases bowing before it",
    "news-012": "A copper ingot sliding gleefully down a steep playground slide shaped like a falling chart, a steel beam and an oil barrel sliding right behind it",
    "news-013": "A stern steel mill topped with a giant clock tower, robot arms lined up at its gate holding measuring tapes",
    "news-014": "A forklift buckling under a towering, wobbling stack of order papers, an exhausted factory manager pleading with a patient robot arm",
    "news-015": "A gloomy solar panel sitting in the shade of a giant tariff umbrella with a frowning sun sticker on its frame, a sulking steel mounting bracket beside it",
    "news-016": "Two solar installers jousting with solar panels as lances, a deflating inflatable sun sagging behind them",
    "news-017": "Giant grid battery containers wearing sunglasses partying on a beach, a solar panel dancing beside them",
    "news-018": "A shut factory door with a note showing a lightning bolt pinned to it, a robot arm inside slipping on a coat and hat to leave",
    "news-019": "A giant desk calendar with its pages scribbled out again and again, a car carrier ship finally docking under a burst of confetti",
    "news-020": "Little warehouse robots scurrying past with boxes, one tough robot bouncer guarding a break room door marked with a coffee mug symbol",
    "news-021": "A smug robot standing on a winner's podium holding an order form, a rising bar chart behind it",
    "news-022": "A tiny power chip shouting into a megaphone on a stage, a worried robot peeking out from behind the curtain",
    "news-023": "A ribbon-cutting at a giant chip factory with oversized precision scissors, chips bursting out like confetti",
    "news-024": "A dark server rack powered by a row of hamsters running in wheels, an engineer scratching their head",
    "news-025": "A server rack styled as a retro jukebox spinning a vinyl record, a bearded sysadmin in headphones nodding along",
    "news-026": "A recycling bin overflowing with old memory sticks, a nervous server rack sweating beside it with a chip used as a coffee coaster",
    "news-027": "A plain cardboard delivery box with a grinning face bursting open to reveal a glowing AI chip, a shocked rival chip mascot gasping",
    "news-028": "A giant glowing flat-screen TV with cartoon eyes peering into a cozy living room, a startled armchair leaning away",
    "news-029": "A floating gas factory platform at sea, angry seagulls holding blank protest placards above it",
    "news-030": "An exhausted marketer slumped against a whiteboard covered in scribbled-out doodles, a shiny budget phone on a pedestal",
    "news-031": "A dejected lithium crystal sliding down a white salt-flat slope, a copper coil sunbathing smugly at the bottom",
    "news-032": "A giant judge's gavel slamming down on a mine entrance, miners sheepishly carrying rocks back inside",
    "news-033": "A horseshoe magnet in a business suit holding out its hand for a raise, eyeing a pile of coins greedily",
    "news-034": "A salt shaker plugged into an electric car like a battery, a lithium rock frowning in the corner",
    "news-035": "A lonely horseshoe magnet sitting at a restaurant table holding a wilting flower, a car driving away out the door",
    "news-036": "A data center wearing a giant green leaf like a hat, oil and gas price arrows shooting up past its window",
    "news-037": "A traffic jam of honking battery containers on a road leading to one tiny substation",
    "news-038": "A general covered in medals pressing a giant power button on a mine entrance, a crossed-out electric guitar nearby",
    "news-039": "A laptop whose price tag grows like a long cartoon nose, a shopper clutching an old nostalgic photo",
    "news-040": "A treasury vault door swinging open, a calm horseshoe magnet doing breathing exercises on a yoga mat in front of it",
    "news-041": "A hand turning down a giant volume knob on a nickel smelter, coal carts rolling away unused",
    "news-042": "Two piles of nickel pellets wearing the same top hat, one tiny and one huge, a baffled forecaster looking from one to the other",
    "news-043": "A lump of coal holding its breath with puffed-out cheeks on a quiet loading jetty",
    "news-044": "Coal ships anchored in a row with bored sailors playing cards on deck, a smug solar panel waving at them",
    "news-045": "Offshore wind turbines at sea with seagulls handing them invoices, a coal plant on the shore knitting a scarf",
    "news-046": "Two giant hands arm-wrestling over a table, one gripping a magnet and the other a microchip, a nervous trader peeking over the edge",
    "news-047": "A shiny new nickel refinery wrapped in a ribbon bow, an old smelter across the sea raising one exaggerated eyebrow",
    "news-048": "A bull with lithium-crystal horns having its horns polished, a busy battery factory puffing behind it",
    "news-049": "A battery cell holding a tiny passport at an airport gate, a robot arm waving goodbye from a new factory",
    "news-050": "A solar panel handing a ring back to a sulking silver bar while walking off hand in hand with a copper wire",
    "news-051": "A giant chip lithography machine performing on a concert stage, fans waving glow sticks",
    "news-052": "A humanoid robot proudly holding up one tiny coin on stage, investors squinting at it through huge magnifying glasses",
    "news-053": "Humanoid robots in hard hats on a car assembly line, a union rep handing one of them a giant toothbrush",
    "news-054": "A long queue of data centers and wind turbines holding snacks and waiting at a counter for a single electrical transformer",
    "news-055": "A factory conveyor belt delivering baby electrical transformers in tiny cribs",
    "news-056": "A yellow excavator wearing VR goggles digging all by itself, a shovel leaning on a wall reading a self-help book",
    "news-057": "A robot tool building a smaller robot tool that builds an even tinier chip, nesting-doll style",
    "news-058": "A cargo ship stacked high with waving humanoid robots, a horseshoe magnet cheering on the dock",
    "news-059": "Tiny cartoon electrons driving little cars along a wide highway made of electrical transformers",
    "news-060": "A copper ingot in sunglasses browsing a yacht catalogue, an offended oil barrel glaring from behind",
}
