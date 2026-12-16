"""Mechanical checks for invariants I1-I9 of RFC-0012 Section 4.

Each check returns a list of human-readable violations; an empty list means pass.
"""

from __future__ import annotations

from typing import Any, Iterable

from .contracts import Bid, Node, Reservation, TaskOrder


def i1_conservation(allocated_j: float, budget_j: float, settled_j: float | None = None,
                    metered_j: float | None = None, uncertainty_j: float = 0.0) -> list[str]:
    out: list[str] = []
    if allocated_j > budget_j + 1e-9:
        out.append(f"I1: allocated {allocated_j:.3f} J exceeds budget {budget_j:.3f} J")
    if settled_j is not None and metered_j is not None:
        if settled_j > metered_j + uncertainty_j + 1e-9:
            out.append(f"I1: settled {settled_j:.3f} J exceeds metered+uncertainty "
                       f"{metered_j + uncertainty_j:.3f} J")
    return out


def i2_no_double_spend(reservation_ids: Iterable[str], settled_reservation_ids: Iterable[str]) -> list[str]:
    reservations = list(reservation_ids)
    settled = list(settled_reservation_ids)
    out: list[str] = []
    if len(reservations) != len(set(reservations)):
        out.append("I2: duplicate reservation id within an epoch")
    double = set(reservations) & set(settled)
    if len(settled) > 1 and len(set(settled)) != len(settled):
        out.append("I2: reservation settled more than once")
    if double and len(settled) > len(set(settled)):
        out.append(f"I2: double-spent reservations {sorted(double)}")
    return out


def i3_feasibility(reservations: Iterable[Reservation], nodes: dict[str, Node],
                   tasks: dict[str, TaskOrder], now_s: float,
                   thermal_allocated_j: float | None = None,
                   thermal_budget_j: float | None = None) -> list[str]:
    out: list[str] = []
    for r in reservations:
        node = nodes.get(r.node_id)
        task = tasks.get(r.task_id)
        if node is None or task is None:
            out.append(f"I3: reservation {r.reservation_id} references unknown node/task")
            continue
        if node.capability != task.capability:
            out.append(f"I3: {r.reservation_id} capability mismatch "
                       f"({node.capability} vs {task.capability})")
        if node.tau_wake_s + task.compute_s > task.remaining_s(now_s) + 1e-9:
            out.append(f"I3: {r.reservation_id} infeasible: tau+c={node.tau_wake_s + task.compute_s:.2f}s "
                       f"> deadline in {task.remaining_s(now_s):.2f}s")
    if thermal_allocated_j is not None and thermal_budget_j is not None:
        if thermal_allocated_j > thermal_budget_j + 1e-9:
            out.append(f"I3: thermal {thermal_allocated_j:.3f} J exceeds budget {thermal_budget_j:.3f} J")
    return out


def i4_authority(artifacts: Iterable[Any]) -> list[str]:
    out: list[str] = []
    for a in artifacts:
        state = a.get("authority_state") if isinstance(a, dict) else getattr(a, "authority_state", None)
        if state != "NO_AUTHORITY":
            out.append(f"I4: artifact carries authority_state={state!r}")
    return out


def i5_safety_reserved(reservations: Iterable[Reservation], nodes: dict[str, Node]) -> list[str]:
    out: list[str] = []
    for r in reservations:
        node = nodes.get(r.node_id)
        if node is not None and node.safety_reserved:
            out.append(f"I5: safety-reserved node {r.node_id} was allocated")
    return out


def i6_meter_granularity(accuracy_class: str, billed_j: float, granularity_j: float) -> list[str]:
    out: list[str] = []
    if accuracy_class == "unattested":
        if granularity_j <= 0:
            out.append("I6: unattested meter requires a positive settlement granularity")
        elif abs(billed_j / granularity_j - round(billed_j / granularity_j)) > 1e-9:
            out.append(f"I6: unattested meter billed {billed_j:.3f} J without "
                       f"{granularity_j:.1f} J quantization")
    return out


def i7_credit_caps(spent_credit: float, cap_credit: float,
                   issuer_spend: dict[str, float] | None = None,
                   issuer_limits: dict[str, float] | None = None) -> list[str]:
    out: list[str] = []
    if spent_credit > cap_credit + 1e-9:
        out.append(f"I7: broker spent {spent_credit:.2f} > cap {cap_credit:.2f}")
    if issuer_spend and issuer_limits:
        for issuer, spent in issuer_spend.items():
            limit = issuer_limits.get(issuer)
            if limit is not None and spent > limit + 1e-9:
                out.append(f"I7: issuer {issuer} spent {spent:.2f} > limit {limit:.2f}")
    return out


def i8_hysteresis(epoch_s: float, t_be_s: float) -> list[str]:
    if epoch_s < t_be_s:
        return [f"I8: epoch {epoch_s:.1f}s shorter than break-even dwell {t_be_s:.1f}s"]
    return []


def i9_replay(bids: Iterable[Bid], now_s: float, seen_nonces: set[str]) -> list[str]:
    out: list[str] = []
    local: set[str] = set()
    for b in bids:
        if b.expires_at_s <= now_s:
            out.append(f"I9: bid {b.bid_id} expired at {b.expires_at_s:.1f}s (now {now_s:.1f}s)")
        if b.nonce in seen_nonces or b.nonce in local:
            out.append(f"I9: nonce replay for bid {b.bid_id}")
        local.add(b.nonce)
    return out
