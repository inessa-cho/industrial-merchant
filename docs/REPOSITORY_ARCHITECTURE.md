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

- Each lab pins a specific engine version (tag) or Git commit of `industrial-merchant`.
- Every experiment records the exact engine commit it ran against.
- Balance Lab experiments also record the Agent Lab commit of any agents used.

Open: `OP-REPO-01` pinning mechanism (Git submodule, package dependency on a tag, or a vendored build artifact). Decide when the engine exists.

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
