# RFC-0022: Edge Compute Micro-Markets

**Subtitle:** *Power, Latency, and Calibrated Accuracy as Traded Goods in Dispersed Neural Strata*

**Author:** Zachary C. Nickens (*Resonance Systems / Invariant Dynamics*)
**Date:** December 18, 2026
**Edition:** Draft v0.2 (README + typed schemas + compiled LaTeX edition + K3 harness)
**Series:** Series I — Systems, Runtime & Multi-Model Architecture
**Evidence Class:** `E0` (Proposed Formalism) / `E1` (`H1` conformance; `H2` partial) / `E2` (bounded reduced-protocol `K3` run, `[REDUCED PROTOCOL]`)

- **Repository PDF:** [main.pdf](main.pdf) (11 pages)
- **LaTeX Source:** [main.tex](main.tex)
- **Normative Schemas:** [schemas/](schemas/)
- **K3 Harness:** [k3/](k3/) (reference instrument; refinery-run adapter pinned; recorded runs under [k3/reports/](k3/reports/))

> **Numbering note:** RFC IDs 0001--0021 are assigned elsewhere in the corpus. This document takes the next free ID, RFC-0022.

---

## Executive TL;DR — Proposal and Bounded Harness Record (`Stage E0 / E1 / E2-reduced`)

> **What is proposed:** (1) A three-timescale allocation architecture in which a slow planning market clears reservations and standing energy prices, a millisecond execution path applies those prices locally, and a settlement layer audits delivered energy and realized calibration; (2) four typed wire contracts — `Bid.v1`, `ClearingReceipt.v1`, `MeterReading.v1`, `SettlementReceipt.v1` — every one stamped `authority_state = NO_AUTHORITY`; and (3) a pre-registered `K3` scaling gate that retires the market mechanism unless cost per completed `TaskOrder` dominates the static baseline at every scoreable node count at fixed deadline-miss bounds.
>
> **What is NOT claimed:** No money, token, or blockchain is specified. No production deployment, latency benchmark, or validated energy saving is reported. The market allocates *where and when* computation occurs; it never allocates authority to actuate. The RFC's full 30-day pre-registration has **not** been executed: `H3` under the full protocol remains `NOT_EVALUATED`.
>
> **What was recorded (reduced protocol, `E2` bounded):** A protocol-locked 100-trace grid on one pump-demo run records `K3-PASS [REDUCED PROTOCOL]` with `Δ(64) = +0.786`, `LCB99 = +0.754`, pointwise dominance at every scoreable `N`, zero invariant violations, and `0.43 ms` median clearing. This is a harness record, not the RFC's pre-registration; it must always be quoted with the qualifier. See [k3/reports/locked-2026-12-16/](k3/reports/locked-2026-12-16/).
>
> **What would kill this design (`Stage E2`):** `K3` (Section 6) retires the auction unless, at `N = 64` managed nodes, it reduces normalized cost per completed `TaskOrder` by `≥ 10%` relative to static `θ_wake` thresholds at equal deadline-miss bounds, with median clearing overhead `≤ 15 ms` per planning epoch and zero invariant violations. `Δ(N) > 0` must hold at every scoreable node count (pointwise dominance); monotonicity is reported as a diagnostic, not a gate.
>
> **Critique requested:** Mechanism design under endogenous Hawkes arrivals; meter attestation and settlement trust; thermal-debt accounting; safety ring-fencing; multi-attribute procurement over `semantic_loss` and coverage claims; pseudo-replicate statistics at a single-trace testbed.

---

## Abstract

RFC-0001 prices edge wake decisions with a single energy shadow price `λ_E(B_t)` and asks whether an always-on sentry can amortize itself against worker sleep savings. That formulation is a one-agent economy: a planner knows the price. When many heterogeneous nodes, several owners, and a shared power or thermal envelope exist, `λ_E` must be *discovered* rather than declared, and the natural mechanism is a market. This RFC specifies a market over the intermediate goods of the Neural Stratum and Stochastic Mediation Layer (SML) production DAG: a conformal tube for an epoch, a regime simplex, a quantile surface, calibration health, wake latency, thermal headroom, and data locality. It separates a **price system** (a Lagrangian optimizer inside one operator, safe to build now) from a **market economy** (distinct property owners, defection, settlement, and enforcement, which is a separate socio-technical layer). It defines a three-timescale architecture, a clearing program whose single-node special case reduces exactly to RFC-0001's Knock-2 wake rule, a set of governance invariants anchored on `NO_AUTHORITY`, and a pre-registered `K3` simulation gate. The market is treated as a scaling hypothesis, not a scaling guarantee: dispersion improves matching and statistical multiplexing, but adds clearing latency, metering trust, and power coupling, and the net sign is an empirical question with an explicit kill criterion.

---

## 1. Introduction and Problem Framing

### 1.1 Relation to RFC-0001 and RFC-0004

RFC-0001 (Inter-Level Stochastic Mediation and Predictive Edge-Wake Swarms) already contains the seed of this document. Its Knock-2 wake rule compares expected late-start cost against cost-converted wake-plus-wait energy using an energy shadow price `λ_E(B_t)`; its sentry-amortization inequality is a one-agent micro-economy; and its `TaskOrder` / `WakeIntent.v1` / JetStream machinery is a dispatch substrate with authenticated participants. RFC-0004 (Neural Strata as Observer-Bounded Control Media) models a *Neural Stratum* as a sparse population of local control fibers coupled through typed, decaying, provenance-visible field channels, with transient zero-authority *Flights*. Together they define a stratified production system with typed intermediate outputs and a power-constrained execution substrate.

This RFC asks the next question: **if the strata are dispersed across many edge nodes, what allocates energy and compute among them?** The answer proposed here is a price system over the DAG's intermediate goods, with an optional settlement layer when ownership is distinct.

### 1.2 The Cut: Price System vs. Market Economy

Two things are routinely conflated:

1. **Price system as distributed optimizer.** Inside a single operator, prices are Lagrange multipliers. Bidding is a decomposition technique for an assignment problem with a shared power budget. Nobody can defect, so no property rights, money, or settlement are required.
2. **Market economy as an institution.** Once resources are owned by distinct parties who can withhold them, the system needs metering, settlement, dispute resolution, bonds, slashing, and identity. Most of the engineering difficulty moves from control theory into trust and law.

This RFC specifies the first, prepares the second, and refuses to pretend they are the same mechanism. Every claim below is scoped accordingly.

### 1.3 Thesis: Trade Intermediate Goods, Not Just Joules

The Neural Stratum is a production chain. `L0` emits correlated paths and regime context, `L1` emits multi-horizon quantiles, the ACI sentinel emits calibration health and cross-family disagreement, and the arbiter consumes value-of-information. The economically meaningful unit is therefore not a watt-hour in isolation but a **typed deliverable**: *a conformal tube for the next epoch, at this accuracy, by this deadline, from this node*. `MIG` capability descriptors already declare `semantic_loss`; that becomes the quality attribute of a bid. The arbiter already decides whether expensive upper-tier computation is worth buying (VoI escalation); the market makes that decision explicit and auditable.

### 1.4 Non-Goals

- No cryptocurrency, token, or on-chain settlement in any stage of this RFC.
- No transfer of actuation authority. `NO_AUTHORITY` is preserved end to end.
- No claim that dispersion creates increasing returns. That is `H3`, tested by `K3`.
- No real-money market. Stage B uses internal credits; Stage C is out of scope.
- No modification to the safety-critical sentinel path, which is ring-fenced outside the auction (Invariant `I5`).

---

## 2. Terminology

| Term | Definition |
| :--- | :--- |
| **Epoch** | The atomic planning interval of the market. Must satisfy `epoch ≥ T_BE` (Invariant `I8`), where `T_BE` is the physical break-even dwell time from RFC-0001. |
| **Node** | A compute participant with a power state (`S3`/`IDLE`/`COMMIT`), a meter, and a capability descriptor. |
| **TaskOrder** | A signed unit of work with `deadline_ms`, input pointers, and an accuracy/coverage requirement (RFC-0001). |
| **Flight** | A transient, zero-authority unit of control computation in a Neural Stratum (RFC-0004). |
| **Ask (`a_i`)** | A node's supply bid: the marginal cost of serving a task, itemized into wake energy, idle-wait energy, thermal debt, data transfer, and a CVaR premium. |
| **Bid (`b_j`)** | A buyer's valuation of a task: late cost times deadline-feasibility probability, or a VoI-derived bound. |
| **Clearing price (`p*`)** | The dual variable of the binding site power (or thermal) constraint for an epoch. |
| **Reservation** | A cleared right to wake and compute within an epoch. Distinct from a `TaskOrder`, which is the work itself. |
| **Meter attestation** | Evidence that a `MeterReading.v1` came from a trusted measurement path rather than a self-reported number. |
| **Conformal settlement** | Paying against realized coverage rather than claimed coverage, using the ACI sentinel as an ex-post scoring oracle. |

---

## 3. Market Architecture

### 3.1 Three Timescales

A `deadline_ms` of `50–250 ms` cannot afford a double auction with bid collection. The architecture therefore mirrors real power markets: slow markets set prices, fast local controllers act on them.

| Layer | Cadence | Clears | Authority |
| :--- | :--- | :--- | :--- |
| **Planning market** | seconds–minutes | reservations, standing `λ_E`, per-node `θ_wake`, thermal budget | Sentry / Homestation broker, audited, credit-capped |
| **Execution** | milliseconds | wake + compute against a cleared reservation | Local node, `deadline_ms`-gated |
| **Settlement** | minutes–hours | delivered energy, deadline met/missed, realized coverage, slashing | Signed receipts on JetStream; no actuation |

The planning market never sits in the critical control path. A node that loses contact with the broker falls back to its locally cached `θ_wake` and RTC lease behavior from RFC-0001.

### 3.2 Traded Goods and Bid Attributes

Each bid is multi-attribute. Minimally:

- **Energy** (`J`): wake transition, idle wait, sustained compute.
- **Thermal headroom** (`J` over a window): sustained inference raises temperature and consumes device life; thermal debt must appear in the ask.
- **Wake latency** (`τ_wake,i`, ms) and compute latency (`c_i`, p50/p95).
- **Calibrated accuracy**: claimed `semantic_loss` bound and claimed coverage, both scored ex post.
- **Data locality**: transfer bytes and staleness; data gravity frequently dominates the energy term.
- **Deadline flexibility**: whether the node can commit to the `TaskOrder` deadline with a declared margin.

### 3.3 Clearing Program

For epoch `t`, nodes `i` and tasks `j`, with allocation variables `x_ij ∈ {0,1}`:

```
maximize   Σ_i Σ_j x_ij (b_j − a_i)

subject to Σ_j x_ij ≤ 1                        (node serves at most one task)
           Σ_i x_ij ≤ 1                        (task served at most once)
           Σ_i Σ_j x_ij E_i ≤ P̄ · Δt           (site power budget)
           Σ_i Σ_j x_ij H_i ≤ H̄ · Δt           (thermal budget over window)
           τ_wake,i + c_i ≤ deadline_j         (temporal feasibility)
           x_ij = 0 for safety-reserved i       (Invariant I5)
```

Let `p* ≥ 0` be the dual of the power constraint and `h* ≥ 0` the dual of the thermal constraint. In the single-node, single-task case, the program reduces to RFC-0001's Knock-2 rule: wake iff

```
p · C_late,i  >  λ_E(B_t) · ( E_wake,i + (P_idle,i − P_sleep,i) · E[W_i] ) + h* · H_i
```

A market that does not reduce to the paper's own wake rule is a different system, not an extension. This reduction is the consistency requirement for `H1` (Section 6.1).

### 3.4 Price Formation

- `λ_E` is the dual of the power budget, not an exogenous constant. When the breaker or thermal envelope binds, `p*` rises and only high-VoI tasks clear.
- Battery state of charge makes the price state-dependent: high SoC or on-site renewable surplus lowers `λ_E` and permits speculative pre-warming; scarcity raises it.
- Negative prices are permitted during curtailment: nodes may be paid in credits to pre-compute or pre-stage model artifacts.
- Prices carry a TTL and a confidence interval. A stale price is worse than a conservative fixed threshold, and must degrade to one.

### 3.5 Settlement, Reputation, and Conformal Settlement

`SettlementReceipt.v1` reconciles cleared reservations against `MeterReading.v1` evidence and realized outcomes. Two design choices matter:

1. **Coverage is scored, not trusted.** The ACI sentinel already measures realized miscoverage. A bid that claims `1 − α` coverage and delivers less is slashed against its bond. This makes reputation empirical rather than social: `coverage_realized` is part of the receipt.
2. **Bonds, not identity, carry risk.** A node that underbids and then misses its deadline forfeits a bond. Multiplicative trust decay (RFC-0001) handles the residual reputation state.

No monetary unit is required for either mechanism. Credits are sufficient for Stage B.

---

## 4. Invariants and Authority Boundary

Every implementation must preserve the following. Invariant violation is an automatic `K3` failure regardless of performance.

- **`I1` Conservation.** Allocated energy across reservations never exceeds the site power budget; settled energy never exceeds metered energy plus declared uncertainty.
- **`I2` No double-spend.** A reservation and its settlement cannot both spend the same joule; allocation is idempotent under replay.
- **`I3` Feasibility monotonicity.** No bid can cause a node to accept a task whose `τ_wake + c_i` exceeds `deadline_j`, nor to exceed its thermal envelope.
- **`I4` `NO_AUTHORITY`.** Every market artifact (`Bid.v1`, `ClearingReceipt.v1`, `MeterReading.v1`, `SettlementReceipt.v1`) carries an immutable `authority_state = NO_AUTHORITY`. The market decides *where* a `BeliefEnvelope.v1` is computed, never whether an action executes. Actuation remains behind `TypedWorld`.
- **`I5` Safety ring-fencing.** Sentinel work for active alarms, dead-man lease verification, and `NO_AUTHORITY` stamping is reserved outside the auction and is not price-elastic. A market may never starve a safety function.
- **`I6` Meter attestation.** Settlement against unattested meters is permitted only at coarse granularity with explicit uncertainty; fine-grained settlement requires an attested path.
- **`I7` Bounded broker credit.** The sentry/broker has a hard spending cap and per-issuer credit limits; a compromised broker cannot drain a battery fleet.
- **`I8` Hysteresis floor.** `epoch ≥ T_BE`; the market may not undo RFC-0001's sleep hysteresis.
- **`I9` Replay resistance.** Bids and receipts carry monotonic nonces and short TTLs; expired bids do not clear.

---

## 5. Failure Modes and Threat Model

| Failure | Mechanism | Containment | Test |
| :--- | :--- | :--- | :--- |
| Metering theft | Self-reported energy; BMC counters ±10–20% | `I6` attestation classes; coarse settlement without attestation | Inject under-reading meter; check settlement delta |
| Chattering | Clearing epoch shorter than `T_BE`; oscillation across `θ_sleep` | `I8`; clearing on hysteresis band | Trace wake-count vs. static baseline |
| Endogenous herding | Hawkes burst raises all arrival probabilities; all nodes wake; price spikes; tail missed | Reservation caps; ACI under feedback; correlated-arrival stress | Synthetic burst traces with price feedback |
| Underbid-then-default | Cheap talk bids | Bonds, slashing, trust decay | Red-team epoch with defaulting node |
| Price manipulation / sybil | Fake supply or demand to move `p*` | Per-issuer credit limits; identity cost; audit receipts | Adversarial bidder in simulation |
| Battery-drain DoS | Forced high-price wakes | `I7`; Ed25519 + token bucket + issuer credit | Authenticated drain attempt |
| Safety erosion | Price pressure starves sentinel work | `I5` hard reservation | Force price to `∞`; verify sentinel completes |
| Market removes hysteresis | Optimizer sleeps/wakes at the boundary | `I8`; price smoothing | Compare wake energy to static policy |

The two failure modes most likely to survive naive review are **endogenous herding** and **metering theft**. Both are structural, not implementation bugs.

---

## 6. Scaling Hypothesis `H3` and Pre-Registered `K3`

### 6.1 Hypotheses

**`H1` (Wake-Rule Reduction; `E1` conformance).** With one node, one task, and identical price inputs, the clearing program returns the same wake/no-wake decision as RFC-0001's Knock-2 rule within `1e-9` relative tolerance on `p* · C_late`. This is a cheap unit-level conformance test and is a precondition for any higher claim.

**`H2` (Invariant Preservation).** Under adversarial bid injection (underbidding, sybil supply, stale prices, forged meters, replay), invariants `I1–I9` hold across all traces. A single violation is fatal regardless of performance.

**`H3` (Market Scaling Dominance).** For a fixed deadline-miss bound, an auction-cleared allocation of edge compute achieves lower normalized cost per completed `TaskOrder` than static `θ_wake` thresholds, with positive improvement at every scoreable node count over `N ∈ {1, 4, 16, 64, 256}` (pointwise dominance; monotonicity is a diagnostic).

`H3` is plausible because aggregate demand variance grows roughly as `√N` against capacity growing as `N` (statistical multiplexing), and because heterogeneous latency/accuracy profiles improve assignment quality. It is not guaranteed: clearing cost is `O(N·M)` per epoch, and shared breaker and thermal coupling create diseconomies.

### 6.2 Pre-Registration

- **Testbed:** the deterministic `refinery-simulation` pump-train from RFC-0001, extended with synthetic 30-day Hawkes `TaskOrder` traces parameterized from measured Jetson Orin / Raspberry Pi power profiles.
- **Factors:** `N ∈ {1, 4, 16, 64, 256}`; allocator `∈ {static θ (control), auction, random-feasible (negative control), oracle (upper bound)}`; `N_trace = 100` traces per cell; paired seeds.
- **Primary endpoint:** normalized cost per completed `TaskOrder` (RFC-0001 switchover-cost units), with deadline-miss rate held `≤ α_target + 0.02`.
- **Secondary endpoints:** net site energy (`J`), `CVaR_95` of deadline miss, clearing latency p50/p95, price volatility, battery SoC range, wake-count.
- **Statistics:** one-sided paired bootstrap at `α = 0.01`, Benjamini–Hochberg across secondary endpoints.
- **Negative controls:** random feasible allocation must not beat static `θ`; oracle must beat both. A market that fails the oracle gap test is measuring its own overhead, not allocation quality.

### 6.3 Kill Criterion `K3`

> **Retire the auction mechanism** unless, at `N = 64`, it achieves `≥ 10%` relative reduction in cost per completed `TaskOrder` over static `θ_wake` at equal deadline-miss bounds, with median clearing overhead `≤ 15 ms` per planning epoch and zero invariant violations. Retire it also if the improvement is not positive at every scoreable node count, or if any `I1–I9` violation occurs in any trace. Monotonicity is recorded as a diagnostic.

`K3` is deliberately triply-capped: performance, overhead, and structural safety. A market that wins on energy while violating `I5` is rejected, not promoted.

### 6.4 What Is Not Tested Here

Adversarial settlement, multi-tenant credits, and grid-service revenue belong to Stage B/C and require their own gates (`K4+`). This RFC pre-registers only the scaling question that justifies further work.

---

## 7. Staged Path

**Stage A — Price system (single operator, one site, no money).** Auction vs. static thresholds in simulation. Credentials: none beyond existing sentry auth. Promotion requires `K3` pass. Deliverables: clearing receipts, K3 report, reproducible seeds.

**Stage B — Multi-tenant site with credits.** Bonds, slashing, meter attestation classes, per-issuer credit limits, red-team drain exercises. Promotion requires adversarial review and a separate kill gate for settlement loss.

**Stage C — Federated settlement and grid services.** Cross-owner settlement, legal/regulatory scope, demand flexibility revenue. Explicitly a separate RFC: the technical market is not the hard part once property is involved.

---

## 8. Open Questions / Critique Requested

1. **Mechanism design under endogenous arrivals.** Hawkes arrivals are self-exciting and the market's own wake decisions change contention. Does the ACI exchangeability argument survive clearing feedback, and what is the correct sentinel score under it?
2. **Meter attestation.** What is the cheapest trusted path for joules at an edge node, and what settlement granularity is defensible without it?
3. **Thermal debt.** Is `h* · H_i` adequately modeled as a second budget, or does device-life consumption require a state variable with its own dynamics?
4. **Safety ring-fencing.** Is a static reservation set sufficient, or must the reserved capacity itself adapt to alarm state?
5. **Multi-attribute procurement.** Scoring claimed `semantic_loss` and coverage ex post is straightforward; making truthful revelation dominant ex ante is not.
6. **Market power.** At small `N`, one node may be pivotal. Does that require caps, or does the sentry's ownership of the budget make the question moot in Stage A?

---

## 9. Typed Interfaces

Normative JSON Schemas live in [`schemas/`](schemas/). Summary shapes:

```ts
type AuthorityState = "NO_AUTHORITY";

interface BidV1 {
  schema: "resonance.edge_market.bid.v1";
  bid_id: string; epoch_id: string; node_id: string;
  task_order_id?: string;                    // absent for standing bids
  kind: "supply" | "demand";
  price: { unit: "credit_per_j" | "credit_per_task"; value: number };
  cost_breakdown: {
    wake_energy_j: number; idle_wait_energy_j: number;
    thermal_debt_j: number; data_transfer_j: number; cvar_premium_j: number;
  };
  attributes: {
    tau_wake_ms: number; compute_ms_p50: number; compute_ms_p95: number;
    semantic_loss_bound: number; coverage_claim: number;
  };
  bond_ref?: string;
  issued_at: string; expires_at: string; nonce: string;
  signature: { alg: "Ed25519"; key_id: string; sig: string };
  authority_state: AuthorityState;
}

interface ClearingReceiptV1 {
  schema: "resonance.edge_market.clearing_receipt.v1";
  clearing_id: string; epoch_id: string;
  rule: "second_price" | "vickrey_clarke_groves" | "ascending_clock";
  accepted: Array<{
    bid_id: string; node_id: string; task_order_id: string;
    allocated_energy_j: number; clearing_price: number; reservation_id: string;
  }>;
  rejected: Array<{ bid_id: string; reason: string }>;
  prices: {
    energy_shadow_price_per_j: number; thermal_shadow_price_per_j: number;
    power_cap_w: number; price_ttl_ms: number;
  };
  conservation: { allocated_energy_j: number; budget_energy_j: number; residual_j: number };
  validity: { power_cap_ok: boolean; deadline_feasible: boolean; hysteresis_ok: boolean };
  issued_at: string;
  signature: { alg: "Ed25519"; key_id: string; sig: string };
  authority_state: AuthorityState;
}

interface MeterReadingV1 {
  schema: "resonance.edge_market.meter_reading.v1";
  reading_id: string; node_id: string; epoch_id: string;
  window: { start: string; end: string };
  energy_j: number; uncertainty_j: number;
  source: "bmc" | "ina219" | "tpm_attested" | "smart_pdu";
  accuracy_class: "unattested" | "attested" | "reconciled";
  nonce: string;
  signature: { alg: "Ed25519"; key_id: string; sig: string };
  authority_state: AuthorityState;
}

interface SettlementReceiptV1 {
  schema: "resonance.edge_market.settlement_receipt.v1";
  settlement_id: string; epoch_id: string;
  window: { start: string; end: string };
  entries: Array<{
    node_id: string; task_order_id: string; clearing_id: string; meter_reading_id: string;
    energy_delivered_j: number; energy_billed_j: number;
    deadline_met: boolean; coverage_realized: number | null;
    credit_delta: number; slash_credit: number;
    dispute_state: "none" | "open" | "resolved";
  }>;
  totals: { credits_issued: number; credits_slashed: number; energy_unreconciled_j: number };
  audit: { clearing_receipt_hash: string; meter_reading_hashes: string[] };
  signature: { alg: "Ed25519"; key_id: string; sig: string };
  authority_state: AuthorityState;
}
```

---

## 10. Reference Instrument

[`k3/`](k3/) implements the clearing program, the static/random/oracle controls, Hawkes workload traces, the `I1–I9` invariant checks, the four wire artifacts with a dependency-free JSON Schema validator, and the `K3` decision function. It discharges `H1` by conformance test (360 parameter points) and partially exercises `H2` with positive/negative fixtures.

A pinned, non-vendoring `RefineryRunSource` adapter consumes only operational `Observation.v1` records from a refinery pump-demo run directory (`observations.jsonl`); provenance is recorded in [`k3/refinery_pin.json`](k3/refinery_pin.json), `refinery_sim` is never imported, and no source is copied.

A `K3` verdict is gated on an explicit `--protocol-lock` that freezes source, node grid, trace count, horizon, epoch, power cap, seed, and protocol class. Without one, the harness reports `EXPLORATORY`. See [k3/README.md](k3/README.md).

### 10.1 Recorded runs

- **v2 ablation** ([`k3/reports/v2-ablation-2026-12-16/`](k3/reports/v2-ablation-2026-12-16/)): queue shadow price, service-count subsidy, urgency shaping, load-gated forward holds and reliability floor, count-first clearing, and a late-cost-weighted miss bound. It records `Δ > 0` at every scoreable node count and the protocol amendment replacing monotonicity with pointwise dominance.
- **Locked reduced-protocol run** ([`k3/reports/locked-2026-12-16/`](k3/reports/locked-2026-12-16/)): verdict `K3-PASS [REDUCED PROTOCOL]` with `Δ(64) = +0.786`, `LCB99 = +0.754`, oracle gap `+0.189`, random not beating the market, weighted miss bound met, `0.43 ms` median clearing, and zero `I1–I9` violations. Lock SHA-256 `06d062e6…3234fa`.

The reduced run uses 100 attribute-jittered traces from a single deterministic pump-demo run (1,364 observations at revision `68d4fed`), a 2400 s horizon, and synthetic node power profiles. The traces are pseudo-replicates rather than independent arrival processes, so the confidence bound is optimistic relative to the full pre-registration. `K3` under the RFC's 30-day protocol remains unevaluated.

---

## 11. References (Provisional)

References inherited from RFC-0001 are not repeated here. Provisional additions:

```bibtex
@book{schweppe1988spot,
  title     = {Spot Pricing of Electricity},
  author    = {Schweppe, Fred C. and Caramanis, Michael C. and Tabors, Richard D. and Bohn, Roger E.},
  year      = {1988},
  publisher = {Kluwer Academic Publishers}
}

@article{vickrey1961counterspeculation,
  title   = {Counterspeculation, Auctions, and Competitive Sealed Tenders},
  author  = {Vickrey, William},
  journal = {The Journal of Finance},
  volume  = {16},
  number  = {1},
  pages   = {8--37},
  year    = {1961}
}

@article{myerson1981optimal,
  title   = {Optimal Auction Design},
  author  = {Myerson, Roger B.},
  journal = {Mathematics of Operations Research},
  volume  = {6},
  number  = {1},
  pages   = {58--73},
  year    = {1981}
}

@book{nisan2007algorithmic,
  title     = {Algorithmic Game Theory},
  editor    = {Nisan, Noam and Roughgarden, Tim and Tardos, {\'E}va and Vazirani, Vijay V.},
  year      = {2007},
  publisher = {Cambridge University Press}
}
```

---

## Citation (BibTeX)

```bibtex
@techreport{nickens2026edge_market_rfc0022,
  title       = {Edge Compute Micro-Markets: Power, Latency, and Calibrated Accuracy as Traded Goods in Dispersed Neural Strata},
  author      = {Nickens, Zachary C.},
  institution = {Resonance Systems / Invariant Dynamics},
  number      = {RFC-0022 (Draft v0.2, Evidence Class E0/E1/E2-reduced)},
  year        = {2026},
  month       = dec,
  url         = {https://github.com/zacnickens/research-rfcs/tree/main/rfcs/0022-edge-compute-micro-markets}
}
```
