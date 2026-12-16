# RFC-0003: Perceptual Shadows — Distortion of Local Navigational Guidance Under Limited Observability

**Author:** Zachary C. Nickens (*Resonance Systems / Invariant Dynamics*)  
**Edition:** Public Preprint Draft v4.4 (RFC Edition) · 12 pages, 43 references  
**Evidence Class:** `E2` (Bounded Synthetic Benchmark; Mixed / Negative Hard-Control Results)

- **Browser-Viewable PDF (GitHub Pages):** [Perceptual_Shadows_Limited_Observability_Nickens_2026.pdf](https://zacnickens.github.io/research-rfcs/Perceptual_Shadows_Limited_Observability_Nickens_2026.pdf)
- **Interactive Corpus Viewer:** [https://zacnickens.github.io/research-rfcs/#rfc0003](https://zacnickens.github.io/research-rfcs/#rfc0003)
- **Release Asset (`rfc-0003-v4.4`):** [GitHub Release `rfc-0003-v4.4`](https://github.com/zacnickens/research-rfcs/releases/tag/rfc-0003-v4.4)
- **Repository PDF File:** [Perceptual_Shadows_Limited_Observability_Nickens_2026.pdf](Perceptual_Shadows_Limited_Observability_Nickens_2026.pdf)
- **LaTeX Source:** [main.tex](main.tex)

---

## Executive TL;DR — Bounded Synthetic Detectability & Limiting Controls (`Stage E2`)

- **What is formalized & tested:** We formalize a discrete *observability mesh* $G_o(t) = (V, E(t), W(t), X(t))$, a frame-conditioned *Mutual Observability Field* $\mathrm{MOF}_F(t)$, and a *Structural Observability Algorithm* ($\mathrm{SOA}_{F,\Theta}$) measuring root-cause localization when a richer observation frame $F$ is projected onto a restricted frame $F'$. In a regenerated 64-trial synthetic service-mesh benchmark across 16 configuration slices (`v4.4`), the structural operator achieves unstratified mean reciprocal rank $M_{\mathrm{SO}} = 0.473$ vs. telemetry-only $M_{\mathrm{tel}} = 0.440$, with positive average MRR lift over random ($+0.423$), shuffled telemetry ($+0.154$), weighted degree ($+0.136$), and shuffled anomaly ($+0.033$) controls.
- **Recorded negative gates & easy-slice inflation:** The operator **loses on average to two hard controls**—time-permuted telemetry ($-0.099$) and best single-channel baseline ($-0.106$)—yielding a narrow strict all-controls gate rate of **$1/64 = 0.015625$**. Moreover, unstratified averages are inflated by easy hub-root incidents ($M_{\mathrm{SO}} = 0.739\text{--}0.865$); on harder non-hub stress slices, $M_{\mathrm{SO}}$ drops to $0.106\text{--}0.183$, recovering $R_{\mathrm{obs}} \approx 24.4\%\text{--}48.7\%$ of the telemetry-calibrated signal.
- **What is NOT claimed:** Earlier `v3` smooth-manifold, Riemannian curvature-tensor, dimensional-time, and Superbraid claims are retracted to discrete neighborhood cosine disagreement $I(v)$. We claim *projected-shadow detectability* only—not operational superiority over full telemetry, and zero external validation on real production incident traces.
- **Falsification & promotion criteria:** Promotion beyond projected-shadow detectability requires beating both time-permuted and best-single-channel controls across held-out non-hub slices under preregistered multi-seed runs; failure to maintain $R_{\mathrm{obs}} > 0$ on real partial-telemetry incident replays falsifies external transfer.

---

## Architecture & Benchmark Figures

### Figure 1 — Frame-Conditioned $\mathrm{MOF}_{F'}$ Construction & $\mathrm{SOA}_{F',\Theta}$ Calibration Pipeline
![Figure 1: SOA Pipeline](assets/fig1_soa_pipeline.png)

### Figure 2 — Stratified `v4.4` Telemetry-Calibrated Recovery ($R_{\mathrm{obs}}$) vs. Strict 6-Control Gate ($1/64$)
![Figure 2: Stratified Recovery and Strict Gate](assets/fig2_v44_recovery_and_strict_gate.png)

---

## Citation (BibTeX)

```bibtex
@techreport{nickens2026perceptual_shadows_rfc0003,
  title       = {Perceptual Shadows: Distortion of Local Navigational Guidance Under Limited Observability},
  author      = {Nickens, Zachary C.},
  institution = {Resonance Systems / Invariant Dynamics},
  number      = {RFC-0003 (Public Preprint Draft v4.4, Evidence Class E2)},
  year        = {2026},
  month       = may,
  url         = {https://github.com/zacnickens/research-rfcs/tree/main/rfcs/0003-perceptual-shadows}
}
```
