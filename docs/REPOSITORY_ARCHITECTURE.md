# Repository Architecture

## 1. Repositories (Confirmed)

| Repository | Visibility (initial) | Responsibility |
|---|---|---|
| `industrial-merchant` | Private | Game spec, economic algorithm spec, news and commodity content data, game engine, UI, release build |
| `industrial-merchant-agent-lab` | Private | Virtual trader agents, strategy experiments, route optimization, cargo loading optimization, per-agent performance evaluation |
| `industrial-merchant-balance-lab` | Private | Monte Carlo economic simulation, parameter search, balance validation, round-by-round balancing history, final recommended parameters |

## 2. Single Source of Truth (Confirmed)

- The game engine in `industrial-merchant` is the only implementation of the game rules and economic model.
- Agent Lab and Balance Lab **must not** re-implement the economic engine.
- Both labs consume the engine through a defined interface (see `industrial-merchant-agent-lab/docs/ENGINE_INTERFACE.md`).

## 3. Version Pinning (Confirmed)

Resolves `OP-REPO-01`:

- Agent Lab and Balance Lab pin the main engine to an **exact, full Git commit hash** of `industrial-merchant`. Branch names and tags alone are not a valid pin.
- Every experiment manifest records the exact engine commit hash it ran against.
- Balance Lab manifests also record the exact `industrial-merchant-agent-lab` commit hash whenever agents are used.
- Manifests also record the RNG implementation and version (`ECONOMIC_ALGORITHM.md` §8.1).
- The engine implementation is never duplicated across repositories. The labs import or invoke the pinned engine; they do not copy its source.

How the pinned commit is fetched (e.g. Git submodule, or a package dependency on the commit) is an implementation detail chosen when the engine exists, as long as it resolves to the exact recorded hash.

## 4. Data Flow

```
industrial-merchant  ──(pinned engine + content data)──►  agent-lab
        │                                                    │
        │                                          (pinned agents)
        ▼                                                    ▼
        └────────(pinned engine + content data)──────►  balance-lab
                                                             │
        ◄──────────(recommended parameters, by PR)───────────┘
```

- Balance Lab outputs recommended parameter sets.
- Recommended parameters are applied to `industrial-merchant` configuration files by an explicit, reviewed change that cites the Balance Lab round ID.

## 5. Boundaries

| Concern | Lives in |
|---|---|
| Rules, formulas, config schema | `industrial-merchant` |
| Default config values shipped with the game | `industrial-merchant` |
| Agent strategies | `industrial-merchant-agent-lab` |
| Experiment configs, seeds, results, round history | `industrial-merchant-balance-lab` |
