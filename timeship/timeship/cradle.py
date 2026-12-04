"""Kerr orbits: park at the ISCO, don't hover.

Bardeen–Press–Teukolsky prograde circular orbits. The dilation the record
quotes is the Boyer–Lindquist dt/dτ (the orbital energy's conjugate), not the
shorter 1/√(1 − 3/r + 2a/r^{3/2}) factor — those agree at a = 0 and split
once the hole spins. Tides are the Newtonian 2GM L/r³; the relativistic
correction is O(1), which the record allows.

Sgr A* is taken at 4.3 × 10⁶ solar masses, the round mass for which the a = 0.9
ISCO sits at 0.0985 AU. Gaia BH1 is 9.6 solar masses, non-spinning. The lit-well
numbers use L_bol = 10³⁶ erg/s as a flat-space point source — the top of the
published range, and an input, not a measurement.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

from .clocks import L_B
from .voyage import (
    AU,
    C,
    G,
    GM_SUN,
    L_SUN,
    M_SUN,
    PARKER_PERIHELION_M,
    PARKER_SPEED_M_S,
    SIGMA,
    YEAR,
)

# 10³⁶ erg/s. With the IAU luminosity this is 261 L☉; the record rounds it to 262.
L_SGR_A_W = 1e29
SGR_A_MSUN = 4.3e6
GAIA_BH1_MSUN = 9.6


def isco_radius(spin: float) -> float:
    """Prograde ISCO radius in units of GM/c². spin is a/M, from 0 to 1."""
    if not 0.0 <= spin < 1.0:
        raise ValueError("spin must be in [0, 1)")
    a = spin
    z1 = 1.0 + (1.0 - a * a) ** (1.0 / 3.0) * ((1.0 + a) ** (1.0 / 3.0) + (1.0 - a) ** (1.0 / 3.0))
    z2 = math.sqrt(3.0 * a * a + z1 * z1)
    return 3.0 + z2 - math.sqrt((3.0 - z1) * (3.0 + z1 + 2.0 * z2))


def orbital_dilation(radius: float, spin: float) -> float:
    """dt/dτ for a prograde equatorial circular orbit.

    radius is r/(GM/c²), spin is a/M. Built from the Keplerian E, L and the
    inverse Kerr metric on the equator, so u^t = g^{tt}(−E) + g^{tφ} L.
    """
    r = radius
    a = spin
    delta = r * r - 2.0 * r + a * a
    sigma = r * r
    root_r = math.sqrt(r)
    disc = r * r - 3.0 * r + 2.0 * a * root_r
    if disc <= 0.0 or delta <= 0.0:
        raise ValueError("no circular orbit there")
    energy = (r * r - 2.0 * r + a * root_r) / (r * math.sqrt(disc))
    angmom = (r * r - 2.0 * a * root_r + a * a) * root_r / (r * math.sqrt(disc))
    g_tt = -(((r * r + a * a) ** 2 / delta) - a * a) / sigma
    g_tphi = -(2.0 * a * r) / (sigma * delta)
    return g_tt * (-energy) + g_tphi * angmom


def isco_dilation(spin: float) -> float:
    return orbital_dilation(isco_radius(spin), spin)


def geometric_radius_m(radius: float, mass_msun: float) -> float:
    """Boyer–Lindquist r, in metres."""
    return radius * G * (mass_msun * M_SUN) / C**2


def ship_orbital_period_s(spin: float, mass_msun: float) -> float:
    """Proper time for one prograde ISCO lap, in seconds.

    Coordinate period is 2π/Ω with Ω = 1/(r^{3/2} + a) in geometric units;
    the ship clock divides that by dt/dτ.
    """
    r = isco_radius(spin)
    omega = 1.0 / (r ** 1.5 + spin)
    t_coord = (2.0 * math.pi / omega) * G * (mass_msun * M_SUN) / C**3
    return t_coord / orbital_dilation(r, spin)


def tidal_acceleration(mass_msun: float, radius: float, length_m: float) -> float:
    """Newtonian tidal acceleration 2GM L/r³ across `length_m`, in m/s²."""
    r_m = geometric_radius_m(radius, mass_msun)
    return 2.0 * G * (mass_msun * M_SUN) * length_m / r_m**3


def parker_seconds_per_year(
    perihelion_m: float = PARKER_PERIHELION_M,
    speed_m_s: float = PARKER_SPEED_M_S,
) -> tuple[float, float]:
    """(seconds per year vs a clock at infinity, seconds per year vs an Earth clock).

    First-order solar potential plus special-relativistic kinetic term, both
    evaluated at perihelion. The Earth clock is slow against infinity by L_B
    (solar potential at 1 AU + orbital speed + Earth's own well), which is the
    record's "whose clock you're cheating".
    """
    potential = GM_SUN / (perihelion_m * C * C)
    kinetic = speed_m_s ** 2 / (2.0 * C * C)
    versus_infinity = (potential + kinetic) * YEAR
    versus_earth = versus_infinity - L_B * YEAR
    return versus_infinity, versus_earth


@dataclass(frozen=True)
class Illumination:
    """Flux of a point-source accretion flow, in solar constants, and the plate that re-radiates it."""
    solar_constants: float
    temperature_k: float
    luminosity_suns: float
    distance_au: float


def _solar_constant() -> float:
    return L_SUN / (4.0 * math.pi * AU * AU)


def illuminate(distance_m: float, luminosity_w: float = L_SGR_A_W) -> Illumination:
    flux = luminosity_w / (4.0 * math.pi * distance_m * distance_m)
    return Illumination(
        solar_constants=flux / _solar_constant(),
        temperature_k=(flux / SIGMA) ** 0.25,
        luminosity_suns=luminosity_w / L_SUN,
        distance_au=distance_m / AU,
    )


def isco_illumination(spin: float = 0.9, mass_msun: float = SGR_A_MSUN, luminosity_w: float = L_SGR_A_W) -> Illumination:
    r = geometric_radius_m(isco_radius(spin), mass_msun)
    return illuminate(r, luminosity_w)


def illumination_at_radius(
    radius: float,
    mass_msun: float = SGR_A_MSUN,
    luminosity_w: float = L_SGR_A_W,
) -> Illumination:
    """Point-source flux at coordinate radius r/(GM/c²). Geometry only: spin does not enter."""
    return illuminate(geometric_radius_m(radius, mass_msun), luminosity_w)
