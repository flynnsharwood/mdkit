#!/usr/bin/env python3
"""Thermodynamic response functions from fluctuations (no thermo keyword does this for you).

  NVT:  Cv   = <dE^2> / (kB T^2)                       E = total energy (etotal)
  NVE:  Cv from kinetic-energy fluctuations (Lebowitz):  <dK^2> = (3/2) N kB^2 T^2 (1 - 3 N kB / (2 Cv))
  NPT:  Cp   = <dH^2> / (kB T^2)                       H = E + P_set V   (enthalpy)
        kT   = <dV^2> / (kB T <V>)                     isothermal compressibility
        aP   = <dV dH> / (kB T^2 <V>)                  thermal expansion coefficient
  all:  Z    = P <V> / (N kB T)                         compressibility factor (ideal gas: 1)
        rho  = N m / V

Input: a LAMMPS log (the last thermo block is used, or --block k) with columns named
Step Temp Press Volume TotEng (and KinEng for NVE); or a GROMACS .xvg from gmx energy with
--xvg and --cols for Total-Energy / Volume / Enthalpy.
LAMMPS:  thermo_style custom step temp press vol etotal ke pe enthalpy ;  thermo 10
         (sample often: fluctuations need many independent samples; drop equilibration with --skip)
Usage:
    python3 fluctuations.py log.lammps --units real --N 1000 --ens nvt [--T 300] [--skip 100] [--blocks 5]
    --N = number of atoms (or molecules: then Cv is per molecule); --T = thermostat set point
        (default: the mean of Temp); --P = barostat set point for H (default mean Press)
Reports Cv, Cp in J/K per particle, in units of kB, and molar (J/mol/K); kT in 1/Pa and 1/bar.
"""
import argparse, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UNITS, KB, NA, read_lammps_log, block_values, mean_sem


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("log")
    ap.add_argument("--units", default="real", choices=UNITS)
    ap.add_argument("--N", type=int, required=True)
    ap.add_argument("--ens", choices=["nvt", "nve", "npt"], required=True)
    ap.add_argument("--T", type=float, default=None)
    ap.add_argument("--P", type=float, default=None)
    ap.add_argument("--block", type=int, default=-1, help="which thermo block of the log (default last)")
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--blocks", type=int, default=5)
    a = ap.parse_args()
    u = UNITS[a.units]
    b = read_lammps_log(a.log)[a.block]
    b = {k: v[a.skip:] for k, v in b.items()}
    T = a.T or b["Temp"].mean()
    eJ = u["E"]                               # energy unit -> J (per system, as LAMMPS reports it)
    V = b["Volume"] * u["L"] ** 3             # m^3
    P = b["Press"] * u["P"]                   # Pa
    print(f"samples {len(b['Temp'])}, <T> = {b['Temp'].mean():.2f} K (set {T:g}), <P> = {P.mean()/1e5:.4g} bar, "
          f"<V> = {V.mean():.4e} m^3")
    Z = P.mean() * V.mean() / (a.N * KB * T)
    print(f"compressibility factor Z = P<V>/(N kB T) = {Z:.4f}")

    def report(name, val_JK, sem=None):
        s = f" +- {sem/(a.N*KB):.3f}" if sem is not None else ""
        print(f"{name} = {val_JK/a.N:.4e} J/K per particle = {val_JK/(a.N*KB):.3f} kB{s} kB per particle "
              f"= {val_JK/a.N*NA:.3f} J/(mol K)")

    if a.ens == "nvt":
        E = b["TotEng"] * eJ
        f = lambda x: x.var() / (KB * T ** 2)
        report("Cv (NVT, energy fluct.)", f(E), mean_sem(block_values(E, a.blocks, f))[1])
    elif a.ens == "nve":
        K = b["KinEng"] * eJ
        varK = K.var()
        x = 1 - varK / (1.5 * a.N * KB ** 2 * T ** 2)       # = 3 N kB / (2 Cv)
        report("Cv (NVE, Lebowitz)", 1.5 * a.N * KB / x)
    else:
        Pset = a.P * u["P"] if a.P is not None else P.mean()
        E = b["TotEng"] * eJ
        H = E + Pset * V
        Vm = V.mean()
        fCp = lambda h: h.var() / (KB * T ** 2)
        report("Cp (NPT, enthalpy fluct.)", fCp(H), mean_sem(block_values(H, a.blocks, fCp))[1])
        kT = V.var() / (KB * T * Vm)
        kTb = mean_sem(block_values(V, a.blocks, lambda v: v.var() / (KB * T * v.mean())))[1]
        print(f"kappa_T = {kT:.4e} 1/Pa = {kT*1e5:.4e} 1/bar  (+- {kTb*1e5:.2e});  ideal gas 1/P = {1/P.mean():.4e} 1/Pa")
        aP = ((V - Vm) * (H - H.mean())).mean() / (KB * T ** 2 * Vm)
        print(f"alpha_P = {aP:.4e} 1/K;  ideal gas 1/T = {1/T:.4e} 1/K")


if __name__ == "__main__":
    main()
