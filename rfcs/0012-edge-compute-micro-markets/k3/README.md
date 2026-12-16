# K3 Harness for RFC-0012

Reference instrument for the edge compute micro-market. **This is not the pre-registered K3 testbed.** The RFC's K3 gate is defined on the `refinery-simulation` pump train from RFC-0001; that adapter is not present here, so `run_k3.py` always reports `EXPLORATORY`.

## Evidence status

| Claim | Status |
| :--- | :--- |
| `H1` wake-rule reduction | Discharged by conformance test (`tests/test_h1_wake_reduction.py`, 360 parameter points) |
| `H2` invariant preservation | Partially discharged: `I1-I9` checks with positive/negative fixtures; no adversarial red team |
| `H3` market scaling dominance | `NOT_EVALUATED`; exploratory runs only |
| K3 verdict | `EXPLORATORY` by construction until the pre-registered adapter exists |

## What is implemented

- `edge_market/clearing.py` — the RFC clearing program: surplus-maximizing assignment under node/task capacity, site power and thermal budgets, deadline feasibility, and safety ring-fencing. Exact branch-and-bound for small instances (with a visit cap), deterministic greedy otherwise.
- `edge_market/simulation.py` — epoch loop, static / market / random / oracle controls, Hawkes workload, metrics (`cost per completed TaskOrder`, miss rate, CVaR95, clearing latency), paired deltas, bootstrap lower confidence bound, and the `k3_verdict` decision function.
- `edge_market/invariants.py` — mechanical checks for `I1-I9`.
- `edge_market/contracts.py` — the four wire artifacts as dataclasses plus a dependency-free JSON Schema subset validator.
- `edge_market/traces.py` — deterministic node fleets and Ogata-thinned Hawkes arrivals.

## What is not implemented

- The `refinery-simulation` adapter and its pump-train degradation scenarios.
- Real Ed25519 keys: signatures are deterministic placeholders.
- Physical meter attestation, bonds, slashing, or any settlement ledger.
- Money, tokens, or on-chain settlement. Credits only.
- Any transfer of actuation authority. Every artifact remains `NO_AUTHORITY`.

## Running

From this directory:

```bash
pytest -q
python3 run_k3.py --traces 3
python3 run_k3.py --nodes 1 4 16 64 256 --traces 10 --json k3_report.json
```

Requires only Python 3.11+ and pytest. The `--nodes 256` cell is supported but slower.

## Reading the output

`Delta(N) = 1 - market_cost / static_cost` on paired traces, where cost is the normalized cost per completed `TaskOrder` and the static control is RFC-0001's Knock-2 threshold rule driven by the Hawkes forecast. Positive `Delta` means the market beat the paper's own baseline.

The gate inputs printed at the end are diagnostic. A `K3-PASS` or `K3-FAIL` verdict is unreachable from this harness by design; only the pre-registered adapter may produce one.
