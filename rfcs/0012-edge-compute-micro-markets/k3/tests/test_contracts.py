"""Typed wire contracts validate against the normative JSON Schemas."""

from edge_market.clearing import clear
from edge_market.contracts import (
    MeterReading, SettlementEntry, SettlementReceipt, load_schema, validate,
)
from tests.factories import demand, node, supply, task


def test_bid_schema_positive_and_negative():
    schema = load_schema("bid.v1.schema.json")
    artifact = supply("n0").to_dict()
    assert validate(artifact, schema) == []

    bad_authority = {**artifact, "authority_state": "AUTHORITY"}
    assert validate(bad_authority, schema)

    missing = dict(artifact)
    del missing["nonce"]
    assert validate(missing, schema)

    unknown = {**artifact, "unexpected_field": 1}
    assert validate(unknown, schema)


def test_clearing_receipt_schema():
    receipt = clear(
        epoch_id="e0",
        supply=[supply("n0")],
        demand=[demand("t0", value=100.0)],
        nodes={"n0": node("n0")},
        tasks={"t0": task("t0")},
        power_budget_j=1e9, thermal_budget_j=1e9,
        power_cap_w=100.0, lambda_e=0.01, now_s=0.0,
    )
    artifact = receipt.to_dict()
    assert artifact["authority_state"] == "NO_AUTHORITY"
    assert validate(artifact, load_schema("clearing_receipt.v1.schema.json")) == []


def test_meter_reading_schema():
    reading = MeterReading(
        reading_id="rd-1", node_id="n0", epoch_id="e0",
        window_start_s=0.0, window_end_s=60.0,
        energy_j=123.0, uncertainty_j=5.0,
        source="bmc", accuracy_class="unattested",
        nonce="nonce-meter-000001",
    )
    artifact = reading.to_dict()
    assert validate(artifact, load_schema("meter_reading.v1.schema.json")) == []
    assert validate({**artifact, "source": "crystal-ball"},
                    load_schema("meter_reading.v1.schema.json"))


def test_settlement_receipt_schema():
    entry = SettlementEntry(
        node_id="n0", task_order_id="t0", clearing_id="clr-1",
        meter_reading_id="rd-1", energy_delivered_j=100.0, energy_billed_j=100.0,
        deadline_met=True, coverage_realized=0.9, credit_delta=10.0, slash_credit=0.0,
    )
    receipt = SettlementReceipt(
        settlement_id="st-1", epoch_id="e0", window_start_s=0.0, window_end_s=60.0,
        entries=[entry], credits_issued=10.0, credits_slashed=0.0,
        energy_unreconciled_j=0.0, clearing_receipt_hash="abc",
        meter_reading_hashes=["def"],
    )
    artifact = receipt.to_dict()
    assert artifact["authority_state"] == "NO_AUTHORITY"
    assert validate(artifact, load_schema("settlement_receipt.v1.schema.json")) == []

    bad = {**artifact, "entries": [{**entry.to_dict(), "dispute_state": "escalated"}]}
    assert validate(bad, load_schema("settlement_receipt.v1.schema.json"))
