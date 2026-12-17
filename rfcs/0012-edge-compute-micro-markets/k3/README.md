# K3 Harness for RFC-0012

Reference instrument for the edge compute micro-market. A `K3` verdict is possible only with an explicit protocol lock; otherwise the runner reports `EXPLORATORY`.

## Evidence status

| Claim | Status |
| :--- | :--- |
| `H1` wake-rule reduction | Discharged by conformance test (`tests/test_h1_wake_reduction.py`, 360 parameter points) |
| `H2` invariant preservation | Partially discharged: `I1-I9` checks with positive/negative fixtures; no adversarial red team |
| `H3` market scaling dominance | `NOT_EVALUATED`; exploratory runs only |
| Refinery-run adapter | Implemented, pinned, fixture-tested; consumes `Observation.v1` only |
| K3 verdict | `EXPLORATORY` unless a matching `--protocol-lock` is supplied |

## What is implemented

- `edge_market/clearing.py` — the RFC clearing program: surplus-maximizing assignment under node/task capacity, site power and thermal budgets, deadline feasibility, and safety ring-fencing. Exact branch-and-bound for small instances (with a visit cap), deterministic greedy otherwise.
- `edge_market/simulation.py` — epoch loop, static / market / random / oracle controls, Hawkes workload, metrics (`cost per completed TaskOrder`, miss rate, CVaR95, clearing latency), paired deltas, bootstrap lower confidence bound, and the `k3_verdict` decision function.
- `edge_market/sources.py` — `HawkesSource` and `RefineryRunSource`. The refinery adapter reads only operational `Observation.v1` records from a pump-demo run's `observations.jsonl`; it never reads `evaluation/`, fault labels, or simulator truth. Provenance: `refinery_pin.json`.
- `edge_market/invariants.py` — mechanical checks for `I1-I9`.
- `edge_market/contracts.py` — the four wire artifacts as dataclasses plus a dependency-free JSON Schema subset validator.
- `edge_market/traces.py` — deterministic node fleets and Ogata-thinned Hawkes arrivals.

### v2 mechanism knobs (default off)

`--queue-price-eta` (queue shadow price), `--service-price-eta` (service-count subsidy), `--urgency-gamma` (deadline shaping), `--hold-epochs` (forward holds), `--reliability-floor` (capacity outside the auction), and `--count-first` (lexicographic count-then-surplus clearing). Defaults preserve the v1 record. The 2026-12-16 ablation is recorded in [`reports/v2-ablation-2026-12-16/FINDINGS.md`](reports/v2-ablation-2026-12-16/FINDINGS.md); it is exploratory and not a K3 verdict.

## What is not implemented

- Execution of the refinery simulator itself. The adapter consumes an existing run directory; `refinery_sim` is not imported and no source is copied.
- Real Ed25519 keys: signatures are deterministic placeholders.
- Physical meter attestation, bonds, slashing, or any settlement ledger.
- Money, tokens, or on-chain settlement. Credits only.
- Any transfer of actuation authority. Every artifact remains `NO_AUTHORITY`.

## Running

From this directory:

```bash
pytest -q

# Synthetic Hawkes workload (exploratory)
python3 run_k3.py --traces 3

# Pinned refinery-run adapter (exploratory)
python3 run_k3.py --source refinery \
  --run-dir tests/fixtures/refinery_run \
  --nodes 1 4 16 64 --traces 3

# Full frozen grid with an explicit protocol lock
python3 run_k3.py --source refinery --run-dir /path/to/pump-demo-run \
  --nodes 1 4 16 64 256 --traces 100 \
  --protocol-lock k3_protocol.lock.json --json k3_report.json
```

Requires only Python 3.11+ and pytest. The `--nodes 256 --traces 100` cell is slow.

### Protocol lock

`--protocol-lock` takes a JSON file with:

```json
{
  "source": "refinery",
  "nodes": [1, 4, 16, 64, 256],
  "traces": 100,
  "horizon_s": 900.0,
  "epoch_s": 60.0,
  "power_cap_w_per_node": 6.0,
  "seed": 0,
  "adapter_version": "refinery-run.v1",
  "protocol_class": "reduced"
}
```

The runner verifies every field against the invocation, requires `N=256` and at least 100 traces, hashes the lock file, and records the hash in the JSON report. Supplying a lock is an explicit pre-registration act; the harness verifies consistency, not the lock's scientific legitimacy. A `full` lock additionally requires at least 30-day traces to match the RFC's pre-registration; a `reduced` lock labels any verdict `[REDUCED PROTOCOL]`.

## Reading the output

`Delta(N) = 1 - market_cost / static_cost` on paired traces, where cost is the normalized cost per completed `TaskOrder` and the static control is RFC-0001's Knock-2 threshold rule driven by the forecast. Positive `Delta` means the market beat the paper's own baseline.

Without a matching lock, the gate inputs are diagnostic only and the verdict is `EXPLORATORY`. Cells with fewer than 10 completions in a paired trace are excluded from `Delta(N)`; the miss bound is late-cost-weighted and the oracle-gap and negative-control (random vs. market) checks are evaluated across every scoreable node count.
