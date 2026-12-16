#!/usr/bin/env python3
"""K3 grid runner for RFC-0012.

The verdict is EXPLORATORY unless a matching ``--protocol-lock`` is supplied.
The lock is an explicit pre-registration act: it freezes the source, node grid,
trace count, horizon, epoch, power cap, and seed before execution.
"""

from __future__ import annotations

import argparse
import hashlib
import json
import statistics
from pathlib import Path

from edge_market.simulation import (
    POLICIES, SimConfig, bootstrap_lcb, k3_verdict, monotone_scaling, paired_deltas,
    run_grid,
)
from edge_market.sources import RefineryRunSource


def _mean(xs):
    return sum(xs) / len(xs) if xs else 0.0


def _lock_matches(lock: dict, args: argparse.Namespace) -> tuple[bool, str]:
    required = ("source", "nodes", "traces", "horizon_s", "epoch_s",
                "power_cap_w_per_node", "seed", "adapter_version", "protocol_class")
    missing = [k for k in required if k not in lock]
    if missing:
        return False, f"lock missing fields {missing}"
    expected = {
        "source": args.source,
        "nodes": list(args.nodes),
        "traces": args.traces,
        "horizon_s": args.horizon,
        "epoch_s": args.epoch,
        "power_cap_w_per_node": args.power_cap,
        "seed": args.seed,
    }
    for key, value in expected.items():
        if lock[key] != value:
            return False, f"lock {key}={lock[key]!r} does not match run {value!r}"
    if lock["adapter_version"] != "refinery-run.v1":
        return False, f"unsupported adapter version {lock['adapter_version']!r}"
    if lock["protocol_class"] not in ("reduced", "full"):
        return False, f"unknown protocol class {lock['protocol_class']!r}"
    if lock["protocol_class"] == "full" and args.horizon < 30 * 86400:
        return False, "a full-protocol lock requires at least 30-day traces"
    if args.source != "refinery":
        return False, "a K3 verdict requires --source refinery"
    if 256 not in args.nodes or args.traces < 100:
        return False, "frozen grid requires N=256 and at least 100 traces"
    return True, "ok"


def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--nodes", type=int, nargs="+", default=[1, 4, 16, 64])
    ap.add_argument("--traces", type=int, default=10)
    ap.add_argument("--horizon", type=float, default=900.0)
    ap.add_argument("--epoch", type=float, default=60.0)
    ap.add_argument("--power-cap", type=float, default=6.0,
                    help="site power cap per managed node, watts")
    ap.add_argument("--seed", type=int, default=0)
    ap.add_argument("--source", choices=("hawkes", "refinery"), default="hawkes")
    ap.add_argument("--run-dir", type=str, default=None,
                    help="refinery pump-demo run directory (contains observations.jsonl)")
    ap.add_argument("--max-events", type=int, default=None,
                    help="deterministically subsample refinery events to this count")
    ap.add_argument("--protocol-lock", type=str, default=None,
                    help="JSON protocol lock; matching it enables a K3 verdict")
    ap.add_argument("--json", type=str, default=None)
    args = ap.parse_args()

    if args.source == "refinery" and not args.run_dir:
        ap.error("--run-dir is required with --source refinery")
    source = (RefineryRunSource(Path(args.run_dir), max_events=args.max_events)
              if args.source == "refinery" else None)

    preregistered = False
    lock_sha256 = None
    protocol_class = None
    if args.protocol_lock:
        raw = Path(args.protocol_lock).read_bytes()
        lock_sha256 = hashlib.sha256(raw).hexdigest()
        lock = json.loads(raw)
        ok, why = _lock_matches(lock, args)
        if not ok:
            ap.error(f"protocol lock rejected: {why}")
        preregistered = True
        protocol_class = lock["protocol_class"]

    print("=" * 78)
    print("K3 HARNESS RUN - " + ("PROTOCOL-LOCKED" if preregistered else "EXPLORATORY"))
    print(f"source: {args.source}" + (f" ({args.run_dir})" if args.run_dir else ""))
    if not preregistered:
        print("verdict is EXPLORATORY: no matching --protocol-lock "
              "(pre-registration is an explicit act, not a default).")
    else:
        print(f"protocol lock sha256: {lock_sha256} (class: {protocol_class})")
    print("=" * 78)

    cfg = SimConfig(n_nodes=args.nodes[0], seed=args.seed, horizon_s=args.horizon,
                    epoch_s=args.epoch, power_cap_w_per_node=args.power_cap,
                    traces=args.traces)
    grid = run_grid(cfg, args.nodes, POLICIES, traces=args.traces, source=source)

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

    monotone = monotone_scaling(deltas)
    violations = sum(row["violations"] for row in summary.values())
    clear_ms = summary[f"{ref}:market"]["clearing_ms_p50"]

    verdict = k3_verdict(
        delta64=deltas[ref], lcb64=lcbs[ref], monotone=monotone,
        clearing_ms_p50=clear_ms, violations=violations,
        oracle_gap=oracle_gap, random_beats_static=random_beats,
        preregistered=preregistered,
        miss_bound_ok=summary[f"{ref}:market"]["miss_rate"] <=
                      summary[f"{ref}:static"]["miss_rate"] + 0.02,
    )
    print(f"\nGate inputs at N={ref}: delta={deltas[ref]:+.3f} LCB99={lcbs[ref]:+.3f} "
          f"monotone={monotone} clear_ms={clear_ms:.2f} violations={violations}")
    print(f"Oracle gap vs static: {oracle_gap:+.3f}  random beats static: {random_beats}")
    suffix = (" [REDUCED PROTOCOL - not the RFC's 30-day pre-registration]"
              if protocol_class == "reduced" else "")
    print(f"Verdict: {verdict}{suffix}")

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
                "protocol_class": protocol_class,
                "protocol_lock_sha256": lock_sha256,
                "evidence_class": ("E0 harness; H1-H3 NOT_EVALUATED"
                                   if verdict == "EXPLORATORY"
                                   else "E2 bounded internal validation (simulated K3)"),
            }, fh, indent=2, sort_keys=True)
        print(f"Wrote {args.json}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
