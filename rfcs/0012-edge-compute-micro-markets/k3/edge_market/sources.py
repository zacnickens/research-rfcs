"""Trace sources for the K3 harness.

Two implementations:

- ``HawkesSource``: the synthetic self-exciting workload used in exploratory runs.
- ``RefineryRunSource``: a pinned, non-vendoring adapter over a refinery-simulation
  pump-demo run directory. It consumes only operational ``Observation.v1`` records
  from ``observations.jsonl``; it never reads ``evaluation/``, fault labels, or
  simulator ground truth.

Provenance for the refinery adapter is recorded in ``k3/refinery_pin.json``.
"""

from __future__ import annotations

import bisect
import json
import math
import random
from dataclasses import dataclass
from datetime import datetime
from pathlib import Path
from typing import Protocol

from .contracts import TaskOrder
from .traces import HawkesParams, hawkes_events, intensity_at, make_tasks

CAPABILITIES = ("sde", "xgb", "kan", "aci")

_COMPUTE_S = {"sde": 2.0, "xgb": 0.5, "kan": 1.5, "aci": 0.25}

_SIGNAL_CAPABILITY = (
    ("vibration", "sde"), ("temperature", "sde"), ("process", "sde"), ("flow", "sde"),
    ("pressure", "sde"),
    ("inspection", "kan"), ("thermal", "kan"), ("motion", "kan"), ("visual", "kan"),
    ("efficiency", "kan"), ("degradation", "kan"),
    ("alarm", "xgb"), ("status", "xgb"), ("run", "xgb"), ("discrete", "xgb"),
    ("confidence", "aci"), ("calibration", "aci"), ("coverage", "aci"),
)


@dataclass(frozen=True)
class Trace:
    events: list[float]
    tasks: list[TaskOrder]
    intensities: list[float]
    source_name: str
    preregistered: bool = False


class TraceSource(Protocol):
    name: str

    def load(self, n_nodes: int, seed: int, horizon_s: float,
             epoch_times: list[float]) -> Trace: ...


@dataclass(frozen=True)
class HawkesSource:
    mu: float = 0.015
    alpha: float = 0.03
    beta: float = 0.1
    name: str = "hawkes"

    def load(self, n_nodes: int, seed: int, horizon_s: float,
             epoch_times: list[float]) -> Trace:
        params = HawkesParams(mu=self.mu * max(1.0, n_nodes / 4.0),
                              alpha=self.alpha, beta=self.beta)
        events = hawkes_events(horizon_s, params, seed)
        return Trace(
            events=events,
            tasks=make_tasks(events, seed),
            intensities=intensity_at(events, epoch_times, params),
            source_name=self.name,
        )


def empirical_intensity(events: list[float], times: list[float],
                        window_s: float = 60.0) -> list[float]:
    """Causal rolling-window arrival rate, in events per second."""
    out: list[float] = []
    for t in times:
        hi = bisect.bisect_right(events, t)
        lo = bisect.bisect_right(events, t - window_s)
        out.append(max(1.0, float(hi - lo)) / window_s)
    return out


def _parse_ts(value: str) -> datetime:
    return datetime.fromisoformat(value.replace("Z", "+00:00"))


def _numeric_leaves(value: object) -> list[float]:
    if isinstance(value, bool):
        return []
    if isinstance(value, (int, float)):
        return [float(value)]
    if isinstance(value, dict):
        return [x for v in value.values() for x in _numeric_leaves(v)]
    if isinstance(value, list):
        return [x for v in value for x in _numeric_leaves(v)]
    return []


def _capability(signal_class: str) -> str:
    lowered = signal_class.lower()
    for token, capability in _SIGNAL_CAPABILITY:
        if token in lowered:
            return capability
    return "xgb"


def _severity(record: dict) -> float:
    numbers = _numeric_leaves(record.get("value"))
    magnitude = sum(abs(x) for x in numbers) if numbers else 1.0
    confidence = float(record.get("confidence", 1.0))
    confidence = min(1.0, max(0.0, confidence))
    return magnitude * (1.0 + 2.0 * (1.0 - confidence))


_REQUIRED_FIELDS = ("observation_id", "schema_version", "observed_at",
                    "signal_class", "value", "confidence")


@dataclass(frozen=True)
class RefineryRunSource:
    """Adapter over a refinery pump-demo run directory (observations only)."""

    run_dir: Path
    deadline_slack_s: float = 30.0
    intensity_window_s: float = 60.0
    jitter: float = 0.1
    max_events: int | None = None
    name: str = "refinery-run"
    preregistered: bool = False

    def load(self, n_nodes: int, seed: int, horizon_s: float,
             epoch_times: list[float]) -> Trace:
        path = self.run_dir / "observations.jsonl"
        records: list[tuple[datetime, dict]] = []
        for line in path.read_text(encoding="utf-8").splitlines():
            if not line.strip():
                continue
            record = json.loads(line)
            missing = [k for k in _REQUIRED_FIELDS if k not in record]
            if missing:
                raise ValueError(f"{path}: observation missing fields {missing}")
            if record["schema_version"] != "observation.v1":
                raise ValueError(f"{path}: unsupported contract {record['schema_version']!r}")
            records.append((_parse_ts(record["observed_at"]), record))
        if not records:
            raise ValueError(f"{path}: no observations")
        records.sort(key=lambda item: (item[0], item[1]["observation_id"]))
        t0 = records[0][0]

        grouped: dict[float, list[dict]] = {}
        for observed_at, record in records:
            t = (observed_at - t0).total_seconds()
            if 0.0 <= t <= horizon_s:
                grouped.setdefault(round(t, 6), []).append(record)
        events = sorted(grouped)
        if self.max_events is not None and len(events) > self.max_events:
            stride = math.ceil(len(events) / self.max_events)
            events = events[::stride]
            grouped = {t: grouped[t] for t in events}

        rng = random.Random(seed)
        tasks: list[TaskOrder] = []
        for t in events:
            for record in sorted(grouped[t], key=lambda r: r["observation_id"]):
                capability = _capability(record["signal_class"])
                severity = _severity(record)
                jitter = 1.0 + self.jitter * (2.0 * rng.random() - 1.0)
                value = max(1.0, 5.0 + severity) * jitter
                compute = _COMPUTE_S[capability]
                tasks.append(TaskOrder(
                    task_id=f"ref-{record['observation_id']}",
                    capability=capability,
                    compute_s=compute,
                    deadline_s=t + max(self.deadline_slack_s, compute + 6.0),
                    value=value,
                    late_cost=3.0 * value,
                    energy_j=10.0 + severity,
                    coverage_claim=min(1.0, max(0.0, float(record.get("confidence", 0.9)))),
                    arrival_s=t,
                ))
        return Trace(
            events=events,
            tasks=tasks,
            intensities=empirical_intensity(events, epoch_times, self.intensity_window_s),
            source_name=self.name,
            preregistered=self.preregistered,
        )
