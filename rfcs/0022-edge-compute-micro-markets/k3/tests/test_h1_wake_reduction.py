"""H1: single-node clearing reduces to the Knock-2 wake rule (RFC-0022 Section 6.1)."""

from edge_market.clearing import clear
from edge_market.contracts import Bid, Node, TaskOrder
from edge_market.prices import knock2_wake, theta_wake


def _node(**kw) -> Node:
    base = dict(node_id="n0", capability="sde", tau_wake_s=2.0, wake_energy_j=30.0,
                idle_power_w=6.0, sleep_power_w=0.5, thermal_j_per_s=1.0, speed=1.0)
    base.update(kw)
    return Node(**base)


def _bids(lam: float, e_wake: float, delta_p: float, e_wait: float,
          value: float) -> tuple[Bid, Bid, dict, dict]:
    node = _node(wake_energy_j=e_wake, idle_power_w=delta_p + 0.5, sleep_power_w=0.5)
    task = TaskOrder(task_id="t0", capability="sde", compute_s=1.0, deadline_s=10.0,
                     value=value, late_cost=value, energy_j=0.0, arrival_s=0.0)
    supply = Bid(
        bid_id="bid-s", epoch_id="e0", node_id="n0", kind="supply",
        price_unit="credit_per_j", price_value=lam,
        wake_energy_j=e_wake, idle_wait_energy_j=delta_p * e_wait,
        thermal_debt_j=0.0, data_transfer_j=0.0, cvar_premium_j=0.0,
        tau_wake_ms=2000.0, compute_ms_p50=1000.0, compute_ms_p95=1000.0,
        semantic_loss_bound=0.05, coverage_claim=0.9,
        issued_at_s=0.0, expires_at_s=100.0, nonce="nonce-supply-0001",
    )
    demand = Bid(
        bid_id="bid-d", epoch_id="e0", node_id="homestation", kind="demand",
        price_unit="credit_per_task", price_value=value,
        wake_energy_j=0.0, idle_wait_energy_j=0.0, thermal_debt_j=0.0,
        data_transfer_j=0.0, cvar_premium_j=0.0,
        tau_wake_ms=0.0, compute_ms_p50=1000.0, compute_ms_p95=1000.0,
        semantic_loss_bound=0.05, coverage_claim=0.9,
        issued_at_s=0.0, expires_at_s=100.0, nonce="nonce-demand-0001", task_id="t0",
    )
    return supply, demand, {node.node_id: node}, {task.task_id: task}


def test_wake_rule_reduction_grid():
    checked = 0
    for p in (0.0, 0.1, 0.5, 0.9, 1.0):
        for c_late in (1.0, 10.0, 100.0):
            for lam in (0.001, 0.01, 0.1):
                for e_wake in (5.0, 30.0):
                    for delta_p in (1.0, 5.0):
                        for e_wait in (1.0, 10.0):
                            supply, demand, nodes, tasks = _bids(
                                lam, e_wake, delta_p, e_wait, value=p * c_late)
                            receipt = clear(
                                epoch_id="e0", supply=[supply], demand=[demand],
                                nodes=nodes, tasks=tasks,
                                power_budget_j=1e9, thermal_budget_j=1e9,
                                power_cap_w=100.0, lambda_e=lam, now_s=0.0,
                            )
                            theta = theta_wake(lam, e_wake, delta_p + 0.5, 0.5, e_wait, c_late)
                            expected = knock2_wake(p, theta)
                            got = bool(receipt.accepted)
                            assert got == expected, (p, c_late, lam, e_wake, delta_p, e_wait, theta)
                            checked += 1
    assert checked == 360


def test_exact_tie_rejects_on_both_sides():
    supply, demand, nodes, tasks = _bids(0.01, 30.0, 5.0, 2.0, value=0.01 * (30.0 + 5.0 * 2.0))
    receipt = clear(epoch_id="e0", supply=[supply], demand=[demand], nodes=nodes,
                    tasks=tasks, power_budget_j=1e9, thermal_budget_j=1e9,
                    power_cap_w=100.0, lambda_e=0.01, now_s=0.0)
    assert not receipt.accepted
