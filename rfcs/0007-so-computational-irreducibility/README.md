# RFC-0007: Structural Observability Under Computational Irreducibility — Observer Frames, Computational Shadows, and Validated Reducibility Atlases

**Author:** Zachary C. Nickens (*Resonance Systems / Invariant Dynamics*)  
**Edition:** Draft 3 (Public Research RFC Edition) · 33 pages, 28 Chicago footnotes, 39 references  
**Series:** Series II — Structural Observability, Perceptual Shadows & Neural Geometry  
**Evidence Class:** `E0` (Theoretical Synthesis & Falsifiable Three-Phase Empirical Program; `H1–H10 = NOT_EVALUATED`)

- **Browser-Viewable PDF (GitHub Pages):** [Structural_Observability_Under_Computational_Irreducibility_Nickens_2026.pdf](https://zacnickens.github.io/research-rfcs/Structural_Observability_Under_Computational_Irreducibility_Nickens_2026.pdf)
- **Interactive Corpus Viewer:** [https://zacnickens.github.io/research-rfcs/#rfc0007](https://zacnickens.github.io/research-rfcs/#rfc0007)
- **Release Asset (`rfc-0007-draft3`):** [GitHub Release `rfc-0007-draft3`](https://github.com/zacnickens/research-rfcs/releases/tag/rfc-0007-draft3)
- **Repository PDF File:** [Structural_Observability_Under_Computational_Irreducibility_Nickens_2026.pdf](Structural_Observability_Under_Computational_Irreducibility_Nickens_2026.pdf)
- **LaTeX Source:** [main.tex](main.tex)

---

## Executive TL;DR — Theoretical Framework & Prospective Empirical Program Only (`Stage E0`)

- **What is formalized (`E0`):** Replaces global claims that "a system is reducible or irreducible" with a factored observer-system-task relation across system $S=(X,F,\mathcal{U})$, acquisition/representation frame $f=(\pi,\mu,\gamma,\iota)$, reduced model $m=(G,d,\mathcal{A})$, task $T=(q,U,H,\boldsymbol{\epsilon},\ell)$, structural target $\Sigma_T=(E_T,R_T,I_T,D_T,J_T)$, and 7-component resource vector $\mathbf{C}$. Separates task access from structural recovery ($\mathrm{SO}^{\mathrm{task}} \centernot\Rightarrow \mathrm{SO}^{\mathrm{struct}}$); defines **four diagnostic shadows** (observational, representational, computational, navigational); proves the elementary **closure-to-query adequacy bound** $d_Q(d(G^h(\pi(x))), q(F^h(x))) \le L_d\epsilon_c + \epsilon_d$ (Proposition 1); specifies **eight confirmation obligations** for a validated reducibility pocket $\mathcal{P} \in \mathcal{A}_S$ under amortized gain $\mathrm{ARG}^{(N)}_w$; and extends the neural-geometry diagnostic profile $\Gamma_{f,m} = (\mathrm{PF}, \mathrm{PSE}, \mathrm{SO}^{\mathrm{task}}, \mathrm{SO}^{\mathrm{struct}}, \mathrm{LGDist}, \mathrm{OME}, \mathrm{CD}, \mathrm{ARG})$.
- **Terminological disambiguation:** Explicitly separates *observer-relative structural observability* in this corpus from generic *structural observability* of structured linear systems in control theory (Willems 1986; Ramos et al. 2022).
- **What is NOT claimed:** `H1–H10 = NOT_EVALUATED` in this manuscript (zero empirical runs reported here). Does **not** claim a general proof procedure for unrestricted computational irreducibility (empirical negatives establish class- and budget-relative *shortcut non-discovery* only), treats earlier working manuscripts as intellectual lineage rather than independent validation, and frames multi-frame observer orchestration $\Omega: Y_{\le t}\times T \to \mathcal{M}$ as an open research problem rather than a proven theorem.
- **Falsification & promotion bar (`Stage E2`):** Specifies ten prospective hypotheses (`H1–H5` on elementary cellular automata Rules 90, 30, 54, 110, and coarse-grained controls; Phase II continuous/networked flows; `H6–H10` on open transformers) requiring held-out discovery/confirmation splits, lookup-table anti-memorization baselines, symmetric build+query resource accounting, and observable boundary-detector fallback.

---

## Architecture Figure — Factored Observer Relation, Four Diagnostic Shadows & Reducibility Atlas

![Figure 1: Four Shadows and Validated Reducibility Pocket Architecture](assets/fig1_four_shadows_reducibility_pocket.png)

---

## Citation (BibTeX)

```bibtex
@techreport{nickens2026so_irreducibility_rfc0007,
  title       = {Structural Observability Under Computational Irreducibility: Observer Frames, Computational Shadows, and Validated Reducibility Atlases},
  author      = {Nickens, Zachary C.},
  institution = {Resonance Systems / Invariant Dynamics},
  number      = {RFC-0007 (Draft 3, Evidence Class E0)},
  year        = {2026},
  month       = jul,
  url         = {https://github.com/zacnickens/research-rfcs/tree/main/rfcs/0007-so-computational-irreducibility}
}
```
