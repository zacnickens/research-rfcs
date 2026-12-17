# Locked Reduced-Protocol K3 Run (2026-12-16)

**Verdict:** `K3-PASS [REDUCED PROTOCOL - not the RFC's 30-day pre-registration]`
**Protocol lock SHA-256:** `06d062e6d2d134361bced3c9f0b96808070dd8a85c8246e443714a13603234fa`
**Evidence class:** `E2` bounded internal validation of the decision function on a reduced protocol.

## Gate inputs

| Input | Value |
| :--- | :--- |
| `Delta(64)` | `+0.786` |
| `LCB99(Delta(64))` | `+0.754` |
| Pointwise dominance (`Delta > 0` at every scoreable N) | `True` |
| Monotonicity (diagnostic only) | `False` |
| Oracle gap vs static | `+0.189` |
| Random beats market | `False` |
| Weighted miss bound | `True` |
| Clearing latency p50 | `0.43 ms` |
| `I1-I9` violations | `0` |

`N=1` is excluded: fewer than 10 completions in a paired cell.

## Per-node-count results

| N | static cost (miss) | market cost (miss) | Delta |
| :--- | ---: | ---: | ---: |
| 4 | 11,949 (96.6%) | 10,074 (95.9%) | +0.139 |
| 16 | 1,187 (78.8%) | 972 (78.9%) | +0.160 |
| 64 | 75.3 (38.5%) | 11.7 (20.6%) | +0.786 |
| 256 | 23.6 (0.0%) | 8.5 (0.0%) | +0.640 |

## Scope and limits

- 100 traces, horizon 2400s (40 epochs), `N in {1,4,16,64,256}`, 6 W/node, seed 0.
- Source: one deterministic `refinery-simulation` pump-demo run at revision `68d4fed` (1,364 operational observations, 80 timestamps). Traces differ by seeded workload-attribute jitter, not by independent arrival processes.
- Node power profiles are synthetic.
- This is the harness's **reduced** protocol. It is not the RFC's 30-day pre-registration, and the verdict must always be quoted with the `[REDUCED PROTOCOL]` qualifier.
- The protocol amendment replacing monotonicity with pointwise dominance was owner-approved on 2026-12-16; see [`../v2-ablation-2026-12-16/FINDINGS.md`](../v2-ablation-2026-12-16/FINDINGS.md).

## Reproduce

```bash
cd k3
python3 run_k3.py --source refinery --run-dir <pump-demo-run> \
  --nodes 1 4 16 64 256 --traces 100 --horizon 2400 \
  --queue-price-eta 0.5 --service-price-eta 0.5 --urgency-gamma 1.0 \
  --hold-epochs 2 --reliability-floor 1 --count-first \
  --protocol-lock reports/locked-2026-12-16/k3_protocol.lock.json \
  --json reports/locked-2026-12-16/k3_report.json
```
