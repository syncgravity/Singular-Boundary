#!/usr/bin/env python3
"""Check Paper 4 section 15 against the closed form of its own string zeta.

zeta_L(s) = 1 / D(s),  D(s) = 1 - phi^(-s) - phi^(-2s)  (Moran equation, Paper 4 eq. 18).
Needs mpmath. This checks the arithmetic of the printed formulas only; it does not
test the identification of this zeta function with any physical operator.
"""
from mpmath import mp, mpf, exp, log, sqrt, pi, diff, mpc

mp.dps = 30
phi = (1 + sqrt(5)) / 2
L = log(phi)
D = lambda s: 1 - exp(-s * L) - exp(-2 * s * L)
zeta = lambda s: 1 / D(s)

def residue(w):                       # ordinary residue 1/D'(w)
    return 1 / (L * (phi ** -w + 2 * phi ** (-2 * w)))

def residue_sum(N, extra_inverse_omega):
    total = 0
    for n in range(-N, N + 1):
        w = 1 + 2j * n * pi / L
        r = residue(w) / w if extra_inverse_omega else residue(w)
        total += 2 * r / w ** 2       # eq. (20), with zeta_D = 2 zeta_L
    return total.real

closed_value, closed_slope = 2 * zeta(0), 2 * diff(zeta, 0)
second_pole = mpc(-1, pi / L)
checks = {
    'zeta_D(0) = -2': abs(closed_value + 2) < mpf('1e-20'),
    "zeta_D'(0) = -6 ln phi": abs(closed_slope + 6 * L) < mpf('1e-15'),
    'second pole family exists at Re s = -1': abs(D(second_pole)) < mpf('1e-20'),
    'eqs (20)-(21) as printed give 3.0068': abs(residue_sum(50, True) - mpf('3.0068')) < mpf('5e-5'),
    'same sum with the ordinary residue gives 2.950': abs(residue_sum(500, False) - mpf('2.950')) < mpf('5e-4'),
}
print('closed form: zeta_D(0) =', closed_value, " zeta_D'(0) =", closed_slope)
print('eqs (20)-(21) as printed, |n|<=50:', residue_sum(50, True))
print('ordinary residue, Re=1 poles only, |n|<=500:', residue_sum(500, False))
for name, ok in checks.items():
    print('PASS' if ok else 'FAIL', name)
raise SystemExit(0 if all(checks.values()) else 1)
