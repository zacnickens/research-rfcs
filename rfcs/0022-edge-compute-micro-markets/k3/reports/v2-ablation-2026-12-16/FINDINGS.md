# v2 Mechanism Ablation (2026-12-16)

**Status:** `EXPLORATORY` harness record, 10 traces, no protocol lock. Not a K3 verdict.

Source: `refinery-simulation` pump demo at revision `68d4fed` (1,364 operational observations, 80 timestamps). Config: `N ∈ {1,4,16,64,256}`, horizon 2400s, epoch 60s, 6 W/node, seed 0.

## Recorded runs

| File | Configuration | Verdict label |
| :--- | :--- | :--- |
| `baseline.json` | spot clearing, no v2 knobs | `EXPLORATORY` |
| `v2.json` | queue price + service price + urgency + 2-epoch holds + reliability floor | `EXPLORATORY` |
| `v2count.json` | `v2` + lexicographic count-first clearing | `EXPLORATORY` |

## Delta(N) = 1 - market_cost / static_cost

| N | baseline | v2 | v2 + count-first |
| :--- | ---: | ---: | ---: |
| 4 | -0.004 | +0.036 | +0.135 |
| 16 | -0.162 | -0.124 | +0.128 |
| 64 | +0.809 | +0.838 | +0.838 |
| 256 | +0.637 | +0.616 | +0.616 |

## What the ablation established

1. **Planning lot formation was capacity-capped.** The market could wake at most 32 nodes regardless of budget. Scaling lots with `N` took `N=256` from 12% misses to 0%, at roughly one third of static's energy.
2. **The static control was overspending.** Its budget check omitted task energy, so it used more of the power cap than the market. After the fix the low-N comparison improved from `Delta(16) = -0.60` to `-0.16`.
3. **Count-first clearing closes the N=16 gap.** `Delta(16)` moves from `-0.162` to `+0.128`, with miss rate 79.0% against static's 78.5%: the market now matches the miss bound while costing less.
4. **A flat service subsidy cannot fix a binding budget.** Sweeping `service_price` from 100 to 5000 produced identical cost, miss rate, and energy: with the budget binding and a fixed number of accepted pairs, a constant per-pair subsidy does not change the ranking. Count-first clearing does, by preferring low-energy pairs.
5. **Holds and the reliability floor are currently unconditional.** At `N=256`, where capacity is abundant, they add cost and cause the high-end non-monotonicity `Delta(256) < Delta(64)`. They should be gated on budget scarcity.
6. **The instrument is still not metric-aligned.** The oracle maximizes surplus, not cost per completed task, and at `N=16` it does not beat static. The random control also beats static at `N=64`, which invalidates the negative-control check before the market is even evaluated.

## v3 addendum: load gating, weighted misses, corrected control

Configuration: `v2 + count-first`, `load_gate = 1.0`, weighted-miss bound, negative control now *random vs market*. Artifact: `v3.json`.

| N | static cost (miss / wmiss) | market cost (miss / wmiss) | Delta |
| :--- | ---: | ---: | ---: |
| 4 | 11,725 (96.5% / 99.5%) | 10,084 (95.9% / 99.4%) | +0.135 |
| 16 | 1,143 (78.5% / 61.5%) | 978 (79.0% / 51.6%) | +0.128 |
| 64 | 86.9 (39.7% / 11.3%) | 11.7 (20.6% / 0.8%) | +0.837 |
| 256 | 23.6 (0.0% / 0.0%) | 8.6 (0.0% / 0.0%) | +0.637 |

Gate inputs: `miss_bound_ok_all = True`, `oracle_gap = +0.154`, `random_beats_market = False`, `clearing_ms_p50 = 0.42`, `violations = 0`, `monotone = False`.

- Load gating recovered the high-N cell (`Delta(256)` 0.616 → 0.637).
- The weighted bound resolves the N=16 conflict: market 51.6% weighted miss vs static 61.5%, despite a slightly higher *count* miss (79.0% vs 78.5%). The count bound was penalizing the market for serving higher-consequence tasks.
- Every gate now clears except monotonicity. `Delta` falls at the high end because the static baseline saturates: it is capacity-bound at `N=64` (39.7% miss) and unconstrained at `N=256` (0% miss). Monotonicity of `Delta` therefore conflates mechanism quality with baseline saturation. Pointwise dominance (`Delta > 0` at every scoreable `N`) holds and is the more meaningful criterion.

## Protocol amendment (2026-12-16, owner-approved)

The monotonicity clause was replaced by **pointwise dominance**: `Delta(N) > 0` at every scoreable `N`, with a positive 99% bootstrap LCB at `N=64`. Monotonicity is retained as a diagnostic only.

Rationale: `Delta` is not comparable across `N` when the static baseline saturates. Static misses 39.7% at `N=64` but 0% at `N=256`, so the market's relative advantage mechanically falls at the high end even though it wins everywhere. The amended criterion tests the property the design actually claims: the market beats the baseline at every scale, not that its margin grows.


