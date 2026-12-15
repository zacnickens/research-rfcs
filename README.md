# Research RFCs & Architectural Specifications

Public, read-only corpus of architectural requests for comment (RFCs), proposed formalisms, and pre-registered falsification protocols by **Zachary C. Nickens** (*Resonance Systems / Invariant Dynamics*).

> **Evidence Discipline:** Every document in this repository declares an explicit evidence stage (`E0` proposed formalism, `E1` software conformance, `E2` bounded internal empirical validation, `E3` external replication) and pre-registers quantitative kill criteria before empirical claims are made.

---

## Index of RFCs

| ID | Title | Stage | PDF / Source |
| :--- | :--- | :---: | :--- |
| **RFC-0001** | [Inter-Level Stochastic Mediation and Predictive Edge-Wake Swarms: An Architectural RFC for Decision-Conditioned Hierarchical Modeling](rfcs/0001-stochastic-mediation-edge-swarms/) | `E0` (Proposed Formalism) | [**Read Inline PDF**](https://zacnickens.github.io/research-rfcs/Inter_Level_Stochastic_Mediation_Edge_Swarms_Nickens_2026.pdf) · [**Release PDF (`v0.2-rfc`)**](https://github.com/zacnickens/research-rfcs/releases/tag/v0.2-rfc) · [**LaTeX (`main.tex`)**](rfcs/0001-stochastic-mediation-edge-swarms/main.tex) |

---

## Featured: RFC-0001 — Inter-Level Stochastic Mediation & Predictive Edge-Wake Swarms (`Draft v2`)

### Executive TL;DR — Proposal, Not Proof (`Stage E0`)

- **What is proposed:**
  1. An epoch-pinned, four-role numerical mediation DAG (**Stochastic Mediation Layer, SML**) placed between modeling tiers (`L0/L1 -> L2 -> L3`) to preserve multi-step trajectory covariance and separate aleatoric diffusion, cross-family epistemic disagreement, and calibration health.
  2. A **Split-Sentry Predictive Wake Protocol** for edge `TaskOrder` swarms, pairing a cost-consistent ski-rental wake threshold with explicit sentry power amortization and a hardware RTC dead-man's lease watchdog.
- **What is NOT claimed:** This RFC reports **zero original empirical results, latency benchmarks, or validated energy savings**. Neither the four-role SML runtime nor the predictive sentry wake controller has been empirically evaluated yet.
- **What would kill this design (`Stage E2` pre-registered gates):**
  - **Kill Gate `K1` (Reject SML Swarm):** Retire the four-role SML middleware in favor of a standalone Grey-Box SDE + ACI (`B3`) unless `B4` achieves **$\ge 5.0\%$ relative reduction in mean cumulative decision cost** OR **$\ge 10.0\%$ relative reduction in $\text{CVaR}_{95}$** over `B3` across $N_{\text{ep}} = 256$ paired seeds (one-sided paired bootstrap, $\alpha = 0.01$, BH-adjusted) with $\le 15\,\text{ms}$ median single-node CPU epoch overhead.
  - **Kill Gate `K2` (Retire Deep-Sleep Predictive Waking):** Retire `S3` predictive waking in favor of always-warm idle worker pools unless net site-wide energy—explicitly charging marginal sentry draw $P_{\text{sentry}}^{\text{marg}} T$, false Knock-2 wakes, and RTC lease wakes—improves by **$\ge 20.0\%$** across $N_{\text{trace}} = 100$ 30-day Hawkes traces while keeping `deadline_ms` miss rates $\le \alpha_{\text{target}} + 0.02$.
- **Critique requested:** Multi-hop union-bound conformal $\alpha$-budgeting under closed-loop feedback, cross-family Wasserstein-1 quantile discrepancy ($D_{\text{cross}}$), and sentry power/failover economics.

### Architecture Overview

#### Figure 1 — Epoch-Pinned Four-Role Stochastic Mediation Layer (SML) DAG
![Figure 1: Epoch-Pinned Four-Role SML DAG](rfcs/0001-stochastic-mediation-edge-swarms/assets/fig1_sml_dag.png)

#### Figure 2 — Split-Sentry Predictive Edge-Wake Topology & RTC Fail-Open Watchdog
![Figure 2: Split-Sentry Predictive Edge-Wake Topology](rfcs/0001-stochastic-mediation-edge-swarms/assets/fig2_split_sentry_wake.png)

---

### Reproducing the PDF from LaTeX Source

```bash
cd rfcs/0001-stochastic-mediation-edge-swarms
tectonic main.tex
```

### Read-Only Notice

This repository is published as a **read-only public research archive** (`Copyright © 2026 Zachary C. Nickens / Resonance Systems / Invariant Dynamics`). Public viewing, linking, and academic citation are permitted; see [NOTICE.md](NOTICE.md) for terms.
