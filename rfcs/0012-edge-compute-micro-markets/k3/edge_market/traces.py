"""Synthetic edge fleets and Hawkes TaskOrder arrivals.

Workload traces are synthetic. They are parameterized by measured power-profile
ranges but are not the pre-registered K3 testbed (the refinery-simulation pump train).
"""

from __future__ import annotations

import math
import random
from dataclasses import dataclass

from .contracts import Node, TaskOrder

CAPABILITIES = ("sde", "xgb", "kan", "aci")


def make_nodes(n: int, seed: int) -> list[Node]:
    rng = random.Random(seed)
    nodes: list[Node] = []
    for i in range(n):
        nodes.append(Node(
            node_id=f"node-{i:04d}",
            capability=CAPABILITIES[i % len(CAPABILITIES)],
            tau_wake_s=rng.uniform(0.5, 5.0),
            wake_energy_j=rng.uniform(5.0, 60.0),
            idle_power_w=rng.uniform(3.0, 12.0),
            sleep_power_w=rng.uniform(0.1, 1.0),
            thermal_j_per_s=rng.uniform(0.5, 3.0),
            speed=rng.uniform(0.5, 2.0),
            safety_reserved=(i % 17 == 0),
            attested_meter=(rng.random() < 0.5),
            battery_soc=rng.uniform(0.15, 1.0),
            bond_credit=rng.uniform(50.0, 200.0),
        ))
    return nodes


@dataclass(frozen=True)
class HawkesParams:
    mu: float          # baseline rate, events/s
    alpha: float       # jump per event
    beta: float        # decay, 1/s

    @property
    def branching(self) -> float:
        return self.alpha / self.beta


def hawkes_events(horizon_s: float, params: HawkesParams, seed: int) -> list[float]:
    """Exact Ogata thinning for an exponential-kernel Hawkes process."""
    rng = random.Random(seed)
    events: list[float] = []
    t = 0.0
    last = 0.0
    lam = params.mu
    while True:
        upper = lam
        if upper <= 0:
            break
        t += rng.expovariate(upper)
        if t > horizon_s:
            break
        lam_t = params.mu + (lam - params.mu) * math.exp(-params.beta * (t - last))
        last = t
        if rng.random() * upper <= lam_t:
            events.append(t)
            lam = lam_t + params.alpha
        else:
            lam = lam_t
    return events


def intensity_at(events: list[float], times: list[float], params: HawkesParams) -> list[float]:
    """Intensity at ascending query times, computed incrementally in O(n + m)."""
    out: list[float] = []
    idx = 0
    lam = params.mu
    last = 0.0
    for t in times:
        lam = params.mu + (lam - params.mu) * math.exp(-params.beta * max(0.0, t - last))
        while idx < len(events) and events[idx] <= t:
            lam += params.alpha * math.exp(-params.beta * (t - events[idx]))
            idx += 1
        out.append(lam)
        last = t
    return out


def make_tasks(events: list[float], seed: int) -> list[TaskOrder]:
    rng = random.Random(seed ^ 0xBEEF)
    tasks: list[TaskOrder] = []
    for k, t in enumerate(events):
        compute = rng.uniform(0.5, 6.0)
        tasks.append(TaskOrder(
            task_id=f"task-{k:06d}",
            capability=rng.choice(CAPABILITIES),
            compute_s=compute,
            deadline_s=t + rng.uniform(10.0, 90.0),
            value=10.0 * rng.lognormvariate(1.0, 0.6),
            late_cost=10.0 * rng.lognormvariate(1.3, 0.5),
            energy_j=rng.uniform(10.0, 80.0),
            coverage_claim=rng.choice((0.8, 0.9, 0.95)),
            arrival_s=t,
        ))
    return tasks
