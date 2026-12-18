"""Trace sources: Hawkes shape and the pinned refinery-run adapter."""

from pathlib import Path

from edge_market.sources import HawkesSource, RefineryRunSource, empirical_intensity

FIXTURE = Path(__file__).parent / "fixtures" / "refinery_run"
EPOCH_TIMES = [0.0, 60.0, 120.0, 180.0, 240.0]


def test_empirical_intensity_positive():
    values = empirical_intensity([1.0, 2.0, 3.0, 100.0], [0.0, 50.0, 100.0], 60.0)
    assert all(v > 0.0 for v in values)
    assert values[-1] >= values[0]


def test_hawkes_source_shape():
    trace = HawkesSource().load(8, 3, 300.0, EPOCH_TIMES)
    assert trace.events
    assert len(trace.intensities) == len(EPOCH_TIMES)
    assert trace.source_name == "hawkes"
    assert trace.preregistered is False


def test_refinery_reads_observations_only(monkeypatch, tmp_path):
    source_text = (FIXTURE / "observations.jsonl").read_text(encoding="utf-8")
    run_dir = tmp_path / "run"
    run_dir.mkdir()
    (run_dir / "observations.jsonl").write_text(source_text, encoding="utf-8")
    (run_dir / "evaluation").mkdir()
    (run_dir / "evaluation" / "truth.json").write_text(
        '{"bearing_wear": 0.91, "seal_damage": 0.4}', encoding="utf-8")

    opened: list[str] = []
    real = Path.read_text

    def spy(self, *args, **kwargs):
        opened.append(str(self))
        return real(self, *args, **kwargs)

    monkeypatch.setattr(Path, "read_text", spy)
    trace = RefineryRunSource(run_dir).load(8, 0, 300.0, EPOCH_TIMES)

    assert opened and all(path.endswith("observations.jsonl") for path in opened)
    assert trace.events == sorted(trace.events)
    assert trace.tasks
    assert {t.capability for t in trace.tasks} <= {"sde", "xgb", "kan", "aci"}
    assert all("bearing_wear" not in t.task_id for t in trace.tasks)
    assert trace.source_name == "refinery-run"


def test_refinery_is_deterministic_and_seed_jitters_attributes():
    a = RefineryRunSource(FIXTURE).load(8, 0, 300.0, EPOCH_TIMES)
    b = RefineryRunSource(FIXTURE).load(8, 0, 300.0, EPOCH_TIMES)
    c = RefineryRunSource(FIXTURE).load(8, 1, 300.0, EPOCH_TIMES)
    assert [t.task_id for t in a.tasks] == [t.task_id for t in b.tasks]
    assert [t.value for t in a.tasks] == [t.value for t in b.tasks]
    assert a.events == c.events
    assert [t.value for t in a.tasks] != [t.value for t in c.tasks]


def test_refinery_horizon_filter():
    trace = RefineryRunSource(FIXTURE).load(8, 0, 30.0, [0.0, 30.0])
    assert trace.events
    assert max(trace.events) <= 30.0
