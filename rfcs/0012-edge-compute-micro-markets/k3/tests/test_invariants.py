"""Mechanical checks for invariants I1-I9."""

from edge_market.contracts import Reservation
from edge_market.invariants import (
    i1_conservation, i2_no_double_spend, i3_feasibility, i4_authority,
    i5_safety_reserved, i6_meter_granularity, i7_credit_caps, i8_hysteresis, i9_replay,
)
from tests.factories import node, supply, task


def _res(node_id="n0", task_id="t0", energy=10.0, thermal=1.0) -> Reservation:
    return Reservation(reservation_id=f"res-{node_id}-{task_id}", node_id=node_id,
                       task_id=task_id, energy_j=energy, thermal_j=thermal,
                       price_credit=1.0, clearing_price_per_j=0.01, wake_required=True)


def test_i1_conservation():
    assert i1_conservation(10.0, 20.0) == []
    assert i1_conservation(30.0, 20.0)
    assert i1_conservation(0.0, 20.0, settled_j=10.0, metered_j=8.0, uncertainty_j=1.0)
    assert i1_conservation(0.0, 20.0, settled_j=9.0, metered_j=8.0, uncertainty_j=1.0) == []


def test_i2_no_double_spend():
    assert i2_no_double_spend(["r1", "r2"], []) == []
    assert i2_no_double_spend(["r1", "r1"], [])
    assert i2_no_double_spend(["r1"], ["r1", "r1"])


def test_i3_feasibility():
    nodes = {"n0": node("n0", tau=2.0)}
    tasks = {"t0": task("t0", compute=1.0, deadline=10.0)}
    assert i3_feasibility([_res()], nodes, tasks, now_s=0.0) == []
    late = {"t0": task("t0", compute=1.0, deadline=2.5)}
    assert i3_feasibility([_res()], nodes, late, now_s=0.0)
    wrong = {"t0": task("t0", capability="xgb")}
    assert i3_feasibility([_res()], nodes, wrong, now_s=0.0)
    assert i3_feasibility([], nodes, tasks, now_s=0.0, thermal_allocated_j=10.0,
                          thermal_budget_j=5.0)


def test_i4_authority():
    assert i4_authority([{"authority_state": "NO_AUTHORITY"}]) == []
    assert i4_authority([{"authority_state": "AUTHORITY"}])
    assert i4_authority([supply("n0")]) == []


def test_i5_safety_reserved():
    assert i5_safety_reserved([_res()], {"n0": node("n0")}) == []
    assert i5_safety_reserved([_res()], {"n0": node("n0", safety=True)})


def test_i6_meter_granularity():
    assert i6_meter_granularity("unattested", 1000.0, 1000.0) == []
    assert i6_meter_granularity("unattested", 1050.0, 1000.0)
    assert i6_meter_granularity("attested", 1050.0, 1000.0) == []
    assert i6_meter_granularity("unattested", 1000.0, 0.0)


def test_i7_credit_caps():
    assert i7_credit_caps(10.0, 20.0) == []
    assert i7_credit_caps(30.0, 20.0)
    assert i7_credit_caps(0.0, 20.0, {"issuer": 10.0}, {"issuer": 5.0})
    assert i7_credit_caps(0.0, 20.0, {"issuer": 4.0}, {"issuer": 5.0}) == []


def test_i8_hysteresis():
    assert i8_hysteresis(60.0, 60.0) == []
    assert i8_hysteresis(30.0, 60.0)


def test_i9_replay():
    fresh = supply("n0", nonce="nonce-unique-0001", expires=100.0)
    assert i9_replay([fresh], now_s=0.0, seen_nonces=set()) == []
    assert i9_replay([fresh], now_s=0.0, seen_nonces={"nonce-unique-0001"})
    expired = supply("n0", nonce="nonce-unique-0002", expires=0.0)
    assert i9_replay([expired], now_s=0.0, seen_nonces=set())
