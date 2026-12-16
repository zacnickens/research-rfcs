#!/usr/bin/env python3
"""Exploratory K3 grid runner for RFC-0012.

This is a harness run, not the pre-registered K3 evaluation: the
refinery-simulation adapter is not present, so the verdict is always
EXPLORATORY. Gate inputs are printed for inspection.
"""

from __future__ import annotations

import argparse
import json
import statistics

from edge_market.simulation import (
    POLICIES, SimConfig, bootstrap_lcb, k3_verdict, paired_deltas, run_grid,
)


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nodes", type=int, nargs="+", default=[1, 4, 16, 64])
    ap.add_argument("--traces", type=int, default=10)
    ap.add_argument("--horizon", type=float, default=900.0)
    ap.add_argument("--epoch", type=float, default=60.0)
    ap.add_argument("--power-cap", type=float, default=6.0,
                    help="site power cap per managed node, watts")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--json", type=str, default=None)
    args = ap.parse_args()

    print("=" * 78)
    print("EXPLORATORY HARNESS RUN - NOT THE PRE-REGISTERED K3 TESTBED")
    print("refinery-simulation adapter absent; verdict is EXPLORATORY by construction.")
    print("=" * 78)

    cfg = SimConfig(n_nodes=args.nodes[0], seed=args.seed, horizon_s=args.horizon,
                    epoch_s=args.epoch, power_cap_w_per_node=args.power_cap,
                    traces=args.traces)
    grid = run_grid(cfg, args.nodes, POLICIES, traces=args.traces)

    summary: dict[str, dict] = {}
    print(f"\n{'N':>4} {'policy':>8} {'cost/done':>10} {'miss%':>7} {'energy J':>10} "
          f"{'CVaR95':>9} {'clear ms':>9}")
    for n in args.nodes:
        for policy in POLICIES:
            rs = grid[(n, policy)]
            row = {
                "cost_per_completed": _mean([r.cost_per_completed for r in rs]),
                "miss_rate": _mean([r.miss_rate for r in rs]),
                "energy_j": _mean([r.energy_j for r in rs]),
                "cvar95": _mean([r.cvar95_epoch_cost for r in rs]),
                "clearing_ms_p50": statistics.median([r.clearing_ms_p50 for r in rs]),
                "violations": sum(len(r.violations) for r in rs),
            }
            summary[f"{n}:{policy}"] = row
            print(f"{n:>4} {policy:>8} {row['cost_per_completed']:>10.2f} "
                  f"{100 * row['miss_rate']:>6.1f}% {row['energy_j']:>10.0f} "
                  f"{row['cvar95']:>9.2f} {row['clearing_ms_p50']:>9.2f}")

    deltas = {n: _mean(paired_deltas(grid, n)) for n in args.nodes}
    lcbs = {n: bootstrap_lcb(paired_deltas(grid, n), seed=args.seed) for n in args.nodes}
    print("\nDelta(N) = 1 - market_cost / static_cost (paired traces)")
    for n in args.nodes:
        print(f"  N={n:>4}: delta={deltas[n]:+.3f}  LCB99={lcbs[n]:+.3f}")

    ref = 64 if 64 in args.nodes else max(args.nodes)
    static_cost = summary[f"{ref}:static"]["cost_per_completed"]
    oracle_cost = summary[f"{ref}:oracle"]["cost_per_completed"]
    random_cost = summary[f"{ref}:random"]["cost_per_completed"]
    oracle_gap = 1.0 - oracle_cost / max(1e-9, static_cost)
    random_beats = random_cost < static_cost

    scaled = sorted(n for n in args.nodes if n >= 16)
    monotone = all(deltas[b] >= deltas[a] - 0.01 for a, b in zip(scaled, scaled[1:]))
    violations = sum(row["violations"] for row in summary.values())
    clear_ms = summary[f"{ref}:market"]["clearing_ms_p50"]

    verdict = k3_verdict(
        delta64=deltas[ref], lcb64=lcbs[ref], monotone=monotone,
        clearing_ms_p50=clear_ms, violations=violations,
        oracle_gap=oracle_gap, random_beats_static=random_beats,
        preregistered=False,
        miss_bound_ok=summary[f"{ref}:market"]["miss_rate"] <=
                      summary[f"{ref}:static"]["miss_rate"] + 0.02,
    )
    print(f"\nGate inputs at N={ref}: delta={deltas[ref]:+.3f} LCB99={lcbs[ref]:+.3f} "
          f"monotone={monotone} clear_ms={clear_ms:.2f} violations={violations}")
    print(f"Oracle gap vs static: {oracle_gap:+.3f}  random beats static: {random_beats}")
    print(f"Verdict: {verdict}")

    if args.json:
        with open(args.json, "w") as fh:
            json.dump({
                "config": vars(args),
                "summary": summary,
                "deltas": deltas,
                "lcb99": lcbs,
                "gate_inputs": {
                    "ref_n": ref, "oracle_gap": oracle_gap,
                    "random_beats_static": random_beats, "monotone": monotone,
                    "violations": violations, "clearing_ms_p50": clear_ms,
                },
                "verdict": verdict,
                "evidence_class": "E0 harness; H1-H3 NOT_EVALUATED",
            }, fh, indent=2, sort_keys=True)
        print(f"Wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
