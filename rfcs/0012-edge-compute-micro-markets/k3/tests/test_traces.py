"""Synthetic fleet and Hawkes trace generation."""

from edge_market.traces import (
    CAPABILITIES, HawkesParams, hawkes_events, intensity_at, make_nodes, make_tasks,
)

PARAMS = HawkesParams(mu=0.1, alpha=0.05, beta=0.2)


def test_hawkes_is_deterministic_and_bounded():
    a = hawkes_events(300.0, PARAMS, seed=7)
    b = hawkes_events(300.0, PARAMS, seed=7)
    assert a == b
    assert a == sorted(a)
    assert all(0.0 < t <= 300.0 for t in a)
    assert len(a) > 0


def test_intensity_is_positive_and_finite():
    events = hawkes_events(300.0, PARAMS, seed=3)
    values = intensity_at(events, [0.0, 60.0, 120.0, 299.0], PARAMS)
    assert all(v > 0.0 and v == v and v != float("inf") for v in values)


def test_nodes_are_deterministic_and_typed():
    a = make_nodes(8, seed=11)
    b = make_nodes(8, seed=11)
    assert a == b
    assert {n.capability for n in a} == set(CAPABILITIES)
    assert sum(1 for n in a if n.safety_reserved) >= 1


def test_tasks_follow_events():
    events = hawkes_events(120.0, PARAMS, seed=5)
    tasks = make_tasks(events, seed=5)
    assert len(tasks) == len(events)
    assert [t.arrival_s for t in tasks] == events
    assert all(t.deadline_s > t.arrival_s for t in tasks)
    assert all(t.value > 0 and t.late_cost > 0 and t.energy_j > 0 for t in tasks)
