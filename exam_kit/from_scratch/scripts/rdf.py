#!/usr/bin/env python3
"""Radial distribution function g(r) and coordination number, by hand, from a LAMMPS dump.

    g_AB(r) = <n_B(r, r+dr) around an A atom> / ( rho_B * 4/3 pi [(r+dr)^3 - r^3] )
    N_coord(R) = 4 pi rho_B int_0^R g(r) r^2 dr        (R = first minimum of g)

Minimum image in an orthogonal periodic box; every frame is used (or every --stride-th).
LAMMPS:  dump d all custom 500 traj.dump id type x y z
Usage:   python3 rdf.py traj.dump [--A 1] [--B 1] [--rmax 10] [--nbins 200] [--skip 0] [--stride 1]
                        [--csv rdf.csv] [--plot rdf.png]
Units: r in the dump's length unit. Same-type pairs exclude self; --exclude_mol skips pairs in the same molecule.
"""
import argparse, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import read_dump


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump")
    ap.add_argument("--A", type=int, default=None)
    ap.add_argument("--B", type=int, default=None)
    ap.add_argument("--rmax", type=float, default=None)
    ap.add_argument("--nbins", type=int, default=200)
    ap.add_argument("--skip", type=int, default=0)
    ap.add_argument("--stride", type=int, default=1)
    ap.add_argument("--exclude_mol", action="store_true")
    ap.add_argument("--csv", default="rdf.csv")
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()
    frames = read_dump(a.dump)[a.skip::a.stride]
    L0 = frames[0]["box"][:, 1] - frames[0]["box"][:, 0]
    rmax = a.rmax or 0.5 * L0.min()
    edges = np.linspace(0, rmax, a.nbins + 1)
    hist = np.zeros(a.nbins)
    rhoB_sum, nA_tot = 0.0, 0
    for f in frames:
        c = f["cols"]; L = f["box"][:, 1] - f["box"][:, 0]; V = L.prod()
        x = np.c_[c["x"], c["y"], c["z"]]
        t = c["type"]
        iA = np.where(t == a.A)[0] if a.A is not None else np.arange(len(t))
        iB = np.where(t == a.B)[0] if a.B is not None else np.arange(len(t))
        same = set(iA.tolist()) == set(iB.tolist())
        mol = c.get("mol")
        for i in iA:
            d = x[iB] - x[i]
            d -= L * np.round(d / L)
            r = np.sqrt((d * d).sum(1))
            mask = np.ones(len(iB), bool)
            if same:
                mask &= iB != i
            if a.exclude_mol and mol is not None:
                mask &= mol[iB] != mol[i]
            h, _ = np.histogram(r[mask], bins=edges)
            hist += h
        nB = len(iB) - (1 if same else 0)
        rhoB_sum += nB / V * len(iA)
        nA_tot += len(iA)
    rhoB = rhoB_sum / nA_tot                         # number density of B seen by an average A
    shell = 4 / 3 * np.pi * (edges[1:] ** 3 - edges[:-1] ** 3)
    g = hist / nA_tot / (rhoB * shell)
    r = 0.5 * (edges[1:] + edges[:-1])
    dr = edges[1] - edges[0]
    ncoord = np.cumsum(4 * np.pi * rhoB * g * r ** 2 * dr)
    # first peak and first minimum after it
    ip = np.argmax(g)
    im = ip + np.argmin(g[ip:ip + max(3, int(0.5 * a.nbins))]) if ip < len(g) - 1 else ip
    print(f"frames {len(frames)}, rho_B = {rhoB:.5g} per length^3")
    print(f"first peak  r = {r[ip]:.3f}, g = {g[ip]:.3f}")
    print(f"first min   r = {r[im]:.3f}, g = {g[im]:.3f}  -> coordination number N(r_min) = {ncoord[im]:.3f}")
    np.savetxt(a.csv, np.c_[r, g, ncoord], delimiter=",", header="r,g,N_coord", comments="")
    print("wrote", a.csv)
    if a.plot:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(figsize=(5, 3.6)); ax.plot(r, g); ax.axhline(1, color="k", lw=.5)
        ax.set_xlabel("r"); ax.set_ylabel("g(r)"); fig.tight_layout(); fig.savefig(a.plot, dpi=130)
        print("wrote", a.plot)


if __name__ == "__main__":
    main()
