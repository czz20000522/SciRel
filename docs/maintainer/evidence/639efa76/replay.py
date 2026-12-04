"""Reproduce independent comparisons on the identified SciReL wheel. Input: path to the wheel."""

import hashlib
import json
import math
import sys
from pathlib import Path

wheel = Path(sys.argv[1]).resolve()
sha = hashlib.sha256(wheel.read_bytes()).hexdigest()
if sha != "c264cb0897551b830b4bb68b86522507f6d1aad2827f571ac2de6284f957143e":
    raise SystemExit("The wheel differs from the reviewed version.")

sys.path.insert(0, str(wheel))
import numpy as np
import scipy
import scirel
from scirel.collisions import evaluate_janev_electron_impact_ionization_rate as ionization
from scirel.diagnostics import compute_firehose_mirror_margins, compute_pointwise_firehose_margin
from scirel.kinetic import (
    evaluate_h_saha_equilibrium_population,
    solve_relativistic_codrift_spectrum,
)
from scirel.numerics.basis import SecondClampedCubicSpline

if not Path(scirel.__file__).is_relative_to(wheel):
    raise SystemExit("The imported library is not the reviewed wheel.")

rows = []


def compare(claim, asset, inputs, expected, observed, *, rtol=2e-12, atol=0.0, context=""):
    a = np.asarray(expected, dtype=float)
    b = np.asarray(observed, dtype=float)
    if a.shape != b.shape:
        raise ValueError(f"{claim}: incompatible shapes")
    rows.append(
        dict(
            claim=claim,
            asset_id="scirel." + asset,
            inputs=inputs,
            expected=a.tolist(),
            observed=b.tolist(),
            rtol=rtol,
            atol=atol,
            outcome="pass" if np.allclose(a, b, rtol=rtol, atol=atol) else "fail",
            context=context,
        )
    )


# HYDHEL H.2, printed pp. 109/122. The last column in each tuple is the
# printed rate at the printed Tmin, converted from cm^3/s to m^3/s.
tables = {
    "H": (
        [
            -32.71396786375,
            13.53655609057,
            -5.739328757388,
            1.563154982022,
            -0.2877056004391,
            0.03482559773737,
            -0.002631976175590,
            0.0001119543953861,
            -0.000002039149852002,
        ],
        7.22e-18,
    ),
    "H2": (
        [
            -35.68640293666,
            17.33468989961,
            -7.767469363538,
            2.211579405415,
            -0.4169840174384,
            0.05088289820867,
            -0.003832737518325,
            0.0001612863120371,
            -0.000002893391904431,
        ],
        2.34e-18,
    ),
}
for species, (coefficients, printed_at_2) in tables.items():
    temps = [2.0, 10.0, 150.0]
    expected = [
        math.exp(math.fsum(c * math.log(t) ** i for i, c in enumerate(coefficients))) * 1e-6
        for t in temps
    ]
    observed = ionization(temps, species)
    asset = "collisions.janev-electron-impact-ionization-rate"
    compare("hydhel-polynomial-" + species, asset, {"Te_eV": temps}, expected, observed)
    # Deliberately compare only the displayed three significant digits. This
    # records a disagreement with the printed value, not a physical error bound.
    compare(
        "hydhel-printed-Tmin-" + species,
        asset,
        {"Te_eV": 2},
        printed_at_2,
        observed[0],
        rtol=0,
        atol=0.005e-18,
        context="half the last printed digit",
    )

# SI with explicitly chosen permeability. At B=1 T the tension is exactly 1 Pa.
asset = "diagnostics.pointwise-firehose-margin"
pp = [1.5, 2.0, 3.0]
pt = [1.0, 1.0, 1.0]
field = [1.0, 1.0, 1.0]
inputs = dict(p_parallel=pp, p_perp=pt, B=field, mu0=1.0)
compare(
    "firehose-signs",
    asset,
    inputs,
    [0.5, 0.0, -1.0],
    compute_pointwise_firehose_margin(pp, pt, field, mu0=1.0).firehose_margin,
)
# Same fixed-flux class f(E,mu) per row, changing T_perp/T_parallel
# between cases. Here p_perp=1 Pa and B=1 T give beta_perp=2.
for ratio in [1.0, 1.5, 2.0]:
    slope = 2 * (1 - ratio)
    result = compute_firehose_mirror_margins([1 / ratio], [1.0], [1.0], mu0=1.0, dp_perp_dB=[slope])
    compare(
        "mirror-strict-threshold-" + str(ratio),
        "diagnostics.firehose-mirror-margins",
        {"p_parallel": 1 / ratio, "p_perp": 1.0, "B": 1.0, "mu0": 1.0, "dp_perp_dB": slope},
        [1 - 2 * (ratio - 1), float(ratio < 1.5)],
        [result.mirror_margin[0], float(result.mirror_stable)],
    )

# CODATA electron mass, exact SI definitions of h and e. Hydrogenic Rydberg
# at infinite nuclear mass to isolate the rounding in both historical constants.
h, e, me = 6.62607015e-34, 1.602176634e-19, 9.1093837139e-31
coefficient = (h / math.sqrt(2 * math.pi * me * e)) ** 3
for n, temp, density in [(1, 10.0, 1e19), (2, 2.0, 3e18), (3, 5.0, 1e18)]:
    predicted = (
        density**2 * coefficient * n**2 * math.exp(13.60569312299 / (n * n * temp)) / temp**1.5
    )
    observed_population = evaluate_h_saha_equilibrium_population([density], [temp], n)[0]
    compare(
        "saha-level-" + str(n),
        "kinetic.hydrogen-saha-equilibrium-population",
        {"n": n, "Te_eV": temp, "ne_m3": density},
        predicted,
        observed_population,
        rtol=0.001,
        context="0.1% accommodates the rounded historical prefactor at these inputs",
    )

# Exact cubic on irregular knots. R=1, m=2: 1*(1-m^2)*5 + (9-m^2)*3=0.
x = np.array([0.0, 1 / 8, 3 / 8, 3 / 4, 1.0])
s = SecondClampedCubicSpline(x, 5 * x + 3 * x**3, m=2)
q = np.array([0.0, 1 / 16, 1 / 4, 1 / 2, 7 / 8, 1.0])
for order, expected in enumerate([5 * q + 3 * q**3, 5 + 9 * q**2, 18 * q]):
    compare(
        "spline-cubic-derivative-" + str(order),
        "numerics.second-clamped-cubic-spline",
        {"x": x.tolist(), "m": 2, "query": q.tolist(), "deriv": order},
        expected,
        s(q, deriv=order),
        atol=1e-12,
        context="float64 on the specified grid",
    )

# Cold symmetric pair plasma. At k=0 with equal parallel drift, density rows
# vanish at nonzero frequency. Two transverse polarisations share the root
# sqrt(Omega^2/gamma^2 + 2*wp^2/gamma), one longitudinal pair sqrt(2/gamma^3).
for rel in [False, True]:
    v = 0.6
    species = [
        dict(
            q=charge,
            m=1,
            n0=1,
            v0=[0.0, 0.0, v],
            cs_parallel=0.0,
            cs_perp=0.0,
            gamma_pressure=1,
            grad_log_n=[0.0, 0.0],
        )
        for charge in [-1.0, 1.0]
    ]
    case = dict(
        constants=dict(c=1, B0=1, epsilon0=1, mu0=1),
        species=species,
        k=[[0.0, 0.0, 0.0]],
        relativistic=rel,
        collision_matrix="zero",
    )
    result = solve_relativistic_codrift_spectrum(case)["spectra"][0]["real_order"]
    gamma = 1 / math.sqrt(1 - v * v) if rel else 1.0
    transverse = math.sqrt(1 / gamma**2 + 2 / gamma)
    longitudinal = math.sqrt(2 / gamma**3)
    expected = sorted(
        [-transverse] * 2 + [-longitudinal] + [0.0] * 8 + [longitudinal] + [transverse] * 2
    )
    compare(
        "cold-pair-k0-" + str(rel),
        "kinetic.relativistic-codrift-generalized-spectrum",
        case,
        expected,
        sorted(w[0] for w in result),
        atol=1e-12,
    )
    compare(
        "cold-pair-imaginary-" + str(rel),
        "kinetic.relativistic-codrift-generalized-spectrum",
        {"same_case": "cold-pair-k0-" + str(rel)},
        [0.0] * 14,
        [w[1] for w in result],
        atol=1e-12,
    )


# Xie Eqs. (1)-(4), direct vector form in the zero-flow equal-mass case.
# Form the derivative of the gyrotropic pressure tensor, then take its
# divergence. This retains one rotation contribution in the z force.
def paper_rhs(state, kvec, cspar, csperp, mirror_correction):
    b0 = np.array([0.0, 0.0, 1.0])
    electric, magnetic = state[8:11], state[11:14]
    dbhat = magnetic - b0 * np.dot(b0, magnetic)
    current = np.zeros(3, dtype=complex)
    rates = []
    for offset, charge in [(0, -1.0), (4, 1.0)]:
        dn, velocity = state[offset], state[offset + 1 : offset + 4]
        pressure = dn * (csperp**2 * np.eye(3) + (cspar**2 - csperp**2) * np.outer(b0, b0))
        pressure += (cspar**2 - csperp**2) * (np.outer(dbhat, b0) + np.outer(b0, dbhat))
        if mirror_correction:
            # Xie section 3.2, immediately before Eq. (9): double only M[vz, Bx].
            pressure[2, 0] += (cspar**2 - csperp**2) * dbhat[0]
        rates.extend(
            [
                -1j * np.dot(kvec, velocity),
                *(charge * (electric + np.cross(velocity, b0)) - 1j * pressure @ kvec),
            ]
        )
        current += charge * velocity
    rates.extend(1j * np.cross(kvec, magnetic) - current)
    rates.extend(-1j * np.cross(kvec, electric))
    return rates


for cspar, csperp, corrected in [(0.2, 0.2, False), (0.4, 0.2, False), (0.4, 0.2, True)]:
    kvec = np.array([0.6, 0.0, 0.8])
    case = dict(
        constants=dict(c=1, B0=1, epsilon0=1, mu0=1),
        k=[kvec.tolist()],
        species=[
            dict(
                q=q,
                m=1,
                n0=1,
                v0=[0.0, 0.0, 0.0],
                cs_parallel=cspar,
                cs_perp=csperp,
                gamma_pressure=1,
                grad_log_n=[0.0, 0.0],
            )
            for q in [-1.0, 1.0]
        ],
        relativistic=True,
        collision_matrix="zero",
    )
    rhs = np.column_stack(
        [paper_rhs(u, kvec, cspar, csperp, corrected) for u in np.eye(14, dtype=complex)]
    )
    frequencies = 1j * np.linalg.eigvals(rhs)
    calc = np.array(solve_relativistic_codrift_spectrum(case)["spectra"][0]["real_order"])
    observed = calc[:, 0] + 1j * calc[:, 1]
    from scipy.optimize import linear_sum_assignment

    pairs = linear_sum_assignment(np.abs(frequencies[:, None] - observed[None, :]))
    idx = np.argsort(frequencies[pairs[0]].real)
    expected = frequencies[pairs[0]][idx]
    matched = observed[pairs[1]][idx]
    compare(
        "xie-oblique-"
        + ("isotropic" if cspar == csperp else "anisotropic")
        + ("-corrected" if corrected else "-base"),
        "kinetic.relativistic-codrift-generalized-spectrum",
        case,
        np.column_stack((expected.real, expected.imag)),
        np.column_stack((matched.real, matched.imag)),
        atol=1e-10,
        context="absolute roundoff allowance for O(1) normalized frequencies; matched complex roots",
    )

print(
    json.dumps(
        {
            "wheel_sha256": sha,
            "python": sys.version.split()[0],
            "numpy": np.__version__,
            "scipy": scipy.__version__,
            "rows": rows,
        },
        indent=2,
        ensure_ascii=False,
    )
)
