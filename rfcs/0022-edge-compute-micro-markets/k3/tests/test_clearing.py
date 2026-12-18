"""Clearing program mechanics: surplus maximization, budgets, safety, determinism."""

from edge_market.clearing import clear
from tests.factories import demand, node, supply, task


def _clear(supply_bids, demand_bids, nodes, tasks, *, budget=1e9, thermal=1e9,
           now=0.0, lam=0.01, count_first=False):
    return clear(epoch_id="e0", supply=supply_bids, demand=demand_bids, nodes=nodes,
                 tasks=tasks, power_budget_j=budget, thermal_budget_j=thermal,
                 power_cap_w=100.0, lambda_e=lam, now_s=now, count_first=count_first)


def test_picks_highest_surplus():
    nodes = {"n0": node("n0"), "n1": node("n1")}
    tasks = {"t0": task("t0")}
    receipt = _clear(
        [supply("n0", wake=500.0, idle_wait=0.0), supply("n1", wake=300.0, idle_wait=0.0)],
        [demand("t0", value=10.0)], nodes, tasks,
    )
    assert [r.node_id for r in receipt.accepted] == ["n1"]


def test_power_budget_forces_choice():
    nodes = {"n0": node("n0"), "n1": node("n1")}
    tasks = {"t0": task("t0", value=10.0), "t1": task("t1", value=9.0)}
    receipt = _clear(
        [supply("n0", wake=100.0, idle_wait=0.0), supply("n1", wake=100.0, idle_wait=0.0)],
        [demand("t0", value=10.0), demand("t1", value=9.0)], nodes, tasks, budget=150.0,
    )
    assert len(receipt.accepted) == 1
    assert receipt.accepted[0].task_id == "t0"
    assert receipt.allocated_energy_j <= 150.0
    assert receipt.validity["power_cap_ok"]


def test_safety_reserved_never_allocated():
    nodes = {"n0": node("n0", safety=True)}
    tasks = {"t0": task("t0")}
    receipt = _clear([supply("n0")], [demand("t0")], nodes, tasks)
    assert receipt.accepted == []
    assert any(r["reason"] == "safety_reserved" for r in receipt.rejected)


def test_deadline_infeasible_rejected():
    nodes = {"n0": node("n0", tau=2.0)}
    tasks = {"t0": task("t0", compute=1.0, deadline=2.5)}
    receipt = _clear([supply("n0")], [demand("t0")], nodes, tasks)
    assert receipt.accepted == []


def test_expired_bid_rejected():
    nodes = {"n0": node("n0")}
    tasks = {"t0": task("t0")}
    receipt = _clear([supply("n0", expires=0.0)], [demand("t0")], nodes, tasks, now=0.0)
    assert receipt.accepted == []


def test_conservation_and_authority():
    nodes = {"n0": node("n0")}
    tasks = {"t0": task("t0")}
    receipt = _clear([supply("n0")], [demand("t0", value=100.0)], nodes, tasks, budget=500.0)
    assert receipt.accepted
    assert receipt.allocated_energy_j <= receipt.budget_energy_j + 1e-9
    artifact = receipt.to_dict()
    assert artifact["authority_state"] == "NO_AUTHORITY"
    assert artifact["conservation"]["residual_j"] >= 0.0


def test_count_first_prefers_more_services():
    nodes = {"n1": node("n1"), "n2": node("n2"), "n3": node("n3")}
    tasks = {"ta": task("ta"), "tb": task("tb"), "tc": task("tc")}
    supply_bids = [supply("n1", wake=1000.0, idle_wait=0.0),
                   supply("n2", wake=400.0, idle_wait=0.0),
                   supply("n3", wake=400.0, idle_wait=0.0)]
    demand_bids = [demand("ta", value=101.0), demand("tb", value=2.0),
                   demand("tc", value=2.0)]
    normal = _clear(supply_bids, demand_bids, nodes, tasks, budget=1000.0)
    counted = _clear(supply_bids, demand_bids, nodes, tasks, budget=1000.0, count_first=True)
    assert len(normal.accepted) == 1
    assert len(counted.accepted) == 2


def test_clearing_is_deterministic():
    nodes = {"n0": node("n0"), "n1": node("n1")}
    tasks = {"t0": task("t0"), "t1": task("t1")}
    kwargs = dict(
        supply_bids=[supply("n0"), supply("n1")],
        demand_bids=[demand("t0"), demand("t1")],
        nodes=nodes, tasks=tasks, budget=500.0,
    )
    a = _clear(**kwargs)
    b = _clear(**kwargs)
    assert [r.reservation_id for r in a.accepted] == [r.reservation_id for r in b.accepted]
    assert a.energy_shadow_price_per_j == b.energy_shadow_price_per_j
