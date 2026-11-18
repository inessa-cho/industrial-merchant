# Engine Benchmark (initial, Mac)

Engine 0.3.0 (identical to 0.2.0: 171 ms per scripted game, 351 games a minute, 37 MiB RSS; table below is from the 0.2.0 run). Produced by `python3 bench/benchmark.py --games 300`, run on 2026-11-18 on an Apple M1 (arm64), macOS 15.7, Python 3.15.2, single process and single thread. Flip-2 / Termux has **not** been measured; nothing was deployed there.

## Results

| Measure | 0.2.0 | 0.1.0 |
|---|---|---|
| Config load | 0.49 ms | 0.42 ms |
| Content load and full validation | 8.0 ms | 7.6 ms |
| New game, including the Day 1 start | 0.43 ms | 0.42 ms |
| Complete 60-day game, end-day only | 27 ms (0.44 ms per day) | 26 ms |
| Complete game, scripted policy | 171 ms, about 778 actions (219 µs per action) | 139 ms, about 452 actions (308 µs per action) |
| Throughput, scripted policy, 300 games | 352 games per minute | 430 games per minute |
| Scripted game with a `RunSave` attached (autosave after every successful action, about 835 writes) | 3.3 s per game (about 3.7 ms per write) | n/a |
| End-of-game save size | 392 KB | 415 KB |
| Serialize / restore a save | 6.4 ms / 16.3 ms | 7.1 ms / 16.8 ms |
| Peak Python allocation, one scripted game | 2.5 MiB | 1.4 MiB |
| Process maximum RSS | 41 MiB | 34 MiB |

- **Cost per action:** 0.2.0 is cheaper per action. The scripted driver now does more per game because the ship upgrade credit leaves it more cash, so it trades longer. That is a behaviour change of the driver, not a slowdown.
- **Batch runs:** these are not slowed by persistence. The scripted-game rows attach no `RunSave` and write nothing. Autosave costs about 3.7 ms per write and is meant for interactive play, where actions are seconds apart.

## Where the time goes

From a cProfile run of 20 scripted games:

- About 60% is `observe()` with the full observation log. The scripted driver calls it about 16 times a day and the log is rebuilt each time.
- About 20% is the day-start update: 24 price draws and 108 K draws plus 108 inventory draws, all in pure Python (about 1 ms per day).
- The remainder is the actions themselves, about 50 µs each on average, and the driver's own logic.

Agents that request the log only when they need it run about 4 times faster (the fast-path row above).

## Determinism across platforms

A 30-game scripted run produced bit-identical full-state hashes on:

- arm64 with Python 3.9.6, 3.11.9, 3.13.7 and 3.15.2
- x86_64 (Rosetta) with Python 3.11.3

An earlier build drew normal variates through `statistics.NormalDist`, whose C implementation gave last-bit differences between arm64 and x86_64. It was replaced with `industrial_merchant/portable_math.py` before this report, and `tests/test_portability.py` pins golden values so that a divergent platform fails loudly.

## Termux / Flip-2 expectations (not measured)

- **Dependencies:** none beyond Python ≥ 3.9 and its standard library. No numpy, no compiled extensions, no network, no GPU, no database.
- **Memory:** about 35 MiB RSS per process. Several workers fit within a phone's memory.
- **Speed:** the farm runs CPU jobs on 4 little cores (Android `/moderate` cpuset). Little ARM cores are typically several times slower than an M1 performance core for interpreted Python, so expect roughly 0.5 to 1 s per scripted game per core. Measure before planning large rounds.
- **Logging:** the engine does no logging or file I/O unless the caller saves, so a batch run writes only what the harness chooses to.
- **Saves:** about 400 KB each. Long batch runs should keep only final reports or per-day snapshots, not full saves.
