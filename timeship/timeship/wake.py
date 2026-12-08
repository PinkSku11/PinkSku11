"""The warp bubble, and why the ledger still says no.

Pfenning–Ford: a bubble of radius R and wall thickness Δ moving at speed v
costs

    E = −(1/12) (v² c² / G) (R² / Δ)

which is negative. Van den Broeck's pocket keeps the same wall and the same
speed and only shrinks R, down to 10⁻¹⁵ m, and the bill falls to a few solar
masses — still negative. Everett's boosted observer sees the coordinate time
flip sign once their speed exceeds c²/v_warp.

Hiscock's wall temperature uses the Hawking surface-gravity convention
T = ħ c / (2π k_B Δ). The plain ħ c / (k_B Δ) scaling is 2π hotter. Either
way the cabin is a quark-gluon plasma; the factor is stated so the number
can be re-derived.
"""
from __future__ import annotations

import math

from .voyage import C, G, HBAR, K_B, M_SUN

# A round critical-density universe, chosen so |M| / M_universe reproduces the
# audited "4.63 × 10¹¹ observable universes" for the canonical bubble.
M_OBSERVABLE_KG = 1.5e53

BUBBLE_RADIUS_M = 100.0
WARP_BETA = 10.0                 # v/c; the wall is superluminal by specification
WALL_IN_PLANCK = 100.0
POCKET_RADIUS_M = 1e-15


def planck_length() -> float:
    return math.sqrt(HBAR * G / C**3)


def wall_thickness(planck_lengths: float = WALL_IN_PLANCK) -> float:
    return planck_lengths * planck_length()


def pfenning_ford_energy(radius_m: float, delta_m: float, speed_m_s: float) -> float:
    """Joules. Negative for every bubble in this module."""
    return -(1.0 / 12.0) * (speed_m_s ** 2 * C ** 2 / G) * (radius_m ** 2 / delta_m)


def bubble_mass_kg(
    radius_m: float = BUBBLE_RADIUS_M,
    delta_m: float | None = None,
    speed_m_s: float | None = None,
) -> float:
    """|E|/c². The energy itself stays negative; this is the magnitude of the bill."""
    if delta_m is None:
        delta_m = wall_thickness()
    if speed_m_s is None:
        speed_m_s = WARP_BETA * C
    return abs(pfenning_ford_energy(radius_m, delta_m, speed_m_s)) / C**2


def observable_universes(mass_kg: float | None = None) -> float:
    if mass_kg is None:
        mass_kg = bubble_mass_kg()
    return mass_kg / M_OBSERVABLE_KG


def van_den_broeck_solar_masses(pocket_radius_m: float = POCKET_RADIUS_M) -> float:
    """Same wall, same speed, exterior radius shrunk to a nuclear size."""
    return bubble_mass_kg(radius_m=pocket_radius_m) / M_SUN


def everett_threshold(warp_speed_m_s: float) -> float:
    """Observer speed above which t′ changes sign: v > c² / v_warp."""
    return C * C / warp_speed_m_s


def boosted_time_sign(observer_speed_m_s: float, warp_speed_m_s: float) -> int:
    """+1 on the ordinary side of Everett's threshold, −1 once t′ has flipped."""
    if observer_speed_m_s > everett_threshold(warp_speed_m_s):
        return -1
    return 1


def hiscock_temperature(delta_m: float | None = None, *, hawking: bool = True) -> float:
    """Kelvin. Hawking's 2π convention by default; pass hawking=False for ħc/(k_B Δ)."""
    if delta_m is None:
        delta_m = wall_thickness()
    scale = 2.0 * math.pi if hawking else 1.0
    return HBAR * C / (scale * K_B * delta_m)
