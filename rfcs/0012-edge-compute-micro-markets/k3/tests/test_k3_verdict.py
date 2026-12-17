"""The K3 decision function and bootstrap lower confidence bound."""

from types import SimpleNamespace as NS

from edge_market.simulation import bootstrap_lcb, k3_verdict, monotone_scaling
from run_k3 import _scoreable_nodes

BASE = dict(delta64=0.15, lcb64=0.05, dominant=True, clearing_ms_p50=1.0,
            violations=0, oracle_gap=0.10, random_beats_market=False,
            preregistered=True)


def test_pass_when_all_gates_clear():
    assert k3_verdict(**BASE) == "K3-PASS"


def test_exploratory_without_preregistered_testbed():
    assert k3_verdict(**{**BASE, "preregistered": False}) == "EXPLORATORY"


def test_invariant_violation_is_fatal():
    assert k3_verdict(**{**BASE, "violations": 1}) == "K3-FAIL"


def test_inconclusive_when_oracle_lacks_gap():
    assert k3_verdict(**{**BASE, "oracle_gap": 0.01}) == "K3-INCONCLUSIVE"


def test_inconclusive_when_random_beats_market():
    assert k3_verdict(**{**BASE, "random_beats_market": True}) == "K3-INCONCLUSIVE"


def test_fail_below_delta_threshold():
    assert k3_verdict(**{**BASE, "delta64": 0.05}) == "K3-FAIL"


def test_fail_when_lcb_not_positive():
    assert k3_verdict(**{**BASE, "lcb64": 0.0}) == "K3-FAIL"


def test_fail_when_not_dominant():
    assert k3_verdict(**{**BASE, "dominant": False}) == "K3-FAIL"


def test_fail_when_clearing_too_slow():
    assert k3_verdict(**{**BASE, "clearing_ms_p50": 20.0}) == "K3-FAIL"


def test_fail_when_miss_bound_exceeded():
    assert k3_verdict(**{**BASE, "miss_bound_ok": False}) == "K3-FAIL"


def test_bootstrap_lcb_properties():
    constant = bootstrap_lcb([0.1] * 50, resamples=300)
    assert abs(constant - 0.1) < 1e-9
    noisy = bootstrap_lcb([0.0, 0.2] * 25, resamples=300)
    assert noisy < 0.1


def test_monotone_scaling_covers_every_node_count():
    assert monotone_scaling({1: 0.0, 4: 0.1, 16: 0.2, 64: 0.3})
    assert not monotone_scaling({1: 0.0, 4: -0.36, 16: -0.38, 64: 0.52, 256: 0.62})
    assert monotone_scaling({1: 0.2, 4: 0.1}, tolerance=0.15)


def test_scoreable_nodes_excludes_unstable_cells():
    grid = {
        (4, "market"): [NS(served=50)], (4, "static"): [NS(served=40)],
        (16, "market"): [NS(served=2)], (16, "static"): [NS(served=30)],
    }
    assert _scoreable_nodes(grid, [4, 16]) == [4]
