"""Epoch simulation, metrics, and the K3 decision function.

The simulator is a harness for the market mechanism, not the pre-registered K3
testbed. `k3_verdict(..., preregistered=False)` always returns EXPLORATORY.
"""

from __future__ import annotations

import math
import random
import statistics
import time
from collections import defaultdict
from dataclasses import dataclass, field

from .clearing import clear
from .contracts import Bid, ClearingReceipt, Node, TaskOrder, det_id
from .invariants import i1_conservation, i3_feasibility, i4_authority, i5_safety_reserved, \
    i8_hysteresis, i9_replay
from .prices import lambda_energy, theta_wake
from .sources import HawkesSource, TraceSource
from .traces import make_nodes

POLICIES = ("static", "market", "random", "oracle")
MAX_LOTS_PER_CAP = 8
MAX_PLANNING_LOTS = 32


@dataclass
class SimConfig:
    n_nodes: int
    seed: int = 0
    horizon_s: float = 900.0
    epoch_s: float = 60.0
    power_cap_w_per_node: float = 6.0
    lambda_base: float = 0.01
    hawkes_mu: float = 0.015
    hawkes_alpha: float = 0.03
    hawkes_beta: float = 0.1
    t_be_s: float = 60.0
    traces: int = 10


@dataclass
class TraceResult:
    policy: str
    n_nodes: int
    arrived: int
    served: int
    missed: int
    energy_j: float
    energy_credit: float
    late_credit: float
    cost_per_completed: float
    miss_rate: float
    cvar95_epoch_cost: float
    clearing_ms_p50: float
    violations: list[str] = field(default_factory=list)


def _mean(values: list[float], default: float = 0.0) -> float:
    return sum(values) / len(values) if values else default


def _select_lots(tasks: list[TaskOrder], nodes: dict[str, Node] | None = None,
                 now_s: float | None = None,
                 cap: int = MAX_PLANNING_LOTS) -> list[TaskOrder]:
    """Keep the highest-value feasible individual lots; one lot is one task's worth of work."""
    if nodes is not None and now_s is not None:
        min_tau: dict[str, float] = {}
        for nd in nodes.values():
            if not nd.safety_reserved:
                min_tau[nd.capability] = min(min_tau.get(nd.capability, float("inf")),
                                             nd.tau_wake_s)
        tasks = [t for t in tasks if t.capability in min_tau
                 and min_tau[t.capability] + t.compute_s <= t.remaining_s(now_s) + 1e-9]
    ordered = sorted(tasks, key=lambda t: (-(t.value + t.late_cost), t.task_id))
    return ordered[:cap]


def _supply_bid(node: Node, epoch_id: str, t0: float, epoch_s: float, lam: float,
                awake_prev: set[str], seed: int) -> Bid:
    wake = 0.0 if node.node_id in awake_prev else node.wake_energy_j
    idle_wait = node.idle_power_w * epoch_s
    thermal = node.thermal_j_per_s * epoch_s
    premium = 0.05 * (wake + idle_wait)
    return Bid(
        bid_id=det_id("bid", epoch_id, node.node_id),
        epoch_id=epoch_id,
        node_id=node.node_id,
        kind="supply",
        price_unit="credit_per_j",
        price_value=lam,
        wake_energy_j=wake,
        idle_wait_energy_j=idle_wait,
        thermal_debt_j=thermal,
        data_transfer_j=0.0,
        cvar_premium_j=premium,
        tau_wake_ms=1000.0 * node.tau_wake_s,
        compute_ms_p50=1000.0,
        compute_ms_p95=3000.0,
        semantic_loss_bound=0.05,
        coverage_claim=0.9,
        issued_at_s=t0,
        expires_at_s=t0 + epoch_s,
        nonce=det_id("nonce", epoch_id, node.node_id, seed),
    )


def _demand_bid(task: TaskOrder, epoch_id: str, t0: float, epoch_s: float, seed: int) -> Bid:
    return Bid(
        bid_id=det_id("bid", epoch_id, "demand", task.task_id),
        epoch_id=epoch_id,
        node_id="homestation",
        kind="demand",
        price_unit="credit_per_task",
        price_value=task.value + task.late_cost,
        wake_energy_j=0.0,
        idle_wait_energy_j=0.0,
        thermal_debt_j=0.0,
        data_transfer_j=0.0,
        cvar_premium_j=0.0,
        tau_wake_ms=0.0,
        compute_ms_p50=1000.0 * task.compute_s,
        compute_ms_p95=1000.0 * task.compute_s,
        semantic_loss_bound=0.05,
        coverage_claim=task.coverage_claim,
        issued_at_s=t0,
        expires_at_s=t0 + epoch_s,
        nonce=det_id("nonce", epoch_id, "demand", task.task_id, seed),
        task_id=task.task_id,
    )


def _assign_tasks(awake: set[str], nodes: dict[str, Node], tasks: list[TaskOrder],
                  now_s: float) -> list[tuple[TaskOrder, Node]]:
    by_cap: dict[str, list[Node]] = defaultdict(list)
    for nid in sorted(awake):
        by_cap[nodes[nid].capability].append(nodes[nid])
    used: set[str] = set()
    out: list[tuple[TaskOrder, Node]] = []
    for task in sorted(tasks, key=lambda t: (-(t.value + t.late_cost), t.task_id)):
        for node in by_cap.get(task.capability, []):
            if node.node_id in used:
                continue
            if node.tau_wake_s + task.compute_s <= task.remaining_s(now_s) + 1e-9:
                used.add(node.node_id)
                out.append((task, node))
                break
    return out


def _forecast_lots(intensity: float, epoch_s: float, tasks: list[TaskOrder],
                   t0: float) -> list[TaskOrder]:
    mean_value = _mean([t.value for t in tasks], 10.0)
    mean_late = _mean([t.late_cost for t in tasks], 20.0)
    mean_compute = _mean([t.compute_s for t in tasks], 2.0)
    mean_energy = _mean([t.energy_j for t in tasks], 30.0)
    expected_per_cap = max(0.0, intensity) * epoch_s / 4.0
    lots = []
    k = max(1, min(MAX_LOTS_PER_CAP, math.ceil(expected_per_cap)))
    for cap in ("sde", "xgb", "kan", "aci"):
        for idx in range(k):
            lots.append(TaskOrder(
                task_id=f"fc-{cap}-{idx}",
                capability=cap,
                compute_s=mean_compute,
                deadline_s=t0 + epoch_s,
                value=expected_per_cap * mean_value / k,
                late_cost=expected_per_cap * mean_late / k,
                energy_j=expected_per_cap * mean_energy / k,
                arrival_s=t0,
            ))
    return lots


def _cvar95(samples: list[float]) -> float:
    if not samples:
        return 0.0
    ordered = sorted(samples)
    k = max(1, math.ceil(0.05 * len(ordered)))
    return _mean(ordered[-k:])


def run_trace(cfg: SimConfig, policy: str, trace_seed: int,
              source: TraceSource | None = None) -> TraceResult:
    assert policy in POLICIES
    n = cfg.n_nodes
    node_list = make_nodes(n, trace_seed)
    nodes = {nd.node_id: nd for nd in node_list}
    lam = {nd.node_id: lambda_energy(nd.battery_soc, cfg.lambda_base) for nd in node_list}
    safety = {nd.node_id for nd in node_list if nd.safety_reserved}
    serviceable = [nd for nd in node_list if not nd.safety_reserved]

    n_epochs = max(1, int(cfg.horizon_s // cfg.epoch_s))
    epoch_times = [k * cfg.epoch_s for k in range(n_epochs)]
    if source is None:
        source = HawkesSource(mu=cfg.hawkes_mu, alpha=cfg.hawkes_alpha, beta=cfg.hawkes_beta)
    trace = source.load(n, trace_seed, cfg.horizon_s, epoch_times)
    events, tasks, intensities = trace.events, trace.tasks, trace.intensities
    mean_late = _mean([t.late_cost for t in tasks], 20.0)

    rng = random.Random(trace_seed ^ 0x5EED)
    pending: dict[str, TaskOrder] = {}
    arrival_idx = 0
    awake_prev: set[str] = set()
    seen_nonces: set[str] = set()

    arrived = served = missed = 0
    energy_j = energy_credit = late_credit = 0.0
    epoch_costs: list[float] = []
    clearing_ms: list[float] = []
    violations: list[str] = []

    for k, t0 in enumerate(epoch_times):
        t1 = t0 + cfg.epoch_s
        epoch_id = f"epoch-{k:04d}"
        while arrival_idx < len(tasks) and tasks[arrival_idx].arrival_s < t1:
            pending[tasks[arrival_idx].task_id] = tasks[arrival_idx]
            arrival_idx += 1
        arrived = arrival_idx

        for tid in [tid for tid, t in pending.items() if t.deadline_s <= t0]:
            late_credit += pending[tid].late_cost
            missed += 1
            del pending[tid]

        budget_j = cfg.power_cap_w_per_node * n * cfg.epoch_s
        thermal_budget_j = 0.8 * budget_j
        intensity = intensities[k]
        epoch_cost = 0.0
        receipt: ClearingReceipt | None = None

        if policy == "static":
            awake = set(safety)
            remaining = budget_j - sum(nodes[s].idle_power_w * cfg.epoch_s for s in safety)
            order = sorted(serviceable, key=lambda nd: (
                -(1.0 - math.exp(-intensity * nd.tau_wake_s)) * mean_late, nd.node_id))
            for nd in order:
                p_arr = 1.0 - math.exp(-intensity * nd.tau_wake_s)
                theta = theta_wake(lam[nd.node_id],
                                   0.0 if nd.node_id in awake_prev else nd.wake_energy_j,
                                   nd.idle_power_w, nd.sleep_power_w, nd.tau_wake_s, mean_late)
                cost = nd.incremental_energy_j(cfg.epoch_s, nd.node_id in awake_prev)
                if p_arr > theta and cost <= remaining:
                    awake.add(nd.node_id)
                    remaining -= cost
        elif policy == "random":
            awake = set(safety)
            remaining = budget_j - sum(nodes[s].idle_power_w * cfg.epoch_s for s in safety)
            shuffled = list(serviceable)
            rng.shuffle(shuffled)
            for nd in shuffled:
                cost = nd.incremental_energy_j(cfg.epoch_s, nd.node_id in awake_prev)
                if cost <= remaining:
                    awake.add(nd.node_id)
                    remaining -= cost
        else:
            if policy == "market":
                planning_tasks = _select_lots(
                    list(pending.values()) + _forecast_lots(intensity, cfg.epoch_s, tasks, t0),
                    nodes, t0)
            else:  # oracle: knows this epoch's actual arrivals
                arrivals = [t for t in tasks
                            if t0 <= t.arrival_s < t1 and t.task_id not in pending]
                planning_tasks = _select_lots(list(pending.values()) + arrivals, nodes, t0,
                                              cap=min(n, 64))
            plan_tasks = {t.task_id: t for t in planning_tasks}
            supply = [_supply_bid(nd, epoch_id, t0, cfg.epoch_s, lam[nd.node_id],
                                 awake_prev, trace_seed) for nd in serviceable]
            demand = [_demand_bid(t, epoch_id, t0, cfg.epoch_s, trace_seed)
                      for t in planning_tasks]
            start = time.perf_counter()
            receipt = clear(
                epoch_id=epoch_id, supply=supply, demand=demand, nodes=nodes,
                tasks=plan_tasks, power_budget_j=budget_j,
                thermal_budget_j=thermal_budget_j,
                power_cap_w=cfg.power_cap_w_per_node * n,
                lambda_e=cfg.lambda_base, now_s=t0,
                already_awake=frozenset(awake_prev),
            )
            clearing_ms.append((time.perf_counter() - start) * 1000.0)
            awake = {r.node_id for r in receipt.accepted} | safety
            violations.extend(i1_conservation(receipt.allocated_energy_j, receipt.budget_energy_j))
            violations.extend(i3_feasibility(receipt.accepted, nodes, plan_tasks, t0,
                                             sum(r.thermal_j for r in receipt.accepted),
                                             thermal_budget_j))
            violations.extend(i5_safety_reserved(receipt.accepted, nodes))

        assignments = _assign_tasks(awake - safety, nodes, list(pending.values()), t0)
        for task, _node in assignments:
            del pending[task.task_id]
            served += 1

        epoch_energy = 0.0
        node_energy: dict[str, float] = {}
        for nd in node_list:
            if nd.node_id in awake:
                e = (0.0 if nd.node_id in awake_prev else nd.wake_energy_j) + \
                    nd.idle_power_w * cfg.epoch_s
            else:
                e = nd.sleep_power_w * cfg.epoch_s
            node_energy[nd.node_id] = e
        for task, nd in assignments:
            node_energy[nd.node_id] += task.energy_j
        for nid, e in node_energy.items():
            energy_j += e
            epoch_energy += e * lam[nid]
        energy_credit += epoch_energy
        epoch_cost += epoch_energy

        # Settlement-side sanity for the artifacts this epoch produced.
        if receipt is not None:
            violations.extend(i4_authority([receipt.to_dict()]))
            violations.extend(i8_hysteresis(cfg.epoch_s, cfg.t_be_s))
            all_bids = supply + demand
            violations.extend(i9_replay(all_bids, t0, seen_nonces))
            seen_nonces.update(b.nonce for b in all_bids)

        awake_prev = awake
        epoch_costs.append(epoch_cost)

    for t in list(pending.values()):
        late_credit += t.late_cost
        missed += 1

    total_cost = energy_credit + late_credit
    completed = served
    return TraceResult(
        policy=policy,
        n_nodes=n,
        arrived=arrived,
        served=served,
        missed=missed,
        energy_j=energy_j,
        energy_credit=energy_credit,
        late_credit=late_credit,
        cost_per_completed=total_cost / max(1, completed),
        miss_rate=missed / max(1, arrived),
        cvar95_epoch_cost=_cvar95(epoch_costs),
        clearing_ms_p50=statistics.median(clearing_ms) if clearing_ms else 0.0,
        violations=sorted(set(violations))[:20],
    )


def run_grid(cfg: SimConfig, nodes_list: list[int], policies: tuple[str, ...] = POLICIES,
             traces: int | None = None,
             source: TraceSource | None = None) -> dict[tuple[int, str], list[TraceResult]]:
    traces = traces if traces is not None else cfg.traces
    out: dict[tuple[int, str], list[TraceResult]] = {}
    for n in nodes_list:
        for policy in policies:
            results = []
            for seed in range(cfg.seed, cfg.seed + traces):
                c = SimConfig(**{**cfg.__dict__, "n_nodes": n, "seed": seed})
                results.append(run_trace(c, policy, seed, source))
            out[(n, policy)] = results
    return out


def paired_deltas(grid: dict[tuple[int, str], list[TraceResult]], n: int) -> list[float]:
    market = grid[(n, "market")]
    static = grid[(n, "static")]
    return [1.0 - m.cost_per_completed / max(1e-9, s.cost_per_completed)
            for m, s in zip(market, static)]


def bootstrap_lcb(values: list[float], level: float = 0.99,
                  resamples: int = 2000, seed: int = 0) -> float:
    if not values:
        return float("-inf")
    rng = random.Random(seed)
    means = sorted(_mean(rng.choices(values, k=len(values))) for _ in range(resamples))
    return means[max(0, int(math.floor((1.0 - level) * len(means))))]


def monotone_scaling(deltas: dict[int, float], tolerance: float = 0.01) -> bool:
    """True when Delta(N) is non-decreasing across every tested node count."""
    ordered = sorted(deltas)
    return all(deltas[b] >= deltas[a] - tolerance for a, b in zip(ordered, ordered[1:]))


def k3_verdict(*, delta64: float, lcb64: float, monotone: bool, clearing_ms_p50: float,
               violations: int, oracle_gap: float, random_beats_static: bool,
               preregistered: bool, miss_bound_ok: bool = True) -> str:
    if violations > 0:
        return "K3-FAIL"
    if not preregistered:
        return "EXPLORATORY"
    if oracle_gap < 0.05 or random_beats_static:
        return "K3-INCONCLUSIVE"
    if (delta64 >= 0.10 and lcb64 > 0 and monotone and clearing_ms_p50 <= 15.0
            and miss_bound_ok):
        return "K3-PASS"
    return "K3-FAIL"
