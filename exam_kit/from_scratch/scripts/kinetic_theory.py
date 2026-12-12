#!/usr/bin/env python3
"""Hand-calculation checks for a Lennard-Jones gas (dilute limit): what the simulation should give.

  Chapman-Enskog (Lennard-Jones, collision integrals by the Neufeld fits, T* = kB T / eps):
    eta    = 26.69e-7 * sqrt(M T) / (sigma^2 Omega_v(T*))          Pa s      (sigma in A, M in g/mol)
    D_self = 2.628e-3 * sqrt(T^3 / M) / (P sigma^2 Omega_D(T*))    cm^2/s    (P in atm)
    lambda = (15/4) (R/M) eta            monatomic;   (eta/M)(Cp + 5R/4)  modified Eucken, polyatomic
  Hard spheres (diameter sigma):  eta = (5/16) sqrt(pi m kB T) / (pi sigma^2)
  Elementary kinetic theory:      eta = (1/3) n m <v> l,  <v> = sqrt(8 kB T/(pi m)),  l = 1/(sqrt2 n pi sigma^2)
  Second virial coefficient:      B2(T) = -2 pi NA int_0^inf (exp(-u(r)/kB T) - 1) r^2 dr,   Z = 1 + B2 rho
  Ideal-gas bulk viscosity of a monatomic gas is 0 (no internal energy modes); diatomics have
  eta_V > 0 from slow rotational-translational energy exchange.

Usage:
    python3 kinetic_theory.py --sigma 3.405 --eps 119.8 --M 39.948 --T 300 [--P 1] [--rho_mol 0.0446]
    --eps is eps/kB in K; --P in atm (for D); --rho_mol in mol/L for the virial Z and the mean free path
"""
import argparse
import numpy as np
from scipy.integrate import quad

KB, NA, R = 1.380649e-23, 6.02214076e23, 8.314462618


def omega_v(Ts):
    return 1.16145 * Ts ** -0.14874 + 0.52487 * np.exp(-0.77320 * Ts) + 2.16178 * np.exp(-2.43787 * Ts)


def omega_d(Ts):
    return (1.06036 / Ts ** 0.15610 + 0.19300 / np.exp(0.47635 * Ts)
            + 1.03587 / np.exp(1.52996 * Ts) + 1.76474 / np.exp(3.89411 * Ts))


def b2_lj(T, sigma, eps):
    """B2 in L/mol (sigma in A, eps/kB in K)."""
    f = lambda r: (np.exp(-4 * eps / T * ((sigma / r) ** 12 - (sigma / r) ** 6)) - 1) * r * r
    val = quad(f, 1e-3 * sigma, 0.8 * sigma, limit=200)[0] + quad(f, 0.8 * sigma, 50 * sigma, limit=400)[0]
    return -2 * np.pi * NA * val * 1e-27          # A^3 -> L


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--sigma", type=float, required=True)
    ap.add_argument("--eps", type=float, required=True)
    ap.add_argument("--M", type=float, required=True)
    ap.add_argument("--T", type=float, nargs="+", required=True)
    ap.add_argument("--P", type=float, default=1.0)
    ap.add_argument("--rho_mol", type=float, default=None)
    ap.add_argument("--Cp", type=float, default=None, help="molar Cp (J/mol/K) for polyatomic Eucken")
    a = ap.parse_args()
    m = a.M * 1e-3 / NA
    s = a.sigma * 1e-10
    for T in a.T:
        Ts = T / a.eps
        eta = 26.69e-7 * np.sqrt(a.M * T) / (a.sigma ** 2 * omega_v(Ts))
        D = 2.628e-3 * np.sqrt(T ** 3 / a.M) / (a.P * a.sigma ** 2 * omega_d(Ts))
        lam = 15 / 4 * R / (a.M * 1e-3) * eta if a.Cp is None else eta / (a.M * 1e-3) * (a.Cp + 1.25 * R)
        eta_hs = 5 / 16 * np.sqrt(np.pi * m * KB * T) / (np.pi * s ** 2)
        B2 = b2_lj(T, a.sigma, a.eps)
        print(f"T = {T:g} K   (T* = {Ts:.3f}, Omega_v = {omega_v(Ts):.4f}, Omega_D = {omega_d(Ts):.4f})")
        print(f"  Chapman-Enskog eta    = {eta:.4e} Pa s = {eta*1e6:.3f} uPa s   (hard spheres: {eta_hs*1e6:.3f} uPa s)")
        print(f"  Chapman-Enskog D_self = {D:.4e} cm^2/s at {a.P:g} atm  (D ~ 1/P: scale to your pressure)")
        print(f"  thermal conductivity  = {lam:.4e} W/(m K)" + ("  (monatomic Eucken)" if a.Cp is None else "  (modified Eucken)"))
        print(f"  B2(T) = {B2*1000:.3f} cm^3/mol")
        if a.rho_mol:
            n = a.rho_mol * 1000 * NA
            vbar = np.sqrt(8 * KB * T / (np.pi * m))
            l = 1 / (np.sqrt(2) * n * np.pi * s ** 2)
            print(f"  at rho = {a.rho_mol:g} mol/L: Z = 1 + B2 rho = {1 + B2*a.rho_mol:.4f},  P_virial = "
                  f"{(1 + B2*a.rho_mol)*a.rho_mol*1000*R*T/101325:.3f} atm,  mean free path = {l*1e10:.1f} A,  "
                  f"mean free time = {l/vbar*1e12:.3f} ps,  D_CE at this density = "
                  f"{D * a.P / (a.rho_mol*1000*R*T/101325):.4e} cm^2/s (dilute theory, n scaled)")


if __name__ == "__main__":
    main()
