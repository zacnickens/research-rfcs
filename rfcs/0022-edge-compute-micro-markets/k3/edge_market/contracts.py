"""Typed wire contracts (harness subset) for RFC-0022.

The dataclasses mirror the normative JSON Schemas in ../../schemas/. Signatures are
deterministic placeholders, not cryptographic signatures: this harness has no keys.
"""

from __future__ import annotations

import hashlib
import json
from dataclasses import dataclass, field
from datetime import datetime, timedelta, timezone
from pathlib import Path
from typing import Any

AUTHORITY = "NO_AUTHORITY"
_EPOCH0 = datetime(2026, 12, 16, tzinfo=timezone.utc)
_SCHEMA_DIR = Path(__file__).resolve().parents[2] / "schemas"


def iso(seconds: float) -> str:
    return (_EPOCH0 + timedelta(seconds=float(seconds))).isoformat().replace("+00:00", "Z")


def det_id(prefix: str, *parts: object) -> str:
    h = hashlib.sha256("|".join(map(str, parts)).encode()).hexdigest()[:24]
    return f"{prefix}_{h}"


def placeholder_signature(payload: Any) -> dict[str, str]:
    digest = hashlib.sha256(json.dumps(payload, sort_keys=True, default=str).encode()).hexdigest()
    return {"alg": "Ed25519", "key_id": "harness-placeholder", "sig": f"placeholder:{digest[:64]}"}


@dataclass(frozen=True)
class Node:
    node_id: str
    capability: str
    tau_wake_s: float
    wake_energy_j: float
    idle_power_w: float
    sleep_power_w: float
    thermal_j_per_s: float
    speed: float
    safety_reserved: bool = False
    attested_meter: bool = False
    battery_soc: float = 1.0
    bond_credit: float = 100.0

    def incremental_energy_j(self, epoch_s: float, already_awake: bool = False) -> float:
        wake = 0.0 if already_awake else self.wake_energy_j
        return wake + self.idle_power_w * epoch_s


@dataclass(frozen=True)
class TaskOrder:
    task_id: str
    capability: str
    compute_s: float
    deadline_s: float          # absolute time
    value: float               # credits
    late_cost: float           # credits
    energy_j: float
    coverage_claim: float = 0.9
    arrival_s: float = 0.0

    def remaining_s(self, now_s: float) -> float:
        return self.deadline_s - now_s


@dataclass(frozen=True)
class Bid:
    bid_id: str
    epoch_id: str
    node_id: str
    kind: str                  # "supply" | "demand"
    price_unit: str            # "credit_per_j" | "credit_per_task"
    price_value: float
    wake_energy_j: float
    idle_wait_energy_j: float
    thermal_debt_j: float
    data_transfer_j: float
    cvar_premium_j: float
    tau_wake_ms: float
    compute_ms_p50: float
    compute_ms_p95: float
    semantic_loss_bound: float
    coverage_claim: float
    issued_at_s: float
    expires_at_s: float
    nonce: str
    task_id: str | None = None
    bond_ref: str | None = None
    authority_state: str = AUTHORITY

    @property
    def total_energy_j(self) -> float:
        return (self.wake_energy_j + self.idle_wait_energy_j + self.thermal_debt_j
                + self.data_transfer_j + self.cvar_premium_j)

    def ask_credit(self) -> float:
        if self.price_unit == "credit_per_j":
            return self.price_value * self.total_energy_j
        return self.price_value

    def to_dict(self) -> dict[str, Any]:
        cost = {
            "wake_energy_j": self.wake_energy_j,
            "idle_wait_energy_j": self.idle_wait_energy_j,
            "thermal_debt_j": self.thermal_debt_j,
            "data_transfer_j": self.data_transfer_j,
            "cvar_premium_j": self.cvar_premium_j,
        }
        attrs = {
            "tau_wake_ms": self.tau_wake_ms,
            "compute_ms_p50": self.compute_ms_p50,
            "compute_ms_p95": self.compute_ms_p95,
            "semantic_loss_bound": self.semantic_loss_bound,
            "coverage_claim": self.coverage_claim,
        }
        body: dict[str, Any] = {
            "schema": "resonance.edge_market.bid.v1",
            "bid_id": self.bid_id,
            "epoch_id": self.epoch_id,
            "node_id": self.node_id,
            "kind": self.kind,
            "price": {"unit": self.price_unit, "value": self.price_value},
            "cost_breakdown": cost,
            "attributes": attrs,
            "issued_at": iso(self.issued_at_s),
            "expires_at": iso(self.expires_at_s),
            "nonce": self.nonce,
            "authority_state": self.authority_state,
        }
        if self.task_id is not None:
            body["task_order_id"] = self.task_id
        if self.bond_ref is not None:
            body["bond_ref"] = self.bond_ref
        body["signature"] = placeholder_signature(body)
        return body


@dataclass(frozen=True)
class Reservation:
    reservation_id: str
    node_id: str
    task_id: str
    energy_j: float
    thermal_j: float
    price_credit: float
    clearing_price_per_j: float
    wake_required: bool

    def to_dict(self) -> dict[str, Any]:
        return {
            "bid_id": det_id("bid", self.node_id, self.task_id),
            "node_id": self.node_id,
            "task_order_id": self.task_id,
            "allocated_energy_j": self.energy_j,
            "clearing_price": self.price_credit,
            "reservation_id": self.reservation_id,
        }


@dataclass
class ClearingReceipt:
    clearing_id: str
    epoch_id: str
    rule: str
    accepted: list[Reservation]
    rejected: list[dict[str, str]]
    energy_shadow_price_per_j: float
    thermal_shadow_price_per_j: float
    power_cap_w: float
    price_ttl_ms: int
    allocated_energy_j: float
    budget_energy_j: float
    validity: dict[str, bool]
    issued_at_s: float
    authority_state: str = AUTHORITY

    def to_dict(self) -> dict[str, Any]:
        body: dict[str, Any] = {
            "schema": "resonance.edge_market.clearing_receipt.v1",
            "clearing_id": self.clearing_id,
            "epoch_id": self.epoch_id,
            "rule": self.rule,
            "accepted": [r.to_dict() for r in self.accepted],
            "rejected": self.rejected,
            "prices": {
                "energy_shadow_price_per_j": self.energy_shadow_price_per_j,
                "thermal_shadow_price_per_j": self.thermal_shadow_price_per_j,
                "power_cap_w": self.power_cap_w,
                "price_ttl_ms": self.price_ttl_ms,
            },
            "conservation": {
                "allocated_energy_j": self.allocated_energy_j,
                "budget_energy_j": self.budget_energy_j,
                "residual_j": max(0.0, self.budget_energy_j - self.allocated_energy_j),
            },
            "validity": self.validity,
            "issued_at": iso(self.issued_at_s),
            "authority_state": self.authority_state,
        }
        body["signature"] = placeholder_signature(body)
        return body


@dataclass(frozen=True)
class MeterReading:
    reading_id: str
    node_id: str
    epoch_id: str
    window_start_s: float
    window_end_s: float
    energy_j: float
    uncertainty_j: float
    source: str
    accuracy_class: str
    nonce: str
    authority_state: str = AUTHORITY

    def to_dict(self) -> dict[str, Any]:
        body: dict[str, Any] = {
            "schema": "resonance.edge_market.meter_reading.v1",
            "reading_id": self.reading_id,
            "node_id": self.node_id,
            "epoch_id": self.epoch_id,
            "window": {"start": iso(self.window_start_s), "end": iso(self.window_end_s)},
            "energy_j": self.energy_j,
            "uncertainty_j": self.uncertainty_j,
            "source": self.source,
            "accuracy_class": self.accuracy_class,
            "nonce": self.nonce,
            "authority_state": self.authority_state,
        }
        body["signature"] = placeholder_signature(body)
        return body


@dataclass(frozen=True)
class SettlementEntry:
    node_id: str
    task_order_id: str
    clearing_id: str
    meter_reading_id: str
    energy_delivered_j: float
    energy_billed_j: float
    deadline_met: bool
    coverage_realized: float | None
    credit_delta: float
    slash_credit: float
    dispute_state: str = "none"

    def to_dict(self) -> dict[str, Any]:
        return {
            "node_id": self.node_id,
            "task_order_id": self.task_order_id,
            "clearing_id": self.clearing_id,
            "meter_reading_id": self.meter_reading_id,
            "energy_delivered_j": self.energy_delivered_j,
            "energy_billed_j": self.energy_billed_j,
            "deadline_met": self.deadline_met,
            "coverage_realized": self.coverage_realized,
            "credit_delta": self.credit_delta,
            "slash_credit": self.slash_credit,
            "dispute_state": self.dispute_state,
        }


@dataclass
class SettlementReceipt:
    settlement_id: str
    epoch_id: str
    window_start_s: float
    window_end_s: float
    entries: list[SettlementEntry]
    credits_issued: float
    credits_slashed: float
    energy_unreconciled_j: float
    clearing_receipt_hash: str
    meter_reading_hashes: list[str]
    authority_state: str = AUTHORITY

    def to_dict(self) -> dict[str, Any]:
        body: dict[str, Any] = {
            "schema": "resonance.edge_market.settlement_receipt.v1",
            "settlement_id": self.settlement_id,
            "epoch_id": self.epoch_id,
            "window": {"start": iso(self.window_start_s), "end": iso(self.window_end_s)},
            "entries": [e.to_dict() for e in self.entries],
            "totals": {
                "credits_issued": self.credits_issued,
                "credits_slashed": self.credits_slashed,
                "energy_unreconciled_j": self.energy_unreconciled_j,
            },
            "audit": {
                "clearing_receipt_hash": self.clearing_receipt_hash,
                "meter_reading_hashes": self.meter_reading_hashes,
            },
            "authority_state": self.authority_state,
        }
        body["signature"] = placeholder_signature(body)
        return body


# ---------------------------------------------------------------------------
# Minimal JSON Schema subset validator (no third-party dependencies).
# Supports: type (including lists), required, properties, additionalProperties,
# items, const, enum, minimum, maximum, minLength.
# ---------------------------------------------------------------------------

def load_schema(name: str) -> dict[str, Any]:
    return json.loads((_SCHEMA_DIR / name).read_text())


def validate(instance: Any, schema: dict[str, Any], path: str = "$") -> list[str]:
    errors: list[str] = []
    expected = schema.get("type")
    if expected is not None:
        types = expected if isinstance(expected, list) else [expected]
        if not any(_is_type(instance, t) for t in types):
            errors.append(f"{path}: expected {types}, got {type(instance).__name__}")
            return errors
    if "const" in schema and instance != schema["const"]:
        errors.append(f"{path}: expected const {schema['const']!r}, got {instance!r}")
    if "enum" in schema and instance not in schema["enum"]:
        errors.append(f"{path}: {instance!r} not in enum {schema['enum']!r}")
    if isinstance(instance, dict):
        props = schema.get("properties", {})
        for key in schema.get("required", []):
            if key not in instance:
                errors.append(f"{path}: missing required property {key!r}")
        if schema.get("additionalProperties") is False:
            for key in instance:
                if key not in props:
                    errors.append(f"{path}: unexpected property {key!r}")
        for key, value in instance.items():
            if key in props:
                errors.extend(validate(value, props[key], f"{path}.{key}"))
    if isinstance(instance, list) and "items" in schema:
        for idx, item in enumerate(instance):
            errors.extend(validate(item, schema["items"], f"{path}[{idx}]"))
    if _is_type(instance, "number"):
        if "minimum" in schema and instance < schema["minimum"]:
            errors.append(f"{path}: {instance} < minimum {schema['minimum']}")
        if "maximum" in schema and instance > schema["maximum"]:
            errors.append(f"{path}: {instance} > maximum {schema['maximum']}")
    if _is_type(instance, "string") and "minLength" in schema:
        if len(instance) < schema["minLength"]:
            errors.append(f"{path}: string shorter than {schema['minLength']}")
    return errors


def _is_type(value: Any, name: str) -> bool:
    if name == "object":
        return isinstance(value, dict)
    if name == "array":
        return isinstance(value, list)
    if name == "string":
        return isinstance(value, str)
    if name == "number":
        return isinstance(value, (int, float)) and not isinstance(value, bool)
    if name == "integer":
        return isinstance(value, int) and not isinstance(value, bool)
    if name == "boolean":
        return isinstance(value, bool)
    if name == "null":
        return value is None
    return False
