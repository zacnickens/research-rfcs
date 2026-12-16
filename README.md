# Research RFCs & Architectural Specifications

Public, read-only corpus of architectural requests for comment (RFCs), proposed formalisms, executable reference-artifact audits, and pre-registered falsification protocols by **Zachary C. Nickens** (*Resonance Systems / Invariant Dynamics*).

> **Evidence Discipline:** Every document in this repository declares an explicit evidence stage (`E0` proposed formalism, `E1` single-implementation reference/conformance instrument, `E2` bounded internal empirical validation, `E3` independent replication), preserves recorded negative/failed gates, and pre-registers falsification criteria before stronger claims are made.

---

## Index of Published RFCs

| ID | Title | Stage | Pages | PDF / Source |
| :--- | :--- | :---: | :---: | :--- |
| **RFC-0001** | [Inter-Level Stochastic Mediation and Predictive Edge-Wake Swarms: An Architectural RFC for Decision-Conditioned Hierarchical Modeling](rfcs/0001-stochastic-mediation-edge-swarms/) | `E0` | 11 | [**Inline PDF**](https://zacnickens.github.io/research-rfcs/Inter_Level_Stochastic_Mediation_Edge_Swarms_Nickens_2026.pdf) · [**Release (`v0.2-rfc`)**](https://github.com/zacnickens/research-rfcs/releases/tag/v0.2-rfc) · [**LaTeX (`main.tex`)**](rfcs/0001-stochastic-mediation-edge-swarms/main.tex) |
| **RFC-0002** | [Model Interface Gateway: Designing a Governed Capability Boundary Across Heterogeneous Transports](rfcs/0002-model-interface-gateway/) | `E0 / E1` | 35 | [**Inline PDF**](https://zacnickens.github.io/research-rfcs/Model_Interface_Gateway_Governed_Capability_Boundary_Nickens_2026.pdf) · [**Release (`rfc-0002-v0.3`)**](https://github.com/zacnickens/research-rfcs/releases/tag/rfc-0002-v0.3) · [**LaTeX (`main.tex`)**](rfcs/0002-model-interface-gateway/main.tex) |
| **RFC-0003** | [Perceptual Shadows: Distortion of Local Navigational Guidance Under Limited Observability](rfcs/0003-perceptual-shadows/) | `E2` | 12 | [**Inline PDF**](https://zacnickens.github.io/research-rfcs/Perceptual_Shadows_Limited_Observability_Nickens_2026.pdf) · [**Release (`rfc-0003-v4.4`)**](https://github.com/zacnickens/research-rfcs/releases/tag/rfc-0003-v4.4) · [**LaTeX (`main.tex`)**](rfcs/0003-perceptual-shadows/main.tex) |

---

## RFC-0003 — Perceptual Shadows (`Public Preprint Draft v4.4`)

- **Core thesis (`Stage E2`):** Formalizes a discrete *observability mesh* $G_o(t)$, a frame-conditioned *Mutual Observability Field* $\mathrm{MOF}_F(t)$, and a *Structural Observability Algorithm* ($\mathrm{SOA}_{F,\Theta}$) measuring how partial telemetry projections ($F \to F'$) induce navigational turbulence and systematic misdirection toward high-degree downstream intermediaries.
- **Bounded empirical results & recorded negative controls:** Across a regenerated 64-trial synthetic service-mesh benchmark (16 stratified slices), the structural operator achieves unstratified MRR $M_{\mathrm{SO}} = 0.473$ vs. telemetry-only $M_{\mathrm{tel}} = 0.440$, beating random ($+0.423$), shuffled telemetry ($+0.154$), degree ($+0.136$), and shuffled anomaly ($+0.033$) controls—**while losing on average to time-permuted telemetry ($-0.099$) and the best single-channel baseline ($-0.106$), yielding a $1/64 = 0.015625$ strict all-controls gate** and exposing hub inflation ($R_{\mathrm{obs}} > 2.3$ on easy hubs vs. $24.4\%\text{--}48.7\%$ recovery on harder non-hub faults).
- **Falsification & promotion target:** Beating both time-permuted and best-single-channel baselines on held-out non-hub slices under preregistered multi-seed runs and preserving $R_{\mathrm{obs}} > 0$ on real partial-telemetry incident replays.

![RFC-0003 Figure 2: Stratified v4.4 Telemetry-Calibrated Recovery and Strict Gate](rfcs/0003-perceptual-shadows/assets/fig2_v44_recovery_and_strict_gate.png)

---

## RFC-0002 — Model Interface Gateway (`Paper Draft v0.3 · MIG Protocol v0.1`)

- **Core thesis (`Stage E0 / E1`):** Treats the *versioned capability descriptor*—rather than the endpoint, transport, or agent session—as the stable unit of governance across `HELLO`, `DISCOVER`, `INVOKE`, `PUBLISH`, `SUBSCRIBE`, `CANCEL`, and `HEARTBEAT`, projected onto HTTP, gRPC, and NATS alongside an opt-in partial MCP `2024-11-05` tool bridge.
- **Audited evidence & recorded negative gates:** Evaluates both the historical baseline (`17` tests; early public export at [`InvariantDynamics/model-interface-gateway-oss`](https://github.com/InvariantDynamics/model-interface-gateway-oss)) and the hardened transition commit `ce06de0a...` (`276` named Go `Test` functions passing ordinary and `-race` suites, **while recording two failed declared static-analysis gates in `Staticcheck`/`gosec`, a `protoc` 33.4 vs. 35.1 mismatch, and `conformance = not_evaluated`**).
- **Falsification target (`Stage E2`):** Differential observational equivalence $O_{I,b_1}(t) \equiv_P O_{I,b_2}(t)$ across HTTP, gRPC, and NATS under randomized fault injection plus independent non-Go implementation interoperability.

![RFC-0002 Figure 1: MIG Governed Capability Boundary](rfcs/0002-model-interface-gateway/assets/fig1_mig_capability_boundary.png)

---

## RFC-0001 — Inter-Level Stochastic Mediation & Predictive Edge-Wake Swarms (`Draft v2`)

- **Core thesis (`Stage E0`):** Replaces 1-step marginal inter-level handoffs with an epoch-pinned, four-role numerical mediation DAG (Grey-Box KAN-SDEs, multi-class XGBoost regime weights, MFKAN spatial surrogates, and online Adaptive Conformal Inference sentinels) plus a Split-Sentry Predictive Edge-Wake Protocol with cost-consistent ski-rental thresholds, sentry energy amortization, and an RTC dead-man's lease watchdog.
- **Pre-registered kill gates (`Stage E2`):** Reject the SML swarm (`K1`) unless it cuts mean cumulative decision cost by $\ge 5\%$ or $\text{CVaR}_{95}$ by $\ge 10\%$ ($p < 0.01$, $N=256$) over a standalone Grey-Box SDE; retire `S3` predictive waking (`K2`) unless net site energy (charging full sentry draw) improves by $\ge 20\%$.

![RFC-0001 Figure 1: Epoch-Pinned Four-Role SML DAG](rfcs/0001-stochastic-mediation-edge-swarms/assets/fig1_sml_dag.png)

---

## Reproducing PDFs from LaTeX Source

```bash
tectonic rfcs/0001-stochastic-mediation-edge-swarms/main.tex
tectonic rfcs/0002-model-interface-gateway/main.tex
tectonic rfcs/0003-perceptual-shadows/main.tex
```

## Read-Only Notice

This repository is published as a **read-only public research archive** (`Copyright © 2026 Zachary C. Nickens / Resonance Systems / Invariant Dynamics`). Public viewing, linking, and academic citation are permitted; see [NOTICE.md](NOTICE.md) for terms.
