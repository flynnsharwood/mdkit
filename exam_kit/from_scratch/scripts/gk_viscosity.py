#!/usr/bin/env python3
"""Shear and bulk viscosity by Green-Kubo, computed by hand from the raw pressure tensor.

    shear:  eta   = V/(kB T) * int_0^inf < P_xy(0) P_xy(t) > dt      (averaged over xy, xz, yz;
            --all6 also uses the 3 traceless normal stresses: eta = V/(10 kB T) int sum_ab <Pi_ab(0)Pi_ab(t)>)
    bulk:   eta_V = V/(kB T) * int_0^inf < dP(0) dP(t) > dt,   P = (Pxx+Pyy+Pzz)/3,  dP = P - <P>

Input: a text file with one row per sample (LAMMPS fix ave/time with Nevery=Nrepeat=1, a GROMACS
gmx energy .xvg, or anything whitespace-separated). Give the column numbers (0-based) of
Pxx Pyy Pzz Pxy Pxz Pyz with --cols.

LAMMPS (real units) lines that make the file:
    variable pxx equal pxx   (etc., or use c_thermo_press[1..6] = xx yy zz xy xz yz)
    fix pt all ave/time 1 1 5 c_thermo_press[1] c_thermo_press[2] c_thermo_press[3] &
                              c_thermo_press[4] c_thermo_press[5] c_thermo_press[6] file press.dat
    -> columns: step pxx pyy pzz pxy pxz pyz   => --cols 1 2 3 4 5 6, --dt = timestep*5
GROMACS:
    printf "Pres-XX\\nPres-YY\\nPres-ZZ\\nPres-XY\\nPres-XZ\\nPres-YZ\\n\\n" | gmx energy -f md.edr -o p.xvg
    -> gmx writes the columns in ITS order (time XX XY XZ YY YZ ZZ), whatever order you typed;
       the script reads the legends and maps them itself (check the printed 'columns used' line)
       (set nstcalcenergy = nstenergy = 1..5 in the .mdp so the samples are close together)

Usage:
    python3 gk_viscosity.py press.dat --units real --dt 5 --V 8000 --T 300 --cols 1 2 3 4 5 6 \
        --tmax 2000 [--all6] [--blocks 5] [--skip 0] [--csv out.csv] [--plot out.png]
    --dt   time between rows in the unit system's time unit (fs real, ps metal/gromacs)
    --V    volume in A^3 (real/metal) or nm^3 (gromacs); --T in K
    --tmax correlation length to integrate to (same unit as --dt)
Prints eta (shear) and eta_V (bulk) in Pa s and mPa s (= cP), with a block-average error bar,
the integral at a plateau window, and writes t, ACF, running integral to CSV (for Excel).
"""
import argparse, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UNITS, KB, read_columns, acf, cumtrapz, block_values, mean_sem


def xvg_columns(path):
    """GROMACS writes the terms in its own order (XX XY XZ YY YZ ZZ), not the order you typed:
    map them from the '@ sN legend "Pres-XY"' lines. Returns column indices or None."""
    import re
    leg = {}
    with open(path) as fh:
        for line in fh:
            m = re.match(r'@\s+s(\d+)\s+legend\s+"Pres-([XYZ]{2})"', line)
            if m:
                leg[m.group(2)] = int(m.group(1)) + 1      # +1: column 0 is time
            elif line[:1] not in "#@":
                break
    want = ["XX", "YY", "ZZ", "XY", "XZ", "YZ"]
    return [leg[k] for k in want] if all(k in leg for k in want) else None


def gk_curves(P, dt, nlag, all6):
    """P: (n,6) xx yy zz xy xz yz. Returns (shear ACF, bulk ACF) in pressure^2 (raw units)."""
    xx, yy, zz, xy, xz, yz = P.T
    p = (xx + yy + zz) / 3.0
    if all6:
        # Daivis & Evans: eta = V/(10 kT) int sum over the 9 components of the traceless symmetric
        # tensor Pi = P - (trP/3) I: the 3 off-diagonal pairs count twice (xy and yx)
        c = (2 * (acf(xy, nlag) + acf(xz, nlag) + acf(yz, nlag))
             + acf(xx - p, nlag) + acf(yy - p, nlag) + acf(zz - p, nlag)) / 10.0
    else:
        c = (acf(xy, nlag) + acf(xz, nlag) + acf(yz, nlag)) / 3.0
    cb = acf(p - p.mean(), nlag)
    return c, cb


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("file")
    ap.add_argument("--units", default="real", choices=UNITS)
    ap.add_argument("--dt", type=float, required=True)
    ap.add_argument("--V", type=float, required=True)
    ap.add_argument("--T", type=float, required=True)
    ap.add_argument("--cols", type=int, nargs=6, default=None,
                    help="0-based columns of xx yy zz xy xz yz (default: read from .xvg legends, else 1 2 3 4 5 6)")
    ap.add_argument("--tmax", type=float, required=True)
    ap.add_argument("--skip", type=int, default=0, help="rows to drop at the start (equilibration)")
    ap.add_argument("--all6", action="store_true")
    ap.add_argument("--blocks", type=int, default=5)
    ap.add_argument("--window", type=float, nargs=2, default=None,
                    help="plateau window [t1 t2] to average the running integral over (default: last 30%% of tmax)")
    ap.add_argument("--csv", default="gk_viscosity.csv")
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()

    u = UNITS[a.units]
    data = read_columns(a.file)[a.skip:]
    cols = a.cols or xvg_columns(a.file) or [1, 2, 3, 4, 5, 6]
    print("columns used for xx yy zz xy xz yz:", cols)
    P = data[:, cols]
    nlag = int(round(a.tmax / a.dt)) + 1
    t = np.arange(nlag) * a.dt
    # prefactor: V/(kB T) * P^2 * t  -> SI
    pref = (a.V * u["L"] ** 3) / (KB * a.T) * u["P"] ** 2 * u["t"]

    c, cb = gk_curves(P, a.dt, nlag, a.all6)
    I, Ib = cumtrapz(c, a.dt) * pref, cumtrapz(cb, a.dt) * pref
    w = a.window or (0.7 * a.tmax, a.tmax)
    sel = (t >= w[0]) & (t <= w[1])

    def plateau(Pblock):
        cc, ccb = gk_curves(Pblock, a.dt, nlag, a.all6)
        return [(cumtrapz(cc, a.dt) * pref)[sel].mean(), (cumtrapz(ccb, a.dt) * pref)[sel].mean()]

    nb = a.blocks
    while nb > 1 and len(P) // nb < 3 * nlag:      # each block must be much longer than tmax
        nb -= 1
    if nb != a.blocks:
        print(f"note: run too short for {a.blocks} blocks of > 3*tmax; using {nb}"
              + (" (no error bar: run longer or lower --tmax)" if nb < 2 else ""))
    bl = block_values(P, nb, plateau) if nb > 1 else None
    print(f"samples: {len(P)}  (total time {len(P)*a.dt:g}),  lags: {nlag}  (tmax {a.tmax:g}),  "
          f"plateau window {w[0]:g}-{w[1]:g}")
    print(f"<P> = {P[:, :3].mean():.4g} (input pressure unit)")
    for name, curve, k in (("shear viscosity", I, 0), ("bulk viscosity ", Ib, 1)):
        val = curve[sel].mean()
        err = mean_sem(bl[:, k])[1] if bl is not None else float("nan")
        print(f"{name}: {val:.4e} Pa s  = {val*1e3:.4g} mPa s (cP)   block SEM +- {err*1e3:.2g} mPa s   "
              f"[integral at tmax: {curve[-1]*1e3:.4g} mPa s]")
    np.savetxt(a.csv, np.c_[t, c, I, cb, Ib], delimiter=",",
               header="t,ACF_shear,eta_running_Pa_s,ACF_bulk,etaV_running_Pa_s", comments="")
    print("wrote", a.csv)
    if a.plot:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2, figsize=(10, 3.6))
        ax[0].plot(t, c / c[0], label="shear"); ax[0].plot(t, cb / cb[0], label="bulk")
        ax[0].axhline(0, color="k", lw=0.5); ax[0].set_xlabel("t"); ax[0].set_ylabel("normalised ACF"); ax[0].legend()
        ax[1].plot(t, I * 1e3, label="shear"); ax[1].plot(t, Ib * 1e3, label="bulk")
        ax[1].axvspan(*w, color="0.9"); ax[1].set_xlabel("t"); ax[1].set_ylabel("running integral (mPa s)"); ax[1].legend()
        fig.tight_layout(); fig.savefig(a.plot, dpi=130); print("wrote", a.plot)


if __name__ == "__main__":
    main()
