# Reduced-Protocol K3 Record (2026-12-16)

**Status:** `REDUCED PROTOCOL` harness record. Not the RFC's 30-day pre-registration. No claim beyond the recorded gate inputs.

## Provenance

- Refinery source: `refinery-simulation` at revision `68d4fed`, pump demo (`run-pump-demo`, fail-safe path, no execution).
- Run artifacts: 1,364 operational observations across 80 timestamps (40 minutes of sim time), consumed from `observations.jsonl` only.
- Adapter: `edge_market.sources.RefineryRunSource`, pinned in [`../../refinery_pin.json`](../../refinery_pin.json).
- Lock: `N ∈ {1,4,16,64,256}`, 100 traces, horizon 2400s, epoch 60s, 6 W/node, seed 0, `protocol_class = reduced`.
- Lock SHA-256: `06d062e6d2d134361bced3c9f0b96808070dd8a85c8246e443714a13603234fa`.

## Recorded outcomes

| File | Rule in force | Verdict |
| :--- | :--- | :--- |
| `k3_report.pre_monotonicity_fix.json` | Monotonicity checked only for `N ≥ 16` (harness bug) | `K3-PASS [REDUCED PROTOCOL]` — **superseded** |
| `k3_report.json` | Monotonicity checked across every tested `N`, per RFC-0012 Section 6 | `K3-FAIL [REDUCED PROTOCOL]` |

The first report is preserved, not deleted. The monotonicity check was corrected after the first run; this is a post-hoc repair and is disclosed here rather than silently applied.

## Corrected gate inputs

- `Delta(64) = +0.522`, `LCB99 = +0.479`
- `Delta(4) = -0.357`, `Delta(16) = -0.376`, `Delta(256) = +0.620`
- Oracle gap vs static at `N=64`: `+0.650`; random does not beat static; zero invariant violations; clearing p50 `0.35 ms`.

Monotonicity fails at the low end. The `N=4` cell is also an unstable ratio estimate: with ~96% misses, cost per completed task is dominated by traces with near-zero completions, so the mean of per-trace ratios is negative while the ratio of means is positive. The `N=16` deficit is present in the means as well.

## Reproduce

```bash
cd k3
python3 run_k3.py --source refinery --run-dir <pump-demo-run> \
  --nodes 1 4 16 64 256 --traces 100 --horizon 2400 \
  --protocol-lock reports/reduced-2026-12-16/k3_protocol.lock.json
```
