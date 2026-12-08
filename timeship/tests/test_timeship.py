"""The 24 checks the audit could not run.

timeship-v0.1.zip never landed in the repository, so the original test module
was not recoverable. These lock the numbers that audit re-derived: the lead
table, the Lantern horizon, the Kerr orbits, the no-go ships, and the clocks
ledger. Rounding is the record's own rounding.
"""
import math

from timeship import clocks, cradle, harp, lantern, voyage, wake


# ---- voyage: kinematics, prow, cockpit -------------------------------------------------------

def test_proxima_torch_matches_units():
    trip = voyage.proxima()
    assert round(trip.lead_years, 4) == 2.3305
    assert round(trip.ship_years, 4) == 3.5421
    assert round(trip.earth_years, 4) == 5.8726
    assert round(trip.peak_beta, 4) == 0.9497
    assert round(trip.peak_beta * 1_000_000) == 949_654


def test_thousand_light_year_round_trip():
    trip = voyage.thousand_light_year()
    assert round(trip.lead_years, 2) == 1976.97
    assert round(trip.ship_years, 3) == 26.897


def test_galactic_centre():
    trip = voyage.galactic_centre()
    assert round(trip.lead_years, 1) == 25982.2
    assert round(trip.ship_years, 3) == 19.757


def test_tower_engine_bill():
    thrust = voyage.thrust_newton()
    power = voyage.radiated_power_w(thrust)
    assert round(thrust / 1e13, 3) == 2.354
    assert round(voyage.base_pressure_pa(thrust) / 1e6, 3) == 0.832
    assert round(power / 1e21, 3) == 7.056
    assert round(voyage.ships_per_sun(power)) == 54252
    assert round(voyage.proxima().fuel_per_tonne, 1) == 37.7


def test_prow_ice_and_proton_load():
    prox = voyage.proxima()
    ice_gt = voyage.sacrificial_ice_tonnes(voyage.PROXIMA_LY) / 1e9
    assert round(ice_gt) == 66
    coast = voyage.chrysalis()
    ice_mt = voyage.sacrificial_ice_tonnes(coast.distance_ly, mode="coast", beta=coast.peak_beta) / 1e6
    assert round(ice_mt, 1) == 3.4
    flux_kw = voyage.peak_proton_flux(prox.peak_gamma, prox.peak_beta) / 1e3
    assert round(flux_kw, 1) == 299.4
    assert round(voyage.blackbody_flux(1500.0) / 1e3) == 287


def test_pennant_to_alpha_centauri():
    trip = voyage.pennant()
    assert round(voyage.lead_days_per_earth_year(0.2), 3) == 7.380
    assert round(trip.earth_years, 2) == 21.85
    assert round(trip.lead_years * 12.0, 2) == 5.30
    assert round(voyage.doppler(0.2), 5) == 1.22474
    assert round(trip.peak_gamma, 5) == 1.02062
    assert round(voyage.proton_mev(0.2), 2) == 19.35


def test_mirror_theorem():
    for beta in (0.1, 0.5, 0.9, 0.999):
        assert voyage.mirror_emission_delay(voyage.LY, beta * voyage.C) > 0
    # one light-year at 0.2c: the intercepted light left 4 years after launch
    assert math.isclose(
        voyage.mirror_emission_delay(voyage.LY, 0.2 * voyage.C) / voyage.YEAR,
        4.0,
    )


def test_hyperbolic_motion_segment_boundaries():
    plan = voyage.build_plan(voyage.PROXIMA_LY, accel_g=1.0, legs=1)
    end = voyage.state_at(plan, plan.total_tau_s)
    t_expected = 2.0 * (voyage.C / plan.accel_m_s2) * math.sinh(plan.rapidity)
    assert abs(end.t - t_expected) / t_expected < 6e-16
    assert abs(end.x - plan.distance_m) / plan.distance_m < 1e-12
    assert abs(end.beta) < 1e-12
    # one advance() over a whole boost matches state_at at that boundary
    mid = voyage.advance(voyage.state_at(plan, 0.0), plan.boost_tau_s, plan.accel_m_s2)
    at_flip = voyage.state_at(plan, plan.boost_tau_s)
    assert abs(mid.t - at_flip.t) / at_flip.t < 6e-16
    assert abs(mid.beta - voyage.proxima().peak_beta) / voyage.proxima().peak_beta < 1e-12
    # the return leg points the other way, and the ship is home at the end
    home = voyage.build_plan(voyage.THOUSAND_LY, accel_g=1.0, legs=2)
    inbound = voyage.state_at(home, 2.5 * home.boost_tau_s)
    assert inbound.beta < 0.0
    assert inbound.x < home.distance_m
    arrived = voyage.state_at(home, home.total_tau_s)
    assert abs(arrived.x) / home.distance_m < 1e-9
    assert abs(arrived.beta) < 1e-9


def test_photon_rocket_fuel_readout():
    trip = voyage.proxima()
    assert math.isclose(trip.fuel_per_tonne, math.exp(trip.boosts * trip.rapidity) - 1.0)
    remaining = voyage.fuel_fraction_remaining(trip.rapidity * voyage.C / voyage.G0, voyage.G0)
    assert math.isclose(remaining, math.exp(-trip.rapidity))
    assert math.isclose(math.exp(-trip.boosts * trip.rapidity), 1.0 / trip.mass_ratio)


def test_doppler_cmb_aberration_and_photometry():
    flip = voyage.galactic_centre()
    assert round(voyage.cmb_temperature(flip.peak_beta)) == 73157
    beta, mu = 0.8, 0.3
    step = 1e-6
    jacobian = (
        voyage.aberration_cosine(mu + step, beta) - voyage.aberration_cosine(mu - step, beta)
    ) / (2.0 * step)
    assert abs(jacobian - 1.0 / voyage.doppler(beta, mu) ** 2) < 1e-8
    factor = voyage.doppler(flip.peak_beta)
    assert voyage.point_star_brightening(factor) == factor ** 2
    assert voyage.sky_brightening(factor) == factor ** 4


def test_proxima_arrival_year():
    assert math.floor(voyage.arrival_year(voyage.proxima())) == 2130


# ---- lantern -----------------------------------------------------------------------------------

def test_lantern_one_way_margins():
    assert round(lantern.margin_years(voyage.proxima()), 3) == 1.916
    assert round(lantern.margin_years(voyage.galactic_centre()), 3) == 17.820
    assert round(lantern.margin_years(voyage.chrysalis()), 3) == 4.206
    assert round(lantern.negative_mass_jupiters(), 1) == 1.4
    assert lantern.chronology(1.916).startswith("No closed timelike curve")
    assert lantern.chronology(lantern.margin_years(voyage.thousand_light_year())).startswith("Closed")


def test_lantern_return_goes_critical():
    closed = lantern.horizon_closed_form()
    assert abs(closed.closed_form_residual) < 1e-8
    assert round(closed.earth_years_after_turnaround, 3) == 7.542
    assert round(closed.ship_years_after_turnaround, 3) == 2.663
    assert round(closed.distance_ly, 1) == 993.4
    assert round(closed.earth_year, 1) == 1009.5
    integrated = lantern.horizon_integrate()
    assert abs(integrated.ship_years_after_turnaround - closed.ship_years_after_turnaround) < 1e-3
    assert abs(integrated.distance_ly - closed.distance_ly) < 1e-2


# ---- cradle ------------------------------------------------------------------------------------

def test_kerr_isco_dilation():
    assert round(cradle.isco_dilation(0.0), 4) == 1.4142
    assert round(cradle.isco_dilation(0.9), 4) == 2.6964
    assert round(cradle.isco_dilation(0.998), 3) == 10.791
    assert round(cradle.isco_dilation(0.9999), 2) == 30.52


def test_sgr_a_lap_tides_and_gaia_bh1():
    minutes = cradle.ship_orbital_period_s(0.9, cradle.SGR_A_MSUN) / 60.0
    assert round(minutes, 3) == 3.649
    radius = cradle.isco_radius(0.9)
    across_two_metres = cradle.tidal_acceleration(cradle.SGR_A_MSUN, radius, 2.0)
    assert round(across_two_metres * 1e4, 2) == 7.13
    across_the_hull = cradle.tidal_acceleration(cradle.SGR_A_MSUN, radius, voyage.LENGTH_M) / voyage.G0
    assert round(across_the_hull, 2) == 2.11
    assert round(cradle.geometric_radius_m(radius, cradle.SGR_A_MSUN) / voyage.AU, 4) == 0.0985
    gaia = cradle.tidal_acceleration(cradle.GAIA_BH1_MSUN, cradle.isco_radius(0.0), 2.0)
    assert round(gaia / 1e6, 2) == 8.28


def test_dilation_at_ten_m():
    # the quoted 1.18 is the prograde a = 0.9 orbit, not the Schwarzschild one
    assert round(cradle.orbital_dilation(10.0, 0.9), 4) == 1.1821


def test_parker_perihelion():
    versus_infinity, versus_earth = cradle.parker_seconds_per_year()
    assert round(versus_infinity, 1) == 13.2
    # 6.9e6 km and 192 km/s land 0.02 s/yr from the audit's 12.72; both
    # subtract the same L_B from the infinity rate.
    assert abs(versus_earth - 12.72) < 0.03
    assert abs((versus_infinity - versus_earth) - clocks.L_B * voyage.YEAR) < 1e-6


def test_the_well_is_lit():
    isco = cradle.isco_illumination()
    at_ten = cradle.illumination_at_radius(10.0)
    assert abs(isco.luminosity_suns - 262) < 1.5
    assert abs(isco.solar_constants - 27_000) < 150
    assert abs(at_ten.solar_constants - 1_450) < 30
    assert abs(isco.temperature_k - 5_000) < 80
    geometric = (10.0 / cradle.isco_radius(0.9)) ** 2
    assert math.isclose(isco.solar_constants / at_ten.solar_constants, geometric, rel_tol=1e-9)
    assert round(isco.distance_au, 4) == 0.0985


# ---- harp, wake --------------------------------------------------------------------------------

def test_harp_gott_strings():
    assert round(harp.linear_density() / 1e20, 4) == 1.3466
    assert round(harp.deficit_angle() / 1e-6, 3) == 2.513
    assert round(harp.gamma_critical() / 1e5, 3) == 7.958
    assert round(harp.solar_masses_per_km(), 4) == 0.0539
    assert round(harp.solar_masses_per_au() / 1e6, 2) == 8.06


def test_wake_pfenning_ford():
    mass = wake.bubble_mass_kg()
    assert wake.pfenning_ford_energy(wake.BUBBLE_RADIUS_M, wake.wall_thickness(), wake.WARP_BETA * voyage.C) < 0
    assert round(mass / 1e64, 2) == 6.94
    assert round(wake.observable_universes(mass) / 1e11, 2) == 4.63


def test_wake_broeck_pocket_and_everett():
    assert round(wake.van_den_broeck_solar_masses(), 2) == 3.49
    warp = wake.WARP_BETA * voyage.C
    assert math.isclose(wake.everett_threshold(warp), 0.1 * voyage.C)
    assert wake.boosted_time_sign(0.09 * voyage.C, warp) == 1
    assert wake.boosted_time_sign(0.11 * voyage.C, warp) == -1


def test_hiscock_wall_temperature():
    hawking = wake.hiscock_temperature()
    plain = wake.hiscock_temperature(hawking=False)
    assert abs(hawking - 2.25e29) / 2.25e29 < 0.003
    assert math.isclose(plain / hawking, 2.0 * math.pi)


# ---- clocks ------------------------------------------------------------------------------------

def test_clocks_ledger():
    assert round(clocks.gps_microseconds_per_day(), 1) == 38.6
    assert round(clocks.iss_microseconds_per_day(), 1) == -24.5
    assert round(clocks.tower_gradient_ns_per_day(), 1) == 546.8
    assert round(clocks.chrysalis_rim_ns_per_day(), 3) == 14.141
    assert round(clocks.chrysalis_lead_days(), 3) == 8.162
    assert round(clocks.nautilus_ns_per_day(), 3) == 7.856
    assert round(clocks.nautilus_sealed_ms(), 3) == 1.148


def test_greylock_jefferson_and_solar_well():
    assert round(clocks.greylock_ns_per_day(), 2) == 9.96
    assert round(clocks.jefferson_ns_per_day(), 2) == 0.21
    assert round(clocks.solar_well_minutes(sun_only=True), 2) == 3.11
    assert round(clocks.solar_well_minutes(), 2) == 3.26
    # component sum is 1.55015e-8; the IAU conventional value quoted in the audit is 1.5505e-8
    assert abs(clocks.L_B - 1.5505e-8) < 4e-12
