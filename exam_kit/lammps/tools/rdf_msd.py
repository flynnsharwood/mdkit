#!/usr/bin/env python3
"""Plot LAMMPS compute rdf / compute msd outputs and get the diffusion coefficient.

Usage:  python3 rdf_msd.py --rdf rdf.dat --msd msd.dat --dt 2.0 [--fit 0.3 1.0]
  rdf.dat : from  fix ave/time ... c_rdf[*] file rdf.dat mode vector  (last block is used)
  msd.dat : from  fix ave/time ... c_msd[4] file msd.dat   (step, MSD in A^2)
  --dt    : timestep in fs (real units)
  --fit   : fraction of the MSD time range used for the linear fit (default: 0.3 to 1.0)
Writes rdf.csv/rdf.png, msd.csv/msd.png and prints: first peak position + height,
first minimum, coordination number at the first minimum, D = slope/6 in m^2/s and cm^2/s.
"""
import argparse
import numpy as np
import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt

def read_rdf(fn):
    blocks, cur = [], []
    for line in open(fn):
        if line.startswith("#"): continue
        w = line.split()
        if len(w) == 2:
            if cur: blocks.append(cur)
            cur = []
        elif len(w) >= 4:
            cur.append([float(v) for v in w])
    if cur: blocks.append(cur)
    return np.array(blocks[-1])    # columns: bin r g(r) coord(r)

ap = argparse.ArgumentParser()
ap.add_argument("--rdf"); ap.add_argument("--msd"); ap.add_argument("--dt", type=float, default=1.0)
ap.add_argument("--fit", nargs=2, type=float, default=[0.3, 1.0])
a = ap.parse_args()

if a.rdf:
    d = read_rdf(a.rdf); r, g, cn = d[:, 1], d[:, 2], d[:, 3]
    i1 = int(np.argmax(g)); j = i1 + int(np.argmin(g[i1:i1 + len(g) // 3]))
    print(f"g(r): first peak r = {r[i1]:.2f} A, g = {g[i1]:.2f}; first minimum r = {r[j]:.2f} A, g = {g[j]:.2f}; "
          f"coordination number up to the minimum = {cn[j]:.2f}")
    np.savetxt("rdf.csv", d[:, 1:], delimiter=",", header="r_A,g_r,coordination", comments="")
    plt.figure(figsize=(6, 3.6)); plt.plot(r, g); plt.axhline(1, ls=":", c="k")
    plt.xlabel("r (Å)"); plt.ylabel("g(r)"); plt.tight_layout(); plt.savefig("rdf.png", dpi=150); plt.close()
    print("wrote rdf.csv rdf.png")

if a.msd:
    m = np.loadtxt(a.msd, comments="#"); t = (m[:, 0] - m[0, 0]) * a.dt / 1000.0   # ps
    msd = m[:, 1]
    lo, hi = int(a.fit[0] * len(t)), int(a.fit[1] * len(t))
    k, c = np.polyfit(t[lo:hi], msd[lo:hi], 1)                                    # A^2/ps
    D = k / 6.0 * 1e-20 / 1e-12                                                   # m^2/s
    print(f"MSD fit over t = {t[lo]:.1f}-{t[hi-1]:.1f} ps: slope = {k:.4f} A^2/ps -> D = slope/6 = {D:.4e} m^2/s = {D*1e4:.4e} cm^2/s")
    np.savetxt("msd.csv", np.c_[t, msd], delimiter=",", header="t_ps,MSD_A2", comments="")
    plt.figure(figsize=(6, 3.6)); plt.plot(t, msd, label="MSD"); plt.plot(t[lo:hi], k * t[lo:hi] + c, "--", label=f"fit, D = {D:.2e} m²/s")
    plt.xlabel("t (ps)"); plt.ylabel("MSD (Å²)"); plt.legend(); plt.tight_layout(); plt.savefig("msd.png", dpi=150); plt.close()
    print("wrote msd.csv msd.png")
