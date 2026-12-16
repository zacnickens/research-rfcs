# RFC-0002: Model Interface Gateway — Designing a Governed Capability Boundary Across Heterogeneous Transports

**Author:** Zachary C. Nickens (*Resonance Systems / Invariant Dynamics*)  
**Edition:** Paper Draft v0.3 (RFC Edition) · MIG Protocol v0.1 (35 pages, 27 references)  
**Evidence Class:** `E0` (Protocol Proposal) / `E1` (Experimental Reference Runtime; `conformance = not_evaluated`)

- **Browser-Viewable PDF (GitHub Pages):** [Model_Interface_Gateway_Governed_Capability_Boundary_Nickens_2026.pdf](https://zacnickens.github.io/research-rfcs/Model_Interface_Gateway_Governed_Capability_Boundary_Nickens_2026.pdf)
- **Release Asset (`rfc-0002-v0.3`):** [GitHub Release `rfc-0002-v0.3`](https://github.com/zacnickens/research-rfcs/releases/tag/rfc-0002-v0.3)
- **Repository PDF File:** [Model_Interface_Gateway_Governed_Capability_Boundary_Nickens_2026.pdf](Model_Interface_Gateway_Governed_Capability_Boundary_Nickens_2026.pdf)
- **LaTeX Source:** [main.tex](main.tex)
- **Early Public Baseline Code Snapshot:** [InvariantDynamics/model-interface-gateway-oss](https://github.com/InvariantDynamics/model-interface-gateway-oss)

---

## Executive TL;DR — Proposal & Reference Instrument, Not Certified Standard (`Stage E0/E1`)

- **What is proposed (`E0`) & observed (`E1`):** MIG v0.1 treats the *versioned capability descriptor*—rather than the endpoint, server form factor, transport, or agent conversation—as the stable unit of operational governance across seven operations (`HELLO`, `DISCOVER`, `INVOKE`, `PUBLISH`, `SUBSCRIBE`, `CANCEL`, `HEARTBEAT`) projected onto HTTP, gRPC, and NATS. In reviewed transition commit `ce06de0a...` (22 Jul 2026), 276 named Go `Test` functions pass across ordinary and `-race` suites alongside OpenAPI, license, release-boundary, and `govulncheck` checks.
- **Recorded negative gates & artifact lineage:** Declared static-analysis CI gates **fail** on `ce06de0a...` (`Staticcheck`: 1 unused helper; `gosec`: 2 `G705` response-write findings); local `protoc` (35.1 vs. pinned 33.4) prevented generated-code drift verification; runtime conformance is explicitly reported as `not_evaluated`. The public early baseline repository (`InvariantDynamics/model-interface-gateway-oss`, initial export `a71af859ae9b`, HEAD `265cf0212421`) reflects the February 2026 17-test snapshot rather than the July 2026 hardened transition tree.
- **What is NOT claimed:** No cross-binding semantic equivalence under faults, no durable cross-instance idempotency or JetStream recovery, no production TLS/OIDC/mTLS hardening, no latency superiority, and zero independent second implementations.
- **What would falsify/kill the protocol claim (`Stage E2`):** Failure to preserve normalized observations $O_{I,b_1}(t) \equiv_P O_{I,b_2}(t)$ (Eq. 1) across HTTP, gRPC, and NATS under randomized fault injection, failure to reduce duplicated control/error/policy definitions relative to native bindings in a controlled complexity study, or inability of an independent non-Go implementation to interoperate from the RFC and schemas alone.

---

## Architecture & Differential Equivalence Figures

### Figure 1 — The MIG v0.1 Governed Capability Boundary
![Figure 1: MIG Governed Capability Boundary](assets/fig1_mig_capability_boundary.png)

### Figure 2 — Stage E2 Differential Observational-Equivalence Pipeline (Eq. 1)
![Figure 2: Differential Observational-Equivalence Pipeline](assets/fig2_differential_equivalence.png)

---

## Citation (BibTeX)

```bibtex
@techreport{nickens2026mig_rfc0002,
  title       = {Model Interface Gateway: Designing a Governed Capability Boundary Across Heterogeneous Transports},
  author      = {Nickens, Zachary C.},
  institution = {Resonance Systems / Invariant Dynamics},
  number      = {RFC-0002 (Paper Draft v0.3, MIG Protocol v0.1, Evidence Class E0/E1)},
  year        = {2026},
  month       = jul,
  url         = {https://github.com/zacnickens/research-rfcs/tree/main/rfcs/0002-model-interface-gateway}
}
```
