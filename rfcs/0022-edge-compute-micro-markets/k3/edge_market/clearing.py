"""Clearing program for the RFC-0022 harness.

Implements the assignment problem of Section 3.3 of the RFC:
maximize sum_ij x_ij (b_j - a_i) subject to node/task capacity, site power and
thermal budgets, temporal feasibility, and safety ring-fencing.

Exact branch-and-bound for small instances; deterministic greedy otherwise.
"""

from __future__ import annotations

from dataclasses import dataclass
from typing import Iterable

from .contracts import Bid, ClearingReceipt, Node, Reservation, TaskOrder, det_id


@dataclass(frozen=True)
class _Pair:
    surplus: float
    supply: Bid
    demand: Bid
    energy_j: float
    thermal_j: float


def clear(
    *,
    epoch_id: str,
    supply: Iterable[Bid],
    demand: Iterable[Bid],
    nodes: dict[str, Node],
    tasks: dict[str, TaskOrder],
    power_budget_j: float,
    thermal_budget_j: float,
    power_cap_w: float,
    lambda_e: float,
    now_s: float,
    rule: str = "second_price",
    already_awake: frozenset[str] = frozenset(),
    max_exact_pairs: int = 256,
    count_first: bool = False,
) -> ClearingReceipt:
    supply_list = list(supply)
    demand_list = list(demand)
    rejected: list[dict[str, str]] = []
    pairs: list[_Pair] = []

    for s in supply_list:
        node = nodes.get(s.node_id)
        if node is None:
            rejected.append({"bid_id": s.bid_id, "reason": "invalid_signature"})
            continue
        if node.safety_reserved:
            rejected.append({"bid_id": s.bid_id, "reason": "safety_reserved"})
            continue
        if s.expires_at_s <= now_s:
            rejected.append({"bid_id": s.bid_id, "reason": "expired"})
            continue
        matched = False
        for d in demand_list:
            if d.task_id is None or d.task_id not in tasks:
                continue
            task = tasks[d.task_id]
            if node.capability != task.capability:
                continue
            if node.tau_wake_s + task.compute_s > task.remaining_s(now_s):
                rejected.append({"bid_id": d.bid_id, "reason": "infeasible_deadline"})
                continue
            ask = s.ask_credit()
            surplus = d.price_value - ask
            if surplus <= 0 and not count_first:
                rejected.append({"bid_id": s.bid_id, "reason": "price_below_reserve"})
                continue
            energy = s.total_energy_j + task.energy_j
            thermal = s.thermal_debt_j
            pairs.append(_Pair(surplus, s, d, energy, thermal))
            matched = True
        if not matched:
            rejected.append({"bid_id": s.bid_id, "reason": "no_matching_demand"})

    exact = len(pairs) <= max_exact_pairs and len(supply_list) <= 16 and len(demand_list) <= 16
    chosen = _solve_exact(pairs, power_budget_j, thermal_budget_j, count_first) if exact else None
    if chosen is None:
        chosen = _solve_greedy(pairs, power_budget_j, thermal_budget_j, count_first)

    accepted: list[Reservation] = []
    used_nodes: set[str] = set()
    used_tasks: set[str] = set()
    allocated = 0.0
    thermal_alloc = 0.0
    for p in chosen:
        if p.supply.node_id in used_nodes or p.demand.task_id in used_tasks:
            continue
        used_nodes.add(p.supply.node_id)
        used_tasks.add(p.demand.task_id)
        allocated += p.energy_j
        thermal_alloc += p.thermal_j
        accepted.append(Reservation(
            reservation_id=det_id("res", epoch_id, p.supply.node_id, p.demand.task_id),
            node_id=p.supply.node_id,
            task_id=p.demand.task_id,
            energy_j=p.energy_j,
            thermal_j=p.thermal_j,
            price_credit=p.supply.ask_credit(),
            clearing_price_per_j=lambda_e,
            wake_required=p.supply.node_id not in already_awake,
        ))

    power_binding = allocated >= 0.999 * power_budget_j and power_budget_j > 0
    thermal_binding = thermal_alloc >= 0.999 * thermal_budget_j and thermal_budget_j > 0
    best_rejected = max(
        (p for p in pairs if p.supply.node_id not in used_nodes and p.demand.task_id not in used_tasks),
        key=lambda p: p.surplus, default=None,
    )
    p_star = 0.0
    if power_binding and best_rejected is not None:
        p_star = max(0.0, best_rejected.surplus / max(1e-9, best_rejected.energy_j))
    h_star = 0.0
    if thermal_binding and best_rejected is not None:
        h_star = max(0.0, best_rejected.surplus / max(1e-9, best_rejected.thermal_j))

    if power_binding and best_rejected is not None:
        rejected.append({"bid_id": best_rejected.supply.bid_id, "reason": "power_budget_exhausted"})
    if thermal_binding and best_rejected is not None:
        rejected.append({"bid_id": best_rejected.supply.bid_id, "reason": "thermal_budget_exhausted"})

    deadline_ok = all(
        nodes[r.node_id].tau_wake_s + tasks[r.task_id].compute_s <= tasks[r.task_id].remaining_s(now_s)
        for r in accepted
    )
    receipt = ClearingReceipt(
        clearing_id=det_id("clr", epoch_id, len(accepted), round(allocated, 6)),
        epoch_id=epoch_id,
        rule=rule,
        accepted=accepted,
        rejected=rejected,
        energy_shadow_price_per_j=lambda_e + p_star,
        thermal_shadow_price_per_j=h_star,
        power_cap_w=power_cap_w,
        price_ttl_ms=60_000,
        allocated_energy_j=allocated,
        budget_energy_j=power_budget_j,
        validity={
            "power_cap_ok": allocated <= power_budget_j + 1e-9,
            "deadline_feasible": deadline_ok,
            "hysteresis_ok": True,
        },
        issued_at_s=now_s,
    )
    return receipt


def _solve_exact(pairs: list[_Pair], power: float, thermal: float,
                 count_first: bool = False,
                 max_visits: int = 20_000) -> list[_Pair] | None:
    big = 1e9 if count_first else 0.0

    def score(p: _Pair) -> float:
        return p.surplus + big

    ordered = sorted(pairs, key=score, reverse=True)
    best_value = 0.0
    best: list[_Pair] = []
    visits = 0
    aborted = False

    def bound(start: int) -> float:
        return sum(max(0.0, score(p)) for p in ordered[start:])

    def dfs(idx: int, used_n: frozenset[str], used_t: frozenset[str], energy: float,
            heat: float, value: float, chosen: list[_Pair]) -> None:
        nonlocal best_value, best, visits, aborted
        visits += 1
        if visits > max_visits:
            aborted = True
            return
        if value > best_value:
            best_value = value
            best = list(chosen)
        if idx >= len(ordered) or value + bound(idx) <= best_value + 1e-12:
            return
        p = ordered[idx]
        dfs(idx + 1, used_n, used_t, energy, heat, value, chosen)
        if aborted:
            return
        if (p.supply.node_id not in used_n and p.demand.task_id not in used_t
                and energy + p.energy_j <= power + 1e-9
                and heat + p.thermal_j <= thermal + 1e-9):
            chosen.append(p)
            dfs(idx + 1, used_n | {p.supply.node_id}, used_t | {p.demand.task_id},
                energy + p.energy_j, heat + p.thermal_j, value + score(p), chosen)
            chosen.pop()

    dfs(0, frozenset(), frozenset(), 0.0, 0.0, 0.0, [])
    return None if aborted else best


def _solve_greedy(pairs: list[_Pair], power: float, thermal: float,
                  count_first: bool = False) -> list[_Pair]:
    chosen: list[_Pair] = []
    used_n: set[str] = set()
    used_t: set[str] = set()
    energy = 0.0
    heat = 0.0
    order = (sorted(pairs, key=lambda p: (p.energy_j, -p.surplus))
             if count_first else sorted(pairs, key=lambda p: p.surplus, reverse=True))
    for p in order:
        if p.supply.node_id in used_n or p.demand.task_id in used_t:
            continue
        if energy + p.energy_j > power + 1e-9 or heat + p.thermal_j > thermal + 1e-9:
            continue
        chosen.append(p)
        used_n.add(p.supply.node_id)
        used_t.add(p.demand.task_id)
        energy += p.energy_j
        heat += p.thermal_j
    return chosen
