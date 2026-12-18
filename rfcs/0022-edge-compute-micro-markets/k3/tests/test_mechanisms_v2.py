"""v2 mechanism knobs: queue price, urgency shaping, reliability floor, forward holds."""

from pathlib import Path

from edge_market.simulation import (
    SimConfig, _is_scarce, _reliability_floor, _demand_bid, run_trace,
)
from edge_market.sources import RefineryRunSource
from tests.factories import node, task

FIXTURE = Path(__file__).parent / "fixtures" / "refinery_run"


def test_queue_price_raises_demand_value():
    t = task("t0", value=10.0, late=20.0)
    base = _demand_bid(t, "e0", 0.0, 60.0, 0).price_value
    priced = _demand_bid(t, "e0", 0.0, 60.0, 0, queue_price=1.0).price_value
    assert abs(priced - (base + 20.0)) < 1e-9


def test_service_price_raises_demand_value():
    t = task("t0")
    base = _demand_bid(t, "e0", 0.0, 60.0, 0).price_value
    priced = _demand_bid(t, "e0", 0.0, 60.0, 0, service_price=5.0).price_value
    assert abs(priced - (base + 5.0)) < 1e-9


def test_urgency_grows_as_slack_shrinks():
    t = task("t0")
    base = _demand_bid(t, "e0", 0.0, 60.0, 0).price_value
    loose = _demand_bid(t, "e0", 0.0, 60.0, 0, urgency_gamma=1.0,
                        urgency_tau_s=30.0, slack_s=100.0).price_value
    tight = _demand_bid(t, "e0", 0.0, 60.0, 0, urgency_gamma=1.0,
                        urgency_tau_s=30.0, slack_s=1.0).price_value
    zero = _demand_bid(t, "e0", 0.0, 60.0, 0, urgency_gamma=1.0,
                       urgency_tau_s=30.0, slack_s=0.0).price_value
    assert tight > loose
    assert abs(zero - 2.0 * base) < 1e-9


def test_reliability_floor_picks_cheapest_per_capability():
    nodes = [node("a", "sde", wake=10.0), node("b", "sde", wake=5.0),
             node("c", "xgb", wake=1.0)]
    pending = {"t1": task("t1", capability="sde", deadline=10.0)}
    floor = _reliability_floor(pending, nodes, 0.0, 60.0, set(), frozenset(),
                               1, 15.0, {"sde": 2.0, "xgb": 2.0})
    assert floor == {"b"}


def test_reliability_floor_excludes_awake_and_warm():
    nodes = [node("b", "sde", wake=6.0)]
    pending = {"t1": task("t1", capability="sde", deadline=10.0)}
    floor = _reliability_floor(pending, nodes, 0.0, 60.0, {"b"}, frozenset({"b"}),
                               1, 15.0, {"sde": 2.0})
    assert floor == set()


def test_v2_knobs_activate_and_run_clean():
    cfg = SimConfig(n_nodes=8, horizon_s=300.0, traces=1, queue_price_eta=0.5,
                    service_price_eta=0.5, urgency_gamma=1.0, hold_epochs=2,
                    reliability_floor_per_cap=1)
    result = run_trace(cfg, "market", 0)
    assert result.violations == []
    assert result.queue_price_final > 0.0
    assert result.service_price_final > 0.0
    assert result.cost_per_arrived > 0.0


def test_v2_defaults_are_inert():
    result = run_trace(SimConfig(n_nodes=8, horizon_s=300.0, traces=1), "market", 0)
    assert result.queue_price_final == 0.0
    assert result.warm_energy_j == 0.0


def test_cost_per_arrived_identity():
    result = run_trace(SimConfig(n_nodes=8, horizon_s=300.0, traces=1), "market", 0)
    expected = (result.energy_credit + result.late_credit) / max(1, result.arrived)
    assert abs(result.cost_per_arrived - expected) < 1e-9


def test_is_scarce_signal():
    assert _is_scarce(expired_prev=1, pending_count=0, serviceable_count=64, load_gate=1.0)
    assert _is_scarce(expired_prev=0, pending_count=8, serviceable_count=4, load_gate=1.0)
    assert not _is_scarce(expired_prev=0, pending_count=2, serviceable_count=64, load_gate=1.0)


def test_holds_are_load_gated():
    src = RefineryRunSource(FIXTURE)
    low = run_trace(SimConfig(n_nodes=256, horizon_s=300.0, hold_epochs=2), "market", 0, src)
    high = run_trace(SimConfig(n_nodes=4, horizon_s=300.0, hold_epochs=2), "market", 0, src)
    assert low.warm_energy_j == 0.0
    assert high.warm_energy_j > 0.0


def test_weighted_miss_rate_is_bounded_and_tracks_service():
    src = RefineryRunSource(FIXTURE)
    abundant = run_trace(SimConfig(n_nodes=256, horizon_s=300.0), "market", 0, src)
    constrained = run_trace(SimConfig(n_nodes=4, horizon_s=300.0), "market", 0, src)
    assert abundant.weighted_miss_rate == 0.0
    assert 0.0 < constrained.weighted_miss_rate <= 1.0
