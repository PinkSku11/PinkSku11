"""Torch and coast kinematics, the prow, and the cockpit's hyperbolic motion.

Constants are the Chrysalis workbook's Constants sheet (CODATA 2018 / IAU 2015).
The other modules import them from here so one G and one year feed every bill.

A torch leg accelerates at constant proper acceleration to the midpoint and
brakes at the same acceleration. A coast leg holds β and ignores the burn.
The photon-rocket mass ratio is exp(n φ / β_e): β_e = 1 is the floor on the
fuel bill, and the cockpit's fuel readout exp(−aτ/c) is that rocket, one boost
at a time. The log line exp(n φ) − 1 is the fuel per tonne of dry ship.
"""
from __future__ import annotations

import math
from dataclasses import dataclass

# ---- workbook constants -------------------------------------------------------
C = 299_792_458.0                 # m/s, SI exact
G0 = 9.80665                      # m/s², standard gravity
G = 6.6743e-11                    # m³ kg⁻¹ s⁻², CODATA 2018
DAY = 86_400.0                    # s
YEAR = 365.25 * DAY               # Julian year, IAU
LY = C * YEAR                     # m
AU = 149_597_870_700.0            # m, IAU 2012
GM_SUN = 1.32712440018e20         # m³/s², IAU 2015
GM_EARTH = 398_600_441_800_000.0  # m³/s², IAU 2015
R_EARTH = 6_378_100.0             # m, IAU 2015 nominal
M_EARTH = 5.9722e24               # kg
M_JUPITER = 1.8982e27             # kg
L_SUN = 3.828e26                  # W, IAU 2015 nominal
M_P = 1.67262192369e-27           # kg, CODATA 2018
EV = 1.602176634e-19              # J, SI exact
SIGMA = 5.670374419e-8            # W m⁻² K⁻⁴, CODATA 2018
H = 6.62607015e-34                # J·s, SI exact
HBAR = H / (2.0 * math.pi)
K_B = 1.380649e-23                # J/K, SI exact
R_SUN = 695_700_000.0             # m, IAU 2015 nominal
M_SUN = GM_SUN / G                # kg

# ---- the ship, as drawn (Chrysalis sheet / Tower inputs) ---------------------
PROXIMA_LY = 4.2465
GALACTIC_LY = 26_000.0
ACEN_LY = 4.37                    # α Cen AB; Proxima is PROXIMA_LY
THOUSAND_LY = 1_000.0
RADIUS_M = 3_000.0                # nose / footprint
LENGTH_M = 58_000.0               # the tower
DRY_MASS_KG = 2.4e12              # 2.4 billion tonnes
N_ISM = 1.0                       # H atoms per cm³
ICE_LATENT_J_KG = 2.83e6          # sublimation, Tower input
LAUNCH_YEAR = 2125
BOARDING_AGE = 25.0
CHRYSALIS_DISTANCE_M = 40e15      # 40 trillion km, as reported
CHRYSALIS_YEARS = 400.0
CHRYSALIS_EXHAUST_BETA = 0.0333   # Daedalus-class D–³He
T_CMB = 2.7255                    # K. Fixsen's 2.72548 K gives 73,156 K at the
                                  # galactic flip; 2.7255 K gives the audited 73,157 K.
# Parker final-orbit figures quoted with the 13.2 s/yr line (≈6.9 million km, ≈192 km/s).
PARKER_PERIHELION_M = 6.9e9
PARKER_SPEED_M_S = 192_000.0


@dataclass(frozen=True)
class Voyage:
    """One row of the lead table."""
    mode: str
    distance_ly: float
    legs: int
    ship_years: float
    earth_years: float
    lead_years: float
    peak_beta: float
    peak_gamma: float
    rapidity: float          # φ per boost
    boosts: int
    mass_ratio: float        # M₀/M₁
    fuel_per_tonne: float    # (M₀/M₁ − 1), tonnes of fuel per tonne of dry ship
    light_time_years: float  # final separation from Earth, in years


def _gamma(beta: float) -> float:
    return 1.0 / math.sqrt(1.0 - beta * beta)


def evaluate(
    distance_ly: float,
    *,
    mode: str = "torch",
    accel_g: float = 1.0,
    beta: float | None = None,
    legs: int = 1,
    exhaust_beta: float = 1.0,
) -> Voyage:
    """Ship time, Earth time, lead, peak speed and the photon-rocket bill.

    Torch: x = a (d/2) / c², φ = acosh(1 + x), τ_leg = 2 (c/a) φ,
    t_leg = 2 (c/a) sinh φ, β_max = tanh φ, γ_max = 1 + x.
    Coast: φ = atanh β, t = d/v, τ = t/γ. Acceleration phases are ignored.
    Mass ratio per boost is exp(φ / β_e); there are two boosts per leg.
    """
    if legs < 1:
        raise ValueError("legs must be at least 1")
    if exhaust_beta <= 0.0 or exhaust_beta > 1.0:
        raise ValueError("exhaust β must be in (0, 1]")
    if mode == "torch":
        if accel_g <= 0.0:
            raise ValueError("a torch needs positive proper acceleration")
        a = accel_g * G0
        x = a * (distance_ly * LY / 2.0) / C**2
        phi = math.acosh(1.0 + x)
        years_per = (C / a) / YEAR
        ship_leg = 2.0 * years_per * phi
        earth_leg = 2.0 * years_per * math.sinh(phi)
        peak_beta = math.tanh(phi)
        peak_gamma = math.cosh(phi)
    elif mode == "coast":
        if beta is None or not 0.0 < beta < 1.0:
            raise ValueError("a coast needs a cruise β between 0 and 1")
        phi = math.atanh(beta)
        peak_beta = beta
        peak_gamma = _gamma(beta)
        earth_leg = distance_ly / beta
        ship_leg = earth_leg / peak_gamma
    else:
        raise ValueError("mode must be 'torch' or 'coast'")
    boosts = 2 * legs
    ratio = math.exp(boosts * phi / exhaust_beta)
    separation = distance_ly if legs % 2 == 1 else 0.0
    return Voyage(
        mode=mode,
        distance_ly=distance_ly,
        legs=legs,
        ship_years=legs * ship_leg,
        earth_years=legs * earth_leg,
        lead_years=legs * (earth_leg - ship_leg),
        peak_beta=peak_beta,
        peak_gamma=peak_gamma,
        rapidity=phi,
        boosts=boosts,
        mass_ratio=ratio,
        fuel_per_tonne=ratio - 1.0,
        light_time_years=separation,
    )


def proxima() -> Voyage:
    """1 g torch to Proxima, one way, braking at the far end."""
    return evaluate(PROXIMA_LY, mode="torch", accel_g=1.0, legs=1)


def thousand_light_year() -> Voyage:
    """1 g, 1,000 ly out and back. The mouth comes home."""
    return evaluate(THOUSAND_LY, mode="torch", accel_g=1.0, legs=2)


def galactic_centre() -> Voyage:
    """1 g to the galactic centre, one way."""
    return evaluate(GALACTIC_LY, mode="torch", accel_g=1.0, legs=1)


def chrysalis() -> Voyage:
    """The ship as drawn: 40 trillion km in 400 Earth years, ~0.0106 c."""
    beta = (CHRYSALIS_DISTANCE_M / (CHRYSALIS_YEARS * YEAR)) / C
    return evaluate(
        CHRYSALIS_DISTANCE_M / LY,
        mode="coast",
        beta=beta,
        legs=1,
        exhaust_beta=CHRYSALIS_EXHAUST_BETA,
    )


def pennant(distance_ly: float = ACEN_LY, beta: float = 0.2) -> Voyage:
    """A laser-sail coast. α Cen AB is 4.37 ly; Proxima is the torch's target."""
    return evaluate(distance_ly, mode="coast", beta=beta, legs=1)


def lead_days_per_earth_year(beta: float) -> float:
    """How many days a cruise clock falls behind Earth, per Earth year."""
    return (1.0 - 1.0 / _gamma(beta)) * 365.25


def proton_mev(beta: float) -> float:
    """Kinetic energy of an interstellar proton meeting the ship, in MeV."""
    return (_gamma(beta) - 1.0) * M_P * C * C / EV / 1e6


def mirror_emission_delay(distance_m: float, speed_m_s: float) -> float:
    """Seconds after launch when the light the ship meets at `distance_m` was emitted.

    t_emit = D/v − D/c. Positive for every v < c: a sub-light ship only ever
    intercepts light that left Earth after the ship did.
    """
    if not 0.0 < speed_m_s < C:
        raise ValueError("speed must be between 0 and c")
    return distance_m / speed_m_s - distance_m / C


def doppler(beta: float, cos_theta: float = 1.0) -> float:
    """D = γ (1 + β cos θ).

    cos θ = +1 looks forward: oncoming CMB is blueshifted by D, and a signal
    from home (a receding source) is redshifted by the same factor. Head-on
    at β = 0.2 this is 1.22474; at the galactic flip D = exp(φ).
    """
    return _gamma(beta) * (1.0 + beta * cos_theta)


def aberration_cosine(cos_theta: float, beta: float) -> float:
    """cos θ′ = (cos θ + β) / (1 + β cos θ), the forward-beamed sky."""
    return (cos_theta + beta) / (1.0 + beta * cos_theta)


def aberration_jacobian(cos_theta: float, beta: float) -> float:
    """d cos θ′ / d cos θ = 1/D². The sky's solid angle compresses by D²."""
    return 1.0 / doppler(beta, cos_theta) ** 2


def point_star_brightening(doppler_factor: float) -> float:
    """A point star's flux scales as D² (aberration of its solid angle)."""
    return doppler_factor ** 2


def sky_brightening(doppler_factor: float) -> float:
    """Extended surface brightness scales as D⁴, from I_ν / ν³ being invariant."""
    return doppler_factor ** 4


def cmb_temperature(beta: float, t_rest: float = T_CMB) -> float:
    """Forward-sky CMB temperature at cruise speed β."""
    return t_rest * doppler(beta)


def arrival_year(trip: Voyage, launch_year: float = LAUNCH_YEAR) -> float:
    """Earth-calendar year of arrival. Proxima's torch lands in 2130."""
    return launch_year + trip.earth_years


# ---- the tower's engine and the prow -----------------------------------------

def thrust_newton(dry_mass_kg: float = DRY_MASS_KG, accel_g: float = 1.0) -> float:
    """Thrust at dry mass: the building's weight under its own acceleration."""
    return dry_mass_kg * accel_g * G0


def base_pressure_pa(thrust_n: float | None = None, radius_m: float = RADIUS_M) -> float:
    if thrust_n is None:
        thrust_n = thrust_newton()
    return thrust_n / (math.pi * radius_m ** 2)


def radiated_power_w(thrust_n: float | None = None) -> float:
    """A perfect photon rocket radiates F·c."""
    if thrust_n is None:
        thrust_n = thrust_newton()
    return thrust_n * C


def ships_per_sun(power_w: float | None = None) -> float:
    if power_w is None:
        power_w = radiated_power_w()
    return L_SUN / power_w


def peak_proton_flux(gamma: float, beta: float, n_per_cm3: float = N_ISM) -> float:
    """W/m² on the nose at peak speed. Ship-frame density is γ n.

    γ n · v · (γ − 1) m_p c². The γ on the density is the correction that
    turns ~100 kW/m² into ~300 kW/m².
    """
    n = n_per_cm3 * 1e6
    return gamma * n * (beta * C) * (gamma - 1.0) * M_P * C * C


def blackbody_flux(temperature_k: float) -> float:
    """σ T⁴, W/m², one-sided."""
    return SIGMA * temperature_k ** 4


def equilibrium_temperature(flux_w_m2: float) -> float:
    """Temperature of a one-sided black plate that re-radiates `flux_w_m2`."""
    return (flux_w_m2 / SIGMA) ** 0.25


def sacrificial_ice_tonnes(
    distance_ly: float,
    *,
    mode: str = "torch",
    accel_g: float = 1.0,
    beta: float | None = None,
    legs: int = 1,
    radius_m: float = RADIUS_M,
    n_per_cm3: float = N_ISM,
    latent_j_kg: float = ICE_LATENT_J_KG,
) -> float:
    """Ice sublimated if every joule deposited in the prow goes into latent heat.

    Torch: γ − 1 = a x / c² on each half, so ∫(γ−1) dx over a leg is a d² / 4 c²
    and the c² cancels against the rest energy, leaving n m_p a d² / 4 per leg.
    Coast: (γ − 1) is constant over the distance.
    """
    n = n_per_cm3 * 1e6
    d = distance_ly * LY
    if mode == "torch":
        energy_per_m2 = n * M_P * (accel_g * G0) * d * d / 4.0 * legs
    elif mode == "coast":
        if beta is None:
            raise ValueError("a coast prow needs β")
        energy_per_m2 = n * M_P * C * C * (_gamma(beta) - 1.0) * d * legs
    else:
        raise ValueError("mode must be 'torch' or 'coast'")
    area = math.pi * radius_m ** 2
    return energy_per_m2 * area / latent_j_kg / 1000.0


def fuel_fraction_remaining(tau_s: float, accel_m_s2: float) -> float:
    """Photon rocket: mass still aboard over mass at the start of this boost.

    exp(−a τ / c). After a boost of rapidity φ this is exp(−φ), and after n
    such boosts the dry ship is 1/exp(n φ) of the departure mass.
    """
    return math.exp(-accel_m_s2 * tau_s / C)


# ---- hyperbolic motion: the cockpit's advance / build_plan / state_at --------

@dataclass(frozen=True)
class Segment:
    """Constant proper acceleration for a stretch of proper time.

    `alpha` is dφ/dτ · c, signed in the Earth frame: positive increases the
    outward rapidity. The return leg is negative.
    """
    alpha: float   # m/s²
    tau: float     # proper duration, s


@dataclass(frozen=True)
class State:
    tau: float     # proper time since launch, s
    t: float       # coordinate time, s
    x: float       # distance from Earth, m
    phi: float     # rapidity, signed
    beta: float
    gamma: float


@dataclass(frozen=True)
class Plan:
    segments: tuple[Segment, ...]
    distance_m: float
    accel_m_s2: float
    rapidity: float
    boost_tau_s: float

    @property
    def total_tau_s(self) -> float:
        return sum(seg.tau for seg in self.segments)


def advance(state: State, dtau: float, alpha: float) -> State:
    """One closed-form step of hyperbolic motion at proper acceleration `alpha`.

    φ = φ₀ + (α/c) Δτ, and for α ≠ 0
        c Δt = (c²/α) (sinh φ − sinh φ₀),
        Δx   = (c²/α) (cosh φ − cosh φ₀).
    α = 0 coasts at the rapidity it arrived with.
    """
    if dtau < 0.0:
        raise ValueError("proper time steps forward")
    phi = state.phi + alpha * dtau / C
    if alpha == 0.0:
        t = state.t + dtau * math.cosh(state.phi)
        x = state.x + C * dtau * math.sinh(state.phi)
    else:
        t = state.t + (C / alpha) * (math.sinh(phi) - math.sinh(state.phi))
        x = state.x + (C * C / alpha) * (math.cosh(phi) - math.cosh(state.phi))
    return State(state.tau + dtau, t, x, phi, math.tanh(phi), math.cosh(phi))


def _origin() -> State:
    return State(0.0, 0.0, 0.0, 0.0, 0.0, 1.0)


def build_plan(distance_ly: float, accel_g: float = 1.0, legs: int = 1) -> Plan:
    """Accel/brake segments for a 1 g-class torch.

    An outbound leg is (+a, −a): rapidity rises to φ and falls back to rest
    at the destination. A return leg is (−a, +a), so β is negative on the
    way home and the simultaneity slope tilts the other way.
    """
    if legs < 1:
        raise ValueError("legs must be at least 1")
    if accel_g <= 0.0:
        raise ValueError("a torch plan needs positive acceleration")
    a = accel_g * G0
    distance_m = distance_ly * LY
    phi = math.acosh(1.0 + a * (distance_m / 2.0) / C**2)
    tau_boost = phi * C / a
    segments: list[Segment] = []
    for leg in range(legs):
        sign = 1.0 if leg % 2 == 0 else -1.0
        segments.append(Segment(sign * a, tau_boost))
        segments.append(Segment(-sign * a, tau_boost))
    return Plan(tuple(segments), distance_m, a, phi, tau_boost)


def state_at(plan: Plan, tau: float) -> State:
    """State at proper time `tau` seconds after launch.

    Walks the plan with `advance`. Proper time past the last burn coasts at
    the final rapidity (at rest, for a plan that brakes).
    """
    if tau < 0.0:
        raise ValueError("proper time is measured from launch")
    state = _origin()
    left = tau
    for seg in plan.segments:
        if left <= 0.0:
            break
        step = seg.tau if left >= seg.tau else left
        state = advance(state, step, seg.alpha)
        left -= step
    if left > 0.0:
        state = advance(state, left, 0.0)
    return state
