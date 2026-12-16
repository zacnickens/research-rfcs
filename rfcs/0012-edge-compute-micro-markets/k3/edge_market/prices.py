"""Energy pricing and the Knock-2 wake rule (RFC-0001 Section 3.2)."""

from __future__ import annotations


def lambda_energy(battery_soc: float, base_price: float, scarcity_scale: float = 3.0,
                  soc_floor: float = 0.2) -> float:
    """Energy shadow price: constant on grid, rising as battery SoC depletes."""
    soc = min(1.0, max(0.0, battery_soc))
    if soc >= soc_floor or soc_floor <= 0:
        return base_price
    scarcity = (soc_floor - soc) / soc_floor
    return base_price * (1.0 + scarcity_scale * scarcity * scarcity)


def theta_wake(lambda_e: float, e_wake: float, p_idle: float, p_sleep: float,
               expected_wait_s: float, c_late: float) -> float:
    """Dimensionless Knock-2 probability threshold in (0, 1]."""
    if c_late <= 0:
        return 1.0
    cost = lambda_e * (e_wake + (p_idle - p_sleep) * expected_wait_s)
    return min(1.0, max(0.0, cost / c_late))


def knock2_wake(p_arrival: float, theta: float) -> bool:
    """Wake iff the calibrated arrival probability strictly exceeds the threshold."""
    return p_arrival > theta
