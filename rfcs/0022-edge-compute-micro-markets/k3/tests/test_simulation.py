"""End-to-end epoch simulation smoke tests."""

import math

from edge_market.simulation import (
    POLICIES, SimConfig, paired_deltas, run_grid, run_trace,
)


def test_all_policies_run_clean():
    cfg = SimConfig(n_nodes=8, horizon_s=180.0, traces=1)
    for policy in POLICIES:
        result = run_trace(cfg, policy, 0)
        assert result.arrived > 0
        assert result.energy_j > 0.0
        assert result.violations == []
        assert 0.0 <= result.miss_rate <= 1.0
        assert result.cost_per_completed >= 0.0


def test_market_is_deterministic():
    cfg = SimConfig(n_nodes=8, horizon_s=180.0, traces=1)
    a = run_trace(cfg, "market", 0)
    b = run_trace(cfg, "market", 0)
    assert (a.served, a.missed, a.energy_j, a.cost_per_completed) == \
           (b.served, b.missed, b.energy_j, b.cost_per_completed)


def test_paired_deltas_are_finite():
    cfg = SimConfig(n_nodes=8, horizon_s=180.0)
    grid = run_grid(cfg, [8], policies=("static", "market"), traces=2)
    deltas = paired_deltas(grid, 8)
    assert len(deltas) == 2
    assert all(math.isfinite(d) for d in deltas)
