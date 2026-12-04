"""The wormhole door: one mouth stays home, the other rides the ship.

Morris–Thorne–Yurtsever. The throat keeps the mouths in step by proper time,
so the ship's lead is how deep the door opens into Earth's past. A closed
timelike curve needs that lead to exceed the light-time between the mouths.
On a one-way trip the margin stays positive. On the 1,000 ly round trip the
return leg spends it: the lead grows while the light-time shrinks, and the
door goes critical a few years after turnaround.

The crossing solves eᵘ − u = 1 + a (d − lead_turnaround), with u = a τ / c
the return-leg rapidity and a in per-year units (c = 1).
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from . import voyage as V


def negative_mass_kg(throat_radius_m: float = 2.0) -> float:
    """Order of magnitude for a Morris–Thorne throat: |M| ~ c² r / G."""
    return V.C ** 2 * throat_radius_m / V.G


def negative_mass_jupiters(throat_radius_m: float = 2.0) -> float:
    return negative_mass_kg(throat_radius_m) / V.M_JUPITER


def margin_years(trip: V.Voyage) -> float:
    """Light-time between the mouths minus the lead, at the end of the trip.

    Positive: no closed timelike curve. Negative: the door plus a light-speed
    trip back closes a loop. A round trip ends at zero separation.
    """
    return trip.light_time_years - trip.lead_years


def chronology(margin: float) -> str:
    if margin > 0.0:
        return "No closed timelike curve: the door is safe"
    return "Closed timelike curve forms: chronology-protection territory"


@dataclass(frozen=True)
class Horizon:
    """Where the return leg spends the safety margin."""
    earth_years_after_turnaround: float
    ship_years_after_turnaround: float
    distance_ly: float
    earth_year: float          # years since launch, not a calendar era
    rapidity: float            # u at the crossing
    closed_form_residual: float


def _return_leg(distance_ly: float, accel_g: float) -> tuple[V.Voyage, float]:
    """One-way torch to the far end, and a in per-year units."""
    outbound = V.evaluate(distance_ly, mode="torch", accel_g=accel_g, legs=1)
    a_per_year = (accel_g * V.G0 / V.C) * V.YEAR
    return outbound, a_per_year


def _crossing_state(u: float, distance_ly: float, lead_turnaround: float, a_per_year: float, earth_outbound: float) -> Horizon:
    # c = 1, a in 1/years. Lead grows as (sinh u − u)/a; distance falls as (cosh u − 1)/a.
    lead = lead_turnaround + (math.sinh(u) - u) / a_per_year
    distance = distance_ly - (math.cosh(u) - 1.0) / a_per_year
    earth_after = math.sinh(u) / a_per_year
    ship_after = u / a_per_year
    residual = math.exp(u) - u - (1.0 + a_per_year * (distance_ly - lead_turnaround))
    return Horizon(
        earth_years_after_turnaround=earth_after,
        ship_years_after_turnaround=ship_after,
        distance_ly=distance,
        earth_year=earth_outbound + earth_after,
        rapidity=u,
        closed_form_residual=residual,
    )


def horizon_closed_form(distance_ly: float = V.THOUSAND_LY, accel_g: float = 1.0) -> Horizon:
    """Solve eᵘ − u = 1 + a (d − lead at turnaround) for the return-leg crossing."""
    outbound, a_per_year = _return_leg(distance_ly, accel_g)
    rhs = 1.0 + a_per_year * (distance_ly - outbound.lead_years)
    u = math.log(rhs)  # eᵘ ≈ rhs when u is not small
    for _ in range(30):
        f = math.exp(u) - u - rhs
        u -= f / (math.exp(u) - 1.0)
    return _crossing_state(u, distance_ly, outbound.lead_years, a_per_year, outbound.earth_years)


def horizon_integrate(
    distance_ly: float = V.THOUSAND_LY,
    accel_g: float = 1.0,
    du: float = 1e-4,
) -> Horizon:
    """Step the return leg in rapidity until the lead overtakes the light-time.

    Independent of the Newton solve: same kinematics, a search instead of a root.
    The last step is interpolated so the reported rapidity sits on the crossing.
    """
    outbound, a_per_year = _return_leg(distance_ly, accel_g)
    u = 0.0
    margin_prev = distance_ly - outbound.lead_years
    u_prev = 0.0
    while u < 20.0:
        lead = outbound.lead_years + (math.sinh(u) - u) / a_per_year
        distance = distance_ly - (math.cosh(u) - 1.0) / a_per_year
        margin = distance - lead
        if margin <= 0.0 and u > 0.0:
            frac = margin_prev / (margin_prev - margin)
            u = u_prev + (u - u_prev) * frac
            break
        margin_prev = margin
        u_prev = u
        u += du
    else:
        raise RuntimeError("return leg never went critical")
    return _crossing_state(u, distance_ly, outbound.lead_years, a_per_year, outbound.earth_years)
