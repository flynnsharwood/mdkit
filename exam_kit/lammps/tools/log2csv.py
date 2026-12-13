#!/usr/bin/env python3
"""Turn the thermo blocks of a LAMMPS log into CSV files (open in Excel) and PNG plots.

Usage:  python3 log2csv.py log.lammps [--dt FS] [--plot Temp PotEng ...] [--run N]
  --dt    timestep in fs (real units) to add a time column in ps (default: none)
  --run   only this thermo block (1 = first 'run' in the log; default: all, one CSV each)
  --plot  columns to plot against time (or Step); one PNG per column

Writes  <log>_run<k>.csv  and  <log>_run<k>_<col>.png  next to the log.
Each 'run' command starts a new block; minimisation blocks are counted too.
"""
import argparse, os, sys

# units of 'units real', for the figure labels
UNIT = {'Temp': ' (K)', 'Press': ' (atm)', 'PotEng': ' (kcal/mol)', 'KinEng': ' (kcal/mol)', 'TotEng': ' (kcal/mol)', 'Density': ' (g/cm³)', 'Volume': ' (Å³)', 'v_nwater': ': number of water molecules', 'v_rho': ' (g/cm³)'}

def blocks(path):
    out, cur, hdr = [], None, None
    for line in open(path, errors="replace"):
        w = line.split()
        if w and w[0] == "Step":
            hdr, cur = w, []
            continue
        if hdr is not None:
            if line.startswith("Loop time") or not w:
                if cur: out.append((hdr, cur))
                hdr, cur = None, None
                continue
            try:
                cur.append([float(v) for v in w])
            except ValueError:
                if line.startswith("WARNING"): continue
                if cur: out.append((hdr, cur))
                hdr, cur = None, None
    if hdr is not None and cur: out.append((hdr, cur))
    return out

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("log"); ap.add_argument("--dt", type=float)
    ap.add_argument("--run", type=int); ap.add_argument("--plot", nargs="*", default=[])
    a = ap.parse_args()
    real = any(l.split()[:2] == ['units', 'real'] for l in open(a.log, errors='replace'))
    bl = blocks(a.log)
    if not bl: sys.exit("no thermo blocks found")
    base = os.path.splitext(a.log)[0]
    for k, (hdr, rows) in enumerate(bl, 1):
        if a.run and k != a.run: continue
        cols = list(hdr)
        if a.dt:
            cols = cols + ["Time_ps"]
            rows = [r + [r[0] * a.dt / 1000.0] for r in rows if len(r) == len(hdr)]
        fn = f"{base}_run{k}.csv"
        with open(fn, "w") as f:
            f.write(",".join(cols) + "\n")
            for r in rows: f.write(",".join(f"{v:.8g}" for v in r) + "\n")
        print(f"block {k}: {len(rows)} rows, columns {hdr} -> {fn}")
        if a.plot:
            import matplotlib; matplotlib.use("Agg"); import matplotlib.pyplot as plt
            xi = cols.index("Time_ps") if a.dt else 0
            for c in a.plot:
                if c not in cols: print("  no column", c); continue
                j = cols.index(c)
                plt.figure(figsize=(6, 3.6))
                plt.plot([r[xi] for r in rows], [r[j] for r in rows], lw=0.8)
                plt.xlabel("time (ps)" if a.dt else "step"); plt.ylabel(c + UNIT.get(c, '') if real else c); plt.title(f"{os.path.basename(a.log)} run {k}")
                plt.tight_layout(); out = f"{base}_run{k}_{c}.png"; plt.savefig(out, dpi=150); plt.close()
                print("  wrote", out)

if __name__ == "__main__":
    main()
