#!/usr/bin/env python3
"""Every number quoted in VISCOSITY_EXPLAINER.tex, computed from the test runs (run from from_scratch/)."""
import numpy as np
kB, NA = 1.380649e-23, 6.02214076e23
def load(p): return np.genfromtxt(p, delimiter=",", names=True)
def tau_e(t, c):                       # time where normalised ACF first drops below 1/e
    n = c / c[0]; i = np.argmax(n < np.exp(-1)); return t[i]
def tau_int(t, c, tmax):               # integral correlation time = int C dt / C(0)
    s = t <= tmax; return np.trapezoid(c[s], t[s]) / c[0]
print("== argon gas, 300 K (real units: atm, fs)")
g = load("tests/gas/gk_50000.csv"); t, c = g["t"], g["ACF_shear"]
V = 118.4**3; pref = V*1e-30/(kB*300)*101325**2*1e-15
print(f"C(0)=<Pxy^2> = {c[0]:.4f} atm^2  -> rms Pxy = {np.sqrt(c[0]):.3f} atm (mean P 24 atm)")
print(f"1/e time = {tau_e(t,c)/1000:.2f} ps; integral time to 50 ps = {tau_int(t,c,50000)/1000:.2f} ps")
print(f"estimate eta = pref*C0*tau_int = {pref*c[0]*tau_int(t,c,50000)*1e6:.2f} uPa s (pref {pref:.3e})")
# kinetic-theory part of <Pxy^2>: n kB T^2 ... ideal gas: <Pxy^2> = rho kB T * kB T / V ... = N (kBT)^2/V^2
N = 1000; print(f"ideal-gas <Pxy^2> = N(kBT)^2/V^2 = {N*(kB*300)**2/(V*1e-30)**2/101325**2:.4f} atm^2")
print("== liquid argon, 90 K (dt 4 fs)")
l = load("tests/liquid/gk.csv"); t, c = l["t"], l["ACF_shear"]
Vl = 34.68**3; pl = Vl*1e-30/(kB*90)*101325**2*1e-15
print(f"C(0) = {c[0]:.1f} atm^2 -> rms Pxy = {np.sqrt(c[0]):.1f} atm; 1/e time {tau_e(t,c):.0f} fs; "
      f"integral time {tau_int(t,c,4000):.0f} fs; eta est {pl*c[0]*tau_int(t,c,4000)*1e3:.3f} mPa s")
print(f"ideal-gas part of <Pxy^2> = {864*(kB*90)**2/(Vl*1e-30)**2/101325**2:.1f} atm^2 (rest is the force/virial part)")
D, eta, T = 2.08e-9, 0.230e-3, 90.0
print(f"Stokes-Einstein radius (stick, 6 pi): a = kT/(6 pi eta D) = {kB*T/(6*np.pi*eta*D)*1e10:.2f} A; "
      f"(slip, 4 pi): {kB*T/(4*np.pi*eta*D)*1e10:.2f} A; sigma/2 = 1.70 A")
print("== gas vs liquid ratio:", f"{0.230e-3/21.7e-6:.0f}x")
print("== kinematic viscosity")
for name, eta, rho in (("Ar gas 1 mol/L", 21.7e-6, 39.95), ("liquid Ar", 0.230e-3, 1374), ("water", 0.89e-3, 997), ("air", 18.5e-6, 1.18)):
    print(f"  {name}: nu = {eta/rho:.3e} m^2/s")
print("== water GROMACS: tau")
w = load("tests/water_gmx/gk.csv"); t, c = w["t"], w["ACF_shear"]
print(f"1/e time {tau_e(t,c):.3f} ps; integral time {tau_int(t,c,10):.3f} ps")
print("== how long to run: relative error of GK integral ~ sqrt(2 tau_int * t_int_window ... ) rule: error/eta ~ sqrt(2 T_window/T_run)")
for Trun_over in (100, 1000, 10000):
    print(f"  run = {Trun_over} x window: rel. error ~ {np.sqrt(2/Trun_over)*100:.1f} %")
