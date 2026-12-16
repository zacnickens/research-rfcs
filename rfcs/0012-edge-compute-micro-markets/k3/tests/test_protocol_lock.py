"""Protocol lock verification for the K3 runner."""

from types import SimpleNamespace

from run_k3 import _lock_matches


def _args(**overrides) -> SimpleNamespace:
    base = dict(source="refinery", nodes=[1, 4, 16, 64, 256], traces=100,
                horizon=900.0, epoch=60.0, power_cap=6.0, seed=0)
    base.update(overrides)
    return SimpleNamespace(**base)


def _lock(**overrides) -> dict:
    base = dict(source="refinery", nodes=[1, 4, 16, 64, 256], traces=100,
                horizon_s=900.0, epoch_s=60.0, power_cap_w_per_node=6.0,
                seed=0, adapter_version="refinery-run.v1",
                protocol_class="reduced")
    base.update(overrides)
    return base


def test_matching_lock_is_accepted():
    ok, why = _lock_matches(_lock(), _args())
    assert ok, why


def test_trace_count_mismatch_is_rejected():
    ok, why = _lock_matches(_lock(traces=10), _args())
    assert not ok and "traces" in why


def test_incomplete_grid_is_rejected():
    nodes = [1, 4, 16, 64]
    ok, why = _lock_matches(_lock(nodes=nodes), _args(nodes=nodes))
    assert not ok and "256" in why


def test_hawkes_source_is_rejected_for_a_verdict():
    ok, why = _lock_matches(_lock(source="hawkes"), _args(source="hawkes"))
    assert not ok and "refinery" in why


def test_unknown_adapter_version_is_rejected():
    ok, why = _lock_matches(_lock(adapter_version="refinery-run.v0"), _args())
    assert not ok and "adapter version" in why


def test_full_protocol_requires_thirty_day_traces():
    ok, why = _lock_matches(_lock(protocol_class="full"), _args())
    assert not ok and "30-day" in why


def test_unknown_protocol_class_is_rejected():
    ok, why = _lock_matches(_lock(protocol_class="vibes"), _args())
    assert not ok and "protocol class" in why
