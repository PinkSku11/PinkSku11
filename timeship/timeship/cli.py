"""Command line: python -m timeship <command>

  report    the audited numbers, one block per module
  voyage    one itinerary: proxima, thousand, galactic, chrysalis, pennant
  lantern   door depth, margins, and the 1,000 ly crossing
  cradle    ISCO dilations, the Sgr A* lap, Parker
  harp      the Gott-string threshold
  wake      the warp bill, the pocket, Everett's threshold
  clocks    the ledger
"""
from __future__ import annotations

import argparse
import math

from . import clocks, cradle, harp, lantern, voyage, wake


def _voyage_line(name: str, trip: voyage.Voyage) -> str:
    return (
        f"{name}: lead {trip.lead_years:.4f} yr, ship {trip.ship_years:.4f} yr, "
        f"Earth {trip.earth_years:.4f} yr, β {trip.peak_beta:.6f}, "
        f"fuel {trip.fuel_per_tonne:.2f} t/t"
    )


def cmd_voyage(which: str) -> None:
    trips = {
        "proxima": voyage.proxima,
        "thousand": voyage.thousand_light_year,
        "galactic": voyage.galactic_centre,
        "chrysalis": voyage.chrysalis,
        "pennant": voyage.pennant,
    }
    trip = trips[which]()
    print(_voyage_line(which, trip))
    if which == "proxima":
        # 2125 + 5.87 yr falls in 2130; rounding the fraction would print 2131.
        arrived = voyage.arrival_year(trip)
        print(f"arrival AD {math.floor(arrived)} ({arrived:.2f})")


def cmd_lantern() -> None:
    prox = voyage.proxima()
    print(
        f"throat: {lantern.negative_mass_jupiters():.1f} Jupiter masses (negative) for a 2 m door"
    )
    for name, trip in (
        ("proxima", prox),
        ("galactic centre", voyage.galactic_centre()),
        ("chrysalis", voyage.chrysalis()),
    ):
        margin = lantern.margin_years(trip)
        print(f"{name}: margin {margin:.3f} yr — {lantern.chronology(margin)}")
    crossing = lantern.horizon_closed_form()
    print(
        "1,000 ly return goes critical "
        f"{crossing.earth_years_after_turnaround:.3f} Earth-years after turnaround, "
        f"{crossing.ship_years_after_turnaround:.3f} ship-years, "
        f"at {crossing.distance_ly:.1f} ly, Earth year {crossing.earth_year:.1f}"
    )


def cmd_cradle() -> None:
    for spin in (0.0, 0.9, 0.998, 0.9999):
        print(f"ISCO a={spin:<6} dt/dτ = {cradle.isco_dilation(spin):.4f}")
    minutes = cradle.ship_orbital_period_s(0.9, cradle.SGR_A_MSUN) / 60.0
    print(f"Sgr A* a=0.9 lap: {minutes:.3f} ship-minutes")
    r = cradle.isco_radius(0.9)
    tide = cradle.tidal_acceleration(cradle.SGR_A_MSUN, r, 2.0)
    wide = cradle.tidal_acceleration(cradle.SGR_A_MSUN, r, voyage.LENGTH_M) / voyage.G0
    print(f"tides at that ISCO: {tide:.3e} m/s² across 2 m, {wide:.2f} g across 58 km")
    gaia = cradle.tidal_acceleration(cradle.GAIA_BH1_MSUN, cradle.isco_radius(0.0), 2.0)
    print(f"Gaia BH1 ISCO: {gaia:.3e} m/s² across 2 m")
    lit = cradle.isco_illumination()
    print(
        f"the well is lit: {lit.solar_constants:.0f} solar constants, "
        f"plate {lit.temperature_k:.0f} K, ISCO at {lit.distance_au:.4f} AU"
    )
    infinity, earth = cradle.parker_seconds_per_year()
    print(f"Parker perihelion: {earth:.2f} s/yr vs an Earth clock ({infinity:.1f} vs infinity)")


def cmd_harp() -> None:
    print(f"μ = {harp.linear_density():.4e} kg/m")
    print(f"deficit {harp.deficit_angle():.3e} rad, γ_crit = {harp.gamma_critical():.3e}")
    print(
        f"at threshold: {harp.solar_masses_per_km():.4f} M☉/km, "
        f"{harp.solar_masses_per_au():.3e} M☉/AU"
    )


def cmd_wake() -> None:
    mass = wake.bubble_mass_kg()
    print(f"|M| = {mass:.3e} kg = {wake.observable_universes(mass):.3e} observable universes")
    print(f"van den Broeck pocket: {wake.van_den_broeck_solar_masses():.2f} M☉, still negative")
    threshold = wake.everett_threshold(wake.WARP_BETA * voyage.C)
    print(f"Everett threshold at {wake.WARP_BETA:.0f}c: {threshold / voyage.C:.1f} c")
    print(f"Hiscock wall (Hawking convention): {wake.hiscock_temperature():.3e} K")


def cmd_clocks() -> None:
    print(f"GPS {clocks.gps_microseconds_per_day():+.1f} µs/day")
    print(f"ISS {clocks.iss_microseconds_per_day():+.1f} µs/day")
    print(f"Tower gradient {clocks.tower_gradient_ns_per_day():.1f} ns/day")
    print(
        f"Chrysalis rim {clocks.chrysalis_rim_ns_per_day():.3f} ns/day, "
        f"lead {clocks.chrysalis_lead_days():.3f} days"
    )
    print(
        f"Nautilus archive {clocks.nautilus_ns_per_day():.3f} ns/day, "
        f"sealed chamber {clocks.nautilus_sealed_ms():.3f} ms"
    )
    print(f"Greylock {clocks.greylock_ns_per_day():.2f} ns/day")
    print(f"Jefferson {clocks.jefferson_ns_per_day():.2f} ns/day")
    print(
        f"Sun's well over 400 yr: {clocks.solar_well_minutes(sun_only=True):.2f} min "
        f"without Earth's own well, {clocks.solar_well_minutes():.2f} min with L_B"
    )


def cmd_report() -> None:
    for name in ("proxima", "thousand", "galactic", "chrysalis", "pennant"):
        cmd_voyage(name)
    prox = voyage.proxima()
    thrust = voyage.thrust_newton()
    power = voyage.radiated_power_w(thrust)
    print(
        f"engine: {thrust:.3e} N, {voyage.base_pressure_pa(thrust) / 1e6:.3f} MPa, "
        f"{power:.3e} W, one Sun per {voyage.ships_per_sun(power):.0f} ships"
    )
    flux = voyage.peak_proton_flux(prox.peak_gamma, prox.peak_beta)
    ice = voyage.sacrificial_ice_tonnes(voyage.PROXIMA_LY)
    coast = voyage.chrysalis()
    ice_coast = voyage.sacrificial_ice_tonnes(coast.distance_ly, mode="coast", beta=coast.peak_beta)
    print(
        f"prow: {ice / 1e9:.1f} Gt of ice on the torch, {ice_coast / 1e6:.1f} Mt on the coast, "
        f"{flux / 1e3:.1f} kW/m² peak, "
        f"1500 K re-radiates {voyage.blackbody_flux(1500) / 1e3:.0f} kW/m²"
    )
    print(
        f"pennant: {voyage.lead_days_per_earth_year(0.2):.3f} d/yr, "
        f"Doppler {voyage.doppler(0.2):.5f}, "
        f"protons {voyage.proton_mev(0.2):.2f} MeV"
    )
    flip = voyage.galactic_centre()
    print(f"CMB at the galactic flip: {voyage.cmb_temperature(flip.peak_beta):.0f} K")
    cmd_lantern()
    cmd_cradle()
    cmd_harp()
    cmd_wake()
    cmd_clocks()


def main(argv: list[str] | None = None) -> None:
    parser = argparse.ArgumentParser(prog="timeship", description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sub = parser.add_subparsers(dest="cmd", required=True)

    sub.add_parser("report", help="print the audited numbers")

    voyage_parser = sub.add_parser("voyage")
    voyage_parser.add_argument("which", choices=["proxima", "thousand", "galactic", "chrysalis", "pennant"])

    sub.add_parser("lantern")
    sub.add_parser("cradle")
    sub.add_parser("harp")
    sub.add_parser("wake")
    sub.add_parser("clocks")

    args = parser.parse_args(argv)
    if args.cmd == "report":
        cmd_report()
    elif args.cmd == "voyage":
        cmd_voyage(args.which)
    elif args.cmd == "lantern":
        cmd_lantern()
    elif args.cmd == "cradle":
        cmd_cradle()
    elif args.cmd == "harp":
        cmd_harp()
    elif args.cmd == "wake":
        cmd_wake()
    elif args.cmd == "clocks":
        cmd_clocks()
