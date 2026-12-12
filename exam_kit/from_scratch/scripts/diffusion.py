#!/usr/bin/env python3
"""Self-diffusion coefficient two ways, by hand, from a LAMMPS dump.

    Einstein (MSD):  D = lim  <|r(t)-r(0)|^2> / (6 t)          -> slope of MSD vs t, divided by 6
    Green-Kubo:      D = (1/3) int_0^inf < v(0) . v(t) > dt     -> integral of the VACF

Needs unwrapped coordinates (xu yu zu, or x y z ix iy iz) for the MSD and velocities (vx vy vz)
for the VACF. Every time origin is used (FFT), averaged over atoms (or over molecules' centres
of mass with --mol, which needs mol and mass columns).

LAMMPS:  dump d all custom 100 traj.dump id mol type mass xu yu zu vx vy vz
         dump_modify d sort id
         (the VACF needs a dump every few fs: use a short separate run with a frequent dump)
Usage:
    python3 diffusion.py traj.dump --units real --dt_frame 100 [--type 1] [--mol]
                         [--fit 0.2 0.8] [--csv diff.csv] [--plot diff.png]
    --dt_frame: time between frames (fs for real, ps for metal); fit window as fractions of the MSD length.
Prints D in m^2/s and cm^2/s.
Finite box: D_PBC is too small by kB T xi / (6 pi eta L), xi = 2.837 (cubic, Yeh-Hummer); add it if asked.
"""
import argparse, sys, os
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from common import UNITS, read_dump, acf, cumtrapz


def msd_fft(r):
    """r: (nframes, natoms, 3). MSD(lag) averaged over all origins and atoms (Calandrini/FFT algorithm)."""
    n = r.shape[0]
    d = np.square(r).sum(axis=2)                  # (n, N)
    d = np.vstack([d, np.zeros((1, d.shape[1]))])
    s2 = sum(acf_raw(r[:, :, k]) for k in range(3))    # sum over k of sum_t r(t)r(t+lag), (n, N)
    q = 2 * d.sum(axis=0)
    s1 = np.zeros((n, r.shape[1]))
    for m in range(n):
        q = q - d[m - 1] - d[n - m]
        s1[m] = q / (n - m)
    return (s1 - 2 * s2).mean(axis=1)


def acf_raw(x):
    """Unbiased ACF along axis 0 for each column of x (n, N)."""
    n = x.shape[0]
    f = np.fft.rfft(x, 2 * n, axis=0)
    c = np.fft.irfft(f * np.conj(f), axis=0)[:n]
    return c / (n - np.arange(n))[:, None]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("dump")
    ap.add_argument("--units", default="real", choices=["real", "metal"])
    ap.add_argument("--dt_frame", type=float, required=True)
    ap.add_argument("--type", type=int, default=None, help="only this atom type")
    ap.add_argument("--mol", action="store_true", help="use molecular centres of mass")
    ap.add_argument("--fit", type=float, nargs=2, default=[0.2, 0.8])
    ap.add_argument("--vacf_max", type=float, default=0.5, help="VACF integrated up to this fraction of the run")
    ap.add_argument("--csv", default="diffusion.csv")
    ap.add_argument("--plot", default=None)
    a = ap.parse_args()
    u = UNITS[a.units]
    fr = read_dump(a.dump)
    c0 = fr[0]["cols"]
    sel = np.ones(len(c0["id"]), bool) if a.type is None else (c0["type"] == a.type)

    def pos(f):
        c, L = f["cols"], f["box"][:, 1] - f["box"][:, 0]
        if "xu" in c:
            return np.c_[c["xu"], c["yu"], c["zu"]]
        return np.c_[c["x"] + c["ix"] * L[0], c["y"] + c["iy"] * L[1], c["z"] + c["iz"] * L[2]]

    r = np.array([pos(f)[sel] for f in fr])
    has_v = "vx" in c0
    v = np.array([np.c_[f["cols"]["vx"], f["cols"]["vy"], f["cols"]["vz"]][sel] for f in fr]) if has_v else None
    if a.mol:
        mol, m = c0["mol"][sel], c0["mass"][sel]
        ids = np.unique(mol)
        M = np.array([m[mol == i].sum() for i in ids])
        r = np.stack([(r[:, mol == i, :] * m[mol == i][None, :, None]).sum(1) / M[k] for k, i in enumerate(ids)], 1)
        if has_v:
            v = np.stack([(v[:, mol == i, :] * m[mol == i][None, :, None]).sum(1) / M[k] for k, i in enumerate(ids)], 1)
    n = len(r)
    t = np.arange(n) * a.dt_frame
    msd = msd_fft(r)
    i1, i2 = int(a.fit[0] * n), int(a.fit[1] * n)
    slope, icpt = np.polyfit(t[i1:i2], msd[i1:i2], 1)
    conv = u["L"] ** 2 / u["t"]                      # (length^2/time) -> m^2/s
    D_msd = slope / 6 * conv
    print(f"frames {n}, particles {r.shape[1]}, fit {t[i1]:g}-{t[i2-1]:g}")
    print(f"D (MSD slope/6)   = {D_msd:.4e} m^2/s = {D_msd*1e4:.4e} cm^2/s")
    cols = [t, msd]; hdr = "t,MSD"
    if has_v:
        # LAMMPS real: velocity in A/fs; metal: A/ps  -> VACF in length^2/time^2, integral * dt -> length^2/time
        cv = sum(acf_raw(v[:, :, k]) for k in range(3)).mean(axis=1)
        Iv = cumtrapz(cv, a.dt_frame) / 3
        k = int(a.vacf_max * n)
        D_v = Iv[k] * conv
        print(f"D (VACF integral) = {D_v:.4e} m^2/s  (integral to t = {t[k]:g}; check the plateau in the CSV; "
              f"needs frames much closer than the VACF decay time)")
        cols += [cv, Iv * conv]; hdr += ",VACF,D_running_m2_s"
    np.savetxt(a.csv, np.c_[tuple(cols)], delimiter=",", header=hdr, comments="")
    print("wrote", a.csv)
    if a.plot:
        import matplotlib; matplotlib.use("Agg")
        import matplotlib.pyplot as plt
        fig, ax = plt.subplots(1, 2 if has_v else 1, figsize=(10 if has_v else 5, 3.6), squeeze=False)
        ax[0, 0].plot(t, msd); ax[0, 0].plot(t[i1:i2], slope * t[i1:i2] + icpt, "--")
        ax[0, 0].set_xlabel("t"); ax[0, 0].set_ylabel("MSD")
        if has_v:
            ax[0, 1].plot(t[:k], cv[:k] / cv[0]); ax[0, 1].axhline(0, color="k", lw=.5)
            ax[0, 1].set_xlabel("t"); ax[0, 1].set_ylabel("VACF / VACF(0)")
        fig.tight_layout(); fig.savefig(a.plot, dpi=130); print("wrote", a.plot)


if __name__ == "__main__":
    main()
