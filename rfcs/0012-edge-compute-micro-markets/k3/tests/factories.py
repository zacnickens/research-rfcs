"""Deterministic contract factories for the harness tests."""

from edge_market.contracts import Bid, Node, TaskOrder


def node(node_id: str = "n0", capability: str = "sde", tau: float = 2.0,
         wake: float = 30.0, idle: float = 6.0, sleep: float = 0.5,
         thermal: float = 1.0, safety: bool = False, attested: bool = True,
         soc: float = 1.0, bond: float = 100.0) -> Node:
    return Node(node_id=node_id, capability=capability, tau_wake_s=tau,
                wake_energy_j=wake, idle_power_w=idle, sleep_power_w=sleep,
                thermal_j_per_s=thermal, speed=1.0, safety_reserved=safety,
                attested_meter=attested, battery_soc=soc, bond_credit=bond)


def task(task_id: str = "t0", capability: str = "sde", compute: float = 1.0,
         deadline: float = 10.0, value: float = 10.0, late: float = 20.0,
         energy: float = 0.0, arrival: float = 0.0, coverage: float = 0.9) -> TaskOrder:
    return TaskOrder(task_id=task_id, capability=capability, compute_s=compute,
                     deadline_s=deadline, value=value, late_cost=late,
                     energy_j=energy, coverage_claim=coverage, arrival_s=arrival)


def supply(node_id: str = "n0", lam: float = 0.01, wake: float = 30.0,
           idle_wait: float = 25.0, thermal: float = 0.0, premium: float = 0.0,
           expires: float = 100.0, nonce: str | None = None,
           epoch: str = "e0") -> Bid:
    return Bid(
        bid_id=f"bid-s-{node_id}", epoch_id=epoch, node_id=node_id, kind="supply",
        price_unit="credit_per_j", price_value=lam,
        wake_energy_j=wake, idle_wait_energy_j=idle_wait, thermal_debt_j=thermal,
        data_transfer_j=0.0, cvar_premium_j=premium,
        tau_wake_ms=2000.0, compute_ms_p50=1000.0, compute_ms_p95=2000.0,
        semantic_loss_bound=0.05, coverage_claim=0.9,
        issued_at_s=0.0, expires_at_s=expires,
        nonce=nonce or f"nonce-s-{node_id}-000001",
    )


def demand(task_id: str = "t0", value: float = 10.0, expires: float = 100.0,
           nonce: str | None = None, epoch: str = "e0") -> Bid:
    return Bid(
        bid_id=f"bid-d-{task_id}", epoch_id=epoch, node_id="homestation", kind="demand",
        price_unit="credit_per_task", price_value=value,
        wake_energy_j=0.0, idle_wait_energy_j=0.0, thermal_debt_j=0.0,
        data_transfer_j=0.0, cvar_premium_j=0.0,
        tau_wake_ms=0.0, compute_ms_p50=1000.0, compute_ms_p95=2000.0,
        semantic_loss_bound=0.05, coverage_claim=0.9,
        issued_at_s=0.0, expires_at_s=expires,
        nonce=nonce or f"nonce-d-{task_id}-000001", task_id=task_id,
    )
