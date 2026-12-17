# OFS Categorical Shell Candidate v0.1

**Status:** Non-normative research candidate  
**Date:** 2026-09-11  
**Program:** Observer Frame System (OFS) / Structural Observability Algorithm (SOA)  
**Purpose:** Introduce a categorical shell around the existing OFS/SOA formalism without replacing its validated latent-system, observer-frame, MOF, calibration, or perceptual-shadow contracts.

## 1. Decision summary

OFS should not encode all transformations in a single groupoid. The candidate architecture separates four structures:

1. latent world dynamics;
2. observer regimes and directed information-reducing translations;
3. reversible local symmetries within regimes;
4. inference and intervention operators whose cross-frame consistency is explicitly tested.

The proposed categorical shell is

\[
\mathcal S
\quad+\quad
\mathcal R
\quad+\quad
F:\mathcal R^{op}\to\mathbf{Grpd}
\quad+\quad
\int_{r\in\mathcal R}F(r).
\]

This proposal preserves the existing implementation commitments:

- deterministic canonicalization and content addressing;
- typed, fail-closed validation;
- exact identity and composition checks;
- exact inverse-pair checks for restricted groupoid membership;
- directed lossy restrictions outside the groupoid;
- bounded alignment decisions with calibrated residuals;
- explicit relation and quotient eligibility.

## 2. Scope and non-goals

This candidate defines a finite, auditable categorical layer suitable for the existing three-node OFS example and later distributed-perception tests.

It does **not** yet introduce:

- Lie-algebroid execution;
- differentiable stacks or Morita bicategories in the runtime;
- higher groupoids;
- category-equivariant neural layers;
- a claim that all OFS operators satisfy a universal-approximation theorem.

## 3. Existing latent-system layer

Retain the latent system

\[
\mathcal S=(\mathcal M,\mathcal U,\Xi,\mathcal F_{\mathrm{dyn}}),
\qquad
x_{t+1}=\mathcal F_{\mathrm{dyn}}(x_t,u_t,\xi_t).
\]

No linearity, stationarity, Markov sufficiency, smoothness, or full observability is added by the categorical shell.

World evolution is not an observer-frame translation. Intervention and dynamics remain distinct from epistemic restriction.

## 4. Observation-regime category

Define a small category \(\mathcal R\).

### 4.1 Objects

An object \(r\in\mathrm{Ob}(\mathcal R)\) is a typed observational regime containing at least:

\[
r=(N_r,K_r,\mathsf{chart}_r,\mathsf{access}_r,\mathsf{capacity}_r,\mathsf{authority}_r).
\]

Here:

- \(N_r\) is the frame's representational space;
- \(K_r:\mathcal M\rightsquigarrow N_r\) is its observation channel;
- the remaining fields encode the existing chart, access, capacity, and authorization contracts.

### 4.2 Morphisms

An arrow \(\alpha:r\to s\) is an admissible directed frame translation

\[
Q_\alpha:N_r\rightsquigarrow N_s.
\]

Examples include restriction, aggregation, delay, coarsening, sensor removal, redaction, and resolution reduction. Such arrows are not presumed invertible.

### 4.3 Category laws

For each regime \(r\),

\[
Q_{1_r}=1_{N_r}.
\]

For composable \(r\xrightarrow{\alpha}s\xrightarrow{\beta}t\), the canonical path satisfies either exact composition

\[
Q_{\beta\circ\alpha}=Q_\beta\circ Q_\alpha,
\]

or an explicitly bounded path-coherence defect

\[
\chi(\beta,\alpha)
=
d\!\left(Q_{\beta\circ\alpha},Q_\beta\circ Q_\alpha\right)
\leq\tau^{\mathrm{path}}_{\beta,\alpha}.
\]

An unmeasured or over-threshold defect fails closed.

## 5. Observation channels and factorization

The general observation map is a Markov kernel

\[
K_r:\mathcal M\rightsquigarrow N_r.
\]

The deterministic projection \(\pi_r:\mathcal M\to N_r\) is embedded as

\[
K_r(dy\mid x)=\delta_{\pi_r(x)}(dy).
\]

For \(\alpha:r\to s\), define the observation-factorization residual

\[
\epsilon_{\mathrm{obs}}(\alpha)
=
d\!\left(K_s,Q_\alpha\circ K_r\right).
\]

The arrow is observationally coherent only when

\[
\epsilon_{\mathrm{obs}}(\alpha)\leq\tau^{\mathrm{obs}}_\alpha.
\]

The divergence or metric, support assumptions, sample basis, and confidence interval must be recorded. No implicit default metric is permitted.

## 6. Local symmetry groupoids

For each regime \(r\), define a restricted groupoid

\[
\mathcal G_r\rightrightarrows N_r.
\]

Its arrows contain only transformations that satisfy all of the following:

1. typed source and target;
2. admissibility under the frame contract;
3. exact identity law;
4. exact composability where declared;
5. a verified inverse pair;
6. quotient eligibility;
7. provenance and authority checks.

Coordinate changes, gauge changes, reversible calibration transformations, relabelings, and verified chart equivalences may qualify. Aggregation, projection, forgetting, delay, redaction, and intervention do not qualify merely because they are transformations.

## 7. Indexed groupoids and total category

Let

\[
F:\mathcal R^{op}\to\mathbf{Grpd}
\]

assign the local symmetry groupoid \(\mathcal G_r\) to each regime and compatible transport functors to frame arrows. Where transport composes only up to a specified coherent isomorphism, \(F\) must be treated as a pseudofunctor and the coherence data retained.

The Grothendieck construction

\[
\mathcal E=\int_{r\in\mathcal R}F(r)
\]

has objects \((r,z)\), where \(z\) is an object of \(\mathcal G_r\). A total arrow combines a base-regime translation with a compatible fiber transformation.

The projection

\[
p:\mathcal E\to\mathcal R
\]

keeps every total transformation tied to its observational regime. This prevents a symmetry valid in one regime from silently becoming global.

## 8. Blindness and perceptual shadows

### 8.1 Deterministic blind relation

For \(x,x'\in\mathcal M\),

\[
x\sim_r x'
\iff
\pi_r(x)=\pi_r(x').
\]

The point-conditioned blind set is

\[
\mathcal B_r(x)
=
\{x'\in\mathcal M:x'\sim_r x\}
=
\pi_r^{-1}(\pi_r(x)).
\]

### 8.2 Probabilistic blind relation

For a stochastic observer,

\[
x\sim_r x'
\iff
K_r(\cdot\mid x)=K_r(\cdot\mid x').
\]

An operational blind neighborhood is

\[
\mathcal B_r^{\varepsilon}(x)
=
\left\{x':D_r\!\left(K_r(\cdot\mid x),K_r(\cdot\mid x')\right)\leq\varepsilon_r\right\}.
\]

The threshold \(\varepsilon_r\) is part of the observer contract and may depend on task, resources, calibration, and diagnostic potential.

### 8.3 Blind-set monotonicity under exact coarsening

If deterministic observations satisfy

\[
\pi_s=Q_\alpha\circ\pi_r,
\]

then

\[
\mathcal B_r(x)\subseteq\mathcal B_s(x).
\]

**Reason.** Equality under \(\pi_r\) implies equality after applying \(Q_\alpha\). Therefore a valid information-reducing arrow cannot make the downstream regime strictly more state-discriminating without additional information.

For Markov kernels and a divergence satisfying data processing,

\[
D(K_s(\cdot\mid x),K_s(\cdot\mid x'))
\leq
D(K_r(\cdot\mid x),K_r(\cdot\mid x')).
\]

Violation of the expected monotonicity is evidence of added information, inconsistent factorization, estimator error, or a misclassified frame arrow.

## 9. State and transformation observability

### 9.1 State separation

For deterministic observers, a family \(\{\pi_r\}_{r\in R}\) is jointly state-separating when

\[
\bigcap_{r\in R}\sim_r=\Delta_{\mathcal M}.
\]

Equivalently,

\[
\left[\forall r,\ \pi_r(x)=\pi_r(x')\right]\Longrightarrow x=x'.
\]

In categorical language, the deterministic observation family is jointly monic. A task-relative form replaces equality of latent states with declared task equivalence \(x\equiv_Tx'\).

For stochastic observers, OFS should state distributional separation directly rather than assume ordinary categorical monicity:

\[
\left[\forall r,\ K_r(\cdot\mid x)=K_r(\cdot\mid x')\right]
\Longrightarrow
x\equiv_Tx'.
\]

### 9.2 Transformation separation

A representation functor is faithful on an admissible subcategory when distinct admissible transformations remain distinct after representation. This is the correct role for faithfulness in OFS.

Conservativity is a separate property: it asks whether an observed isomorphism implies that the originating transformation was an isomorphism. It must not be substituted for state observability.

## 10. Orbit invariance and cross-frame naturality

These are distinct contracts.

### 10.1 Orbit invariance

For \(g\in\mathcal G_r\), an invariant \(I_r\) satisfies

\[
I_r(g\cdot z)=I_r(z).
\]

This removes variation caused by verified reversible transformations within a regime.

### 10.2 Cross-frame naturality

Let \(X,Y:\mathcal E^{op}\to\mathcal V\) be typed feature functors and \(\eta:X\Rightarrow Y\) an inference operator. Exact naturality requires

\[
Y(a)\circ\eta_e
=
\eta_{e'}\circ X(a)
\]

for each \(a:e'\to e\) in \(\mathcal E\), with orientation fixed by the selected variance convention.

Operational OFS should record the naturality defect

\[
\delta_\eta(a,z)
=
d_Y\!\left(Y(a)\eta_e(z),\eta_{e'}X(a)(z)\right).
\]

The operator is frame-consistent on the declared domain only when

\[
\delta_\eta(a,z)\leq\tau^\eta_a.
\]

## 11. Gluing and obstruction semantics

Local translations need not glue into a globally coherent alignment. OFS must support three outcomes:

- `exact`: all required diagrams commute exactly;
- `bounded`: defects are measured and within declared tolerances;
- `obstruction`: no admissible coherent global alignment exists under the current contracts.

An obstruction is a valid scientific result. The system must not manufacture a total map from compatible-looking local maps.

Minimum obstruction evidence includes:

```yaml
alignment_result:
  status: obstruction
  locally_valid: true
  globally_coherent: false
  violated_paths: []
  violated_cycles: []
  residual_metric: null
  residual_value: null
  threshold: null
  provenance: []
```

## 12. Three-regime reference model

Define

\[
r_0\xrightarrow{\alpha}r_1\xrightarrow{\beta}r_2,
\qquad
r_0\xrightarrow{\gamma}r_2.
\]

Interpretation:

- \(r_0\): full-resolution typed observations;
- \(r_1\): aggregated or sensor-reduced observations;
- \(r_2\): delayed, summarized, or task-specific observations.

Required checks:

\[
Q_{1_{r_i}}=1_{N_{r_i}},
\]

\[
\chi(\beta,\alpha)
=
d(Q_\gamma,Q_\beta Q_\alpha),
\]

\[
\epsilon_{\mathrm{obs}}(\alpha)
=d(K_1,Q_\alpha K_0),
\]

\[
\epsilon_{\mathrm{obs}}(\beta)
=d(K_2,Q_\beta K_1),
\]

\[
\epsilon_{\mathrm{obs}}(\gamma)
=d(K_2,Q_\gamma K_0).
\]

Each regime receives its own restricted groupoid \(\mathcal G_i\). No arrow \(Q_\alpha,Q_\beta,Q_\gamma\) is quotient-eligible unless a verified inverse promotes it into the appropriate groupoid.

## 13. Validation obligations

The categorical shell passes the reference gate only if all required checks succeed:

1. **Typing:** every object, arrow, kernel, metric, and operator has compatible declared domains and codomains.
2. **Identity:** identity arrows act exactly as identities.
3. **Composition:** canonical composition is exact or has an explicitly allowed bounded defect.
4. **Inverse integrity:** every groupoid arrow has a verified two-sided inverse.
5. **Restriction factorization:** downstream observations factor through upstream observations within tolerance.
6. **Blind monotonicity:** information-reducing paths do not create unexplained distinguishability.
7. **Joint separation:** the declared observer family separates states up to task equivalence.
8. **Orbit invariance:** declared invariants are unchanged under eligible groupoid actions.
9. **Naturality:** cross-frame operators satisfy their diagram within tolerance.
10. **Path independence:** alternative admissible paths agree within their path-coherence thresholds.
11. **Obstruction detection:** incompatible local translations fail explicitly rather than being silently glued.
12. **Canonical reproducibility:** equivalent serialized inputs produce identical content-addressed canonical forms.
13. **Authority:** observation, inference, and intervention permissions remain distinct and fail closed.

## 14. Record integration

The categorical shell extends existing records rather than replacing them.

### `MOFRecord`

Add references to:

- observation regime;
- observation channel;
- local symmetry groupoid;
- categorical path used to align contributing observers;
- naturality and path-coherence results.

### `CalibrationRecord`

Add:

- `observation_factorization_residual`;
- `naturality_residual`;
- `path_coherence_residual`;
- metric and estimator identifiers;
- thresholds and confidence intervals.

### `ShadowRecord`

Add:

- deterministic or probabilistic blind-relation type;
- divergence and threshold for approximate blindness;
- task equivalence;
- upstream and downstream blind-set comparison;
- unexplained information-gain flag.

### Relation and quotient records

Add:

- `relation_class: symmetry | restriction | dynamics | intervention`;
- `invertible: true | false | unknown`;
- `quotient_eligible: true | false`;
- inverse verification evidence;
- source and target regime identifiers.

## 15. Promotion gates

The candidate may enter the normative OFS/SOA specification only after:

1. the three-regime fixture passes every validation obligation;
2. deterministic blind sets reproduce the current v0.2 results;
3. probabilistic blind neighborhoods are calibrated on at least one synthetic case;
4. an intentionally inconsistent diagram produces an obstruction;
5. quotient eligibility rejects every lossy restriction fixture;
6. MOF rankings remain stable when the categorical layer is semantically inactive;
7. runtime and schema complexity remain bounded and auditable;
8. the terminology is reconciled with existing uses of frame, chart, restriction, action, equivalence, and gauge.

## 16. Immediate research claims

The candidate supports the following claims for evaluation, not yet assertion:

### C1 — Groupoid insufficiency

A groupoid alone cannot faithfully encode the full OFS transformation vocabulary because essential observational processes are non-invertible.

### C2 — Typed separation

Separating restriction arrows from symmetry arrows prevents observational collapse from being mistaken for ontological equivalence.

### C3 — Blind monotonicity

Exact information-reducing frame morphisms induce monotone expansion of deterministic blind sets; stochastic post-processing contracts appropriate distinguishability divergences.

### C4 — Naturality as frame-consistency

Naturality diagrams, extended with calibrated defects, provide a testable definition of cross-frame consistency for OFS inference operators.

### C5 — Obstruction as signal

Failure to glue local frame translations may identify a structural obstruction rather than merely missing data or numerical error.

## 17. Reading basis

1. Yoshihiro Maruyama, “Foundations of Equivariant Deep Learning: Unifying Graph and Sheaf Neural Networks,” ICML 2026 spotlight, [arXiv:2607.03798](https://arxiv.org/abs/2607.03798).
2. Yoshihiro Maruyama, “Categorical Equivariant Deep Learning: Category-Equivariant Neural Networks and Universal Approximation Theorems,” [arXiv:2511.18417](https://arxiv.org/abs/2511.18417).
3. Michael R. Astwood, “Theoretical Aspects of Lie Groupoid and Lie Algebroid Equivariant Convolutional Neural Networks,” [arXiv:2606.02758](https://arxiv.org/abs/2606.02758).
4. Tobias Fritz, “A Synthetic Approach to Markov Kernels, Conditional Independence and Theorems on Sufficient Statistics,” [arXiv:1908.07021](https://arxiv.org/abs/1908.07021).
5. Tobias Fritz, Tomáš Gonda, Paolo Perrone, and Eigil Fjeldgren Rischel, “Representable Markov Categories and Comparison of Statistical Experiments in Categorical Probability,” [arXiv:2010.07416](https://arxiv.org/abs/2010.07416).
6. Matthijs Lau and Ioan Mărcuț, “Multiplicative Ehresmann Connections for Lie Groupoid Fibrations,” [arXiv:2604.22394](https://arxiv.org/abs/2604.22394).
7. David Aretz and Christian Blohmann, “Functoriality of Bornological Groupoid Convolution,” *Journal of Functional Analysis* 291 (2026), no. 12, [arXiv:2508.11005](https://arxiv.org/abs/2508.11005).

## 18. Current disposition

**Adopt as candidate:** the observer-regime category, restricted local groupoids, probabilistic blind relation, joint state separation, bounded naturality, and explicit obstruction semantics.

**Test before promotion:** the Grothendieck total category and record/schema extensions.

**Defer:** Lie algebroids, categorical neural convolutions, differentiable stacks, Morita-runtime semantics, and higher groupoids.

**Reject:** any model that indiscriminately treats lossy observation, intervention, dynamics, and reversible symmetry as arrows of one groupoid.
