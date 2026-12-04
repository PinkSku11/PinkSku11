"""Gott's cosmic-string pair, at Gμ/c² = 10⁻⁷.

A string of that tension cuts a deficit δ = 8π Gμ/c² out of the plane. Two of
them, passing in opposite directions, close a timelike curve once each moves
faster than γ = 1/sin(α) with α = δ/2 = 4π Gμ/c². The kinetic bill below is
the relativistic mass γμ of one string at that threshold, in solar masses per
kilometre and per astronomical unit. At this γ the rest mass is negligible
beside it.
"""
from __future__ import annotations

import math

from .voyage import AU, C, G, M_SUN

G_MU_OVER_C2 = 1e-7


def linear_density(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    """μ in kg/m."""
    return g_mu_over_c2 * C * C / G


def deficit_angle(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    """Full deficit δ = 8π Gμ/c², in radians."""
    return 8.0 * math.pi * g_mu_over_c2


def half_deficit(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    """α = δ/2, the angle that enters the boost threshold."""
    return 4.0 * math.pi * g_mu_over_c2


def gamma_critical(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    """γ_crit = 1/sin(α). Above this the pair admits closed timelike curves."""
    return 1.0 / math.sin(half_deficit(g_mu_over_c2))


def relativistic_mass_per_metre(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    """γ μ at threshold, kg per metre."""
    return gamma_critical(g_mu_over_c2) * linear_density(g_mu_over_c2)


def solar_masses_per_km(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    return relativistic_mass_per_metre(g_mu_over_c2) * 1000.0 / M_SUN


def solar_masses_per_au(g_mu_over_c2: float = G_MU_OVER_C2) -> float:
    return relativistic_mass_per_metre(g_mu_over_c2) * AU / M_SUN
