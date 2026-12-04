"""The clocks ledger: whose clock you're cheating, and by how much per day.

Rates are fractional (dτ_clock / dτ_reference − 1) converted to ns, µs or
minutes. Greylock and Jefferson use g₀ Δh / c², the same difference Tessera
copies out of this project. The GPS line is the geoid potential against a
circular orbit (Ashby's split, net +38.6 µs/day). The ISS line is the
starship note's 7.66 km/s at 420 km. Chrysalis's rim and Nautilus's archive
ring are v²/2c² inside a spinning hull. The solar well is the workbook's
three-term L_B: Sun at 1 AU, Earth's orbit, Earth's own well.
"""
from __future__ import annotations

import math

from . import voyage as V

# IERS conventional geoid potential. A clock parked on it runs slow against
# infinity by W₀/c²; the GPS orbit is compared with that clock, not with a
# point-mass surface.
W0 = 6.26368534e7          # m²/s²
GPS_RADIUS_M = 26_561_750.0
ISS_HEIGHT_M = 420_000.0
ISS_SPEED_M_S = 7_660.0
GREYLOCK_SUMMIT_M = 1_063.0
GREYLOCK_HOME_M = 6.0
JEFFERSON_M = 22.5
NAUTILUS_ARCHIVE_M = 2_000.0


def _us_per_day(fraction: float) -> float:
    return fraction * V.DAY * 1e6


def _ns_per_day(fraction: float) -> float:
    return fraction * V.DAY * 1e9


def gps_microseconds_per_day(radius_m: float = GPS_RADIUS_M) -> float:
    """Orbital clock minus a geoid clock. Positive: the satellite runs fast."""
    speed = math.sqrt(V.GM_EARTH / radius_m)
    gravitational = (W0 - V.GM_EARTH / radius_m) / V.C**2
    kinematic = speed * speed / (2.0 * V.C * V.C)
    return _us_per_day(gravitational - kinematic)


def iss_microseconds_per_day(
    height_m: float = ISS_HEIGHT_M,
    speed_m_s: float = ISS_SPEED_M_S,
) -> float:
    """Orbital clock minus a surface clock. Negative: velocity wins in low orbit."""
    radius = V.R_EARTH + height_m
    gravitational = V.GM_EARTH * (1.0 / V.R_EARTH - 1.0 / radius) / V.C**2
    kinematic = speed_m_s * speed_m_s / (2.0 * V.C * V.C)
    return _us_per_day(gravitational - kinematic)


def tower_gradient_ns_per_day(length_m: float = V.LENGTH_M, accel_g: float = 1.0) -> float:
    """Prow minus stern, by the equivalence principle: a L / c²."""
    return _ns_per_day(accel_g * V.G0 * length_m / V.C**2)


def chrysalis_rim_ns_per_day(radius_m: float = V.RADIUS_M, grav_g: float = 1.0) -> float:
    """Rim clock minus the hub. v² = g r, so the fractional rate is g r / 2c²."""
    return _ns_per_day(grav_g * V.G0 * radius_m / (2.0 * V.C * V.C))


def chrysalis_lead_days() -> float:
    """How much younger the passengers step off, before the solar-well correction."""
    return V.chrysalis().lead_years * 365.25


def _spin_rate(rim_radius_m: float, ring_radius_m: float, grav_g: float) -> float:
    v_rim = math.sqrt(grav_g * V.G0 * rim_radius_m)
    v_ring = v_rim * ring_radius_m / rim_radius_m
    return (v_rim * v_rim - v_ring * v_ring) / (2.0 * V.C * V.C)


def nautilus_ns_per_day(
    rim_radius_m: float = V.RADIUS_M,
    archive_radius_m: float = NAUTILUS_ARCHIVE_M,
    grav_g: float = 1.0,
) -> float:
    """Archive ring minus the living rim. The ring is inboard, so it runs fast."""
    return _ns_per_day(_spin_rate(rim_radius_m, archive_radius_m, grav_g))


def nautilus_sealed_ms(
    years: float = V.CHRYSALIS_YEARS,
    rim_radius_m: float = V.RADIUS_M,
    archive_radius_m: float = NAUTILUS_ARCHIVE_M,
) -> float:
    """A chamber sealed at launch and opened on arrival, ahead of the rim, in ms."""
    rate = _spin_rate(rim_radius_m, archive_radius_m, 1.0)
    return rate * years * V.YEAR * 1000.0


def greylock_ns_per_day(summit_m: float = GREYLOCK_SUMMIT_M, home_m: float = GREYLOCK_HOME_M) -> float:
    """g₀ Δh / c². Δh is the summit minus the Cambridge home station."""
    return _ns_per_day(V.G0 * (summit_m - home_m) / V.C**2)


def jefferson_ns_per_day(height_m: float = JEFFERSON_M) -> float:
    """Pound–Rebka: g₀ h / c² over the 22.5 m tower."""
    return _ns_per_day(V.G0 * height_m / V.C**2)


def earth_clock_terms() -> tuple[float, float, float]:
    """(solar potential at 1 AU, orbital v²/2c², Earth's own well), each a fraction."""
    solar = V.GM_SUN / (V.AU * V.C * V.C)
    v_orbit = 2.0 * math.pi * V.AU / V.YEAR
    orbital = v_orbit * v_orbit / (2.0 * V.C * V.C)
    well = V.GM_EARTH / (V.R_EARTH * V.C * V.C)
    return solar, orbital, well


_SOLAR, _ORBITAL, _WELL = earth_clock_terms()
L_C = _SOLAR + _ORBITAL          # Sun's well plus the orbit; the audit's "Sun-only"
L_B = L_C + _WELL                # full Earth-surface clock vs infinity


def solar_well_minutes(years: float = V.CHRYSALIS_YEARS, *, sun_only: bool = False) -> float:
    """Minutes an Earth clock loses to a clock at rest far from the Sun, over `years`.

    sun_only uses L_C (3.11 min in 400 yr). The full L_B gives 3.26 min, which
    the record rounds to 3.3. The component sum here is 1.55015×10⁻⁸; the IAU
    conventional L_B is 1.5505×10⁻⁸. Both give 3.26 minutes.
    """
    fraction = L_C if sun_only else L_B
    return fraction * years * V.YEAR / 60.0
