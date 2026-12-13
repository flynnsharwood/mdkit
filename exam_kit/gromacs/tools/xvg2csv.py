#!/usr/bin/env python3
"""GROMACS .xvg -> .csv (for Excel) + .png plot + a one-line summary per column.

    python3 xvg2csv.py energy.xvg                # energy.csv, energy.png (one panel per column)
    python3 xvg2csv.py rdf.xvg --peaks           # also prints the RDF peak position(s)
    python3 xvg2csv.py a.xvg b.xvg ...           # several files at once

Summary: mean and std over the second half of the series (= "after equilibration"),
and the drift (slope of a straight-line fit over the second half, per ps or per nm).
"""
import sys, re, csv
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

def read_xvg(path):
    xlab, ylab, legends, rows = "x", "y", {}, []
    for line in open(path):
        if line.startswith("@"):
            m = re.match(r'@\s+xaxis\s+label\s+"(.*)"', line);  xlab = m.group(1) if m else xlab
            m = re.match(r'@\s+yaxis\s+label\s+"(.*)"', line);  ylab = m.group(1) if m else ylab
            m = re.match(r'@\s+s(\d+)\s+legend\s+"(.*)"', line)
            if m: legends[int(m.group(1))] = m.group(2)
        elif line.startswith("#") or not line.strip():
            continue
        else:
            rows.append([float(v) for v in line.split()])
    data = np.array(rows)
    ncol = data.shape[1] - 1
    names = [legends.get(i, ylab if ncol == 1 else f"col{i+1}") for i in range(ncol)]
    return xlab, ylab, names, data

UNIT = {'Potential': 'kJ/mol', 'Total Energy': 'kJ/mol', 'Kinetic En.': 'kJ/mol', 'Temperature': 'K', 'Pressure': 'bar', 'Density': 'kg/m³'}

def axis_label(name, ylab):
    """Figure label with a unit, ready to submit."""
    if name in UNIT: return f"{name} ({UNIT[name]})"
    if re.match(r"(Coul|LJ)-", name): return f"{name} (kJ/mol)"
    if 'Area' in ylab: return 'SASA (nm²)'
    if 'MSD' in ylab: return 'MSD (nm²)'
    if ylab == 'g(r)': return 'g(r)'
    return name

def title_of(path):
    t = open(path).read(20000); g = lambda k: (re.search(k + r'\s+"(.*)"', t) or [None, ''])[1]
    s = clean(g(r'@\s+title'))
    return f"{s}: {g(r'@ s0 legend')}, {g(r'@ subtitle')}" if 'adial' in s else s

def clean(s):
    s = s.replace('\\S2\\N', '²').replace('\\S3\\N', '³')
    return re.sub(r"\\[a-zA-Z]+\{?|[{}\\]", "", s)

for path in [a for a in sys.argv[1:] if not a.startswith("--")]:
    xlab, ylab, names, d = read_xvg(path)
    x = d[:, 0]
    base = path.rsplit(".", 1)[0]
    with open(base + ".csv", "w", newline="") as f:
        w = csv.writer(f); w.writerow([clean(xlab)] + [clean(n) for n in names]); w.writerows(d.tolist())
    n = len(names)
    fig, axes = plt.subplots(n, 1, figsize=(7, 2.6 * n), sharex=True, squeeze=False)
    print(f"{path}: {len(x)} points, x = {x[0]:g} .. {x[-1]:g} ({clean(xlab)})")
    half = len(x) // 2
    for i, name in enumerate(names):
        y = d[:, i + 1]
        ax = axes[i][0]; ax.plot(x, y, lw=0.8); ax.set_ylabel(axis_label(clean(name), clean(ylab))); ax.grid(alpha=0.3)
        ys, xs = y[half:], x[half:]
        slope = np.polyfit(xs, ys, 1)[0] if len(xs) > 2 else float("nan")
        print(f"   {clean(name):28s} mean(2nd half) = {ys.mean():12.5g}  std = {ys.std():10.4g}  drift = {slope:+.3g} per x-unit")
        if "--peaks" in sys.argv:
            gs = np.convolve(y, np.ones(5) / 5, mode="same")        # light smoothing
            j = next((i for i in range(3, len(gs) - 4)
                      if gs[i] > 0.3 and gs[i] >= gs[i - 1] and gs[i] >= max(gs[i + 1:i + 4])), int(np.argmax(y)))
            k = next((i for i in range(j + 1, len(gs) - 4)
                      if gs[i] <= gs[i - 1] and gs[i] <= min(gs[i + 1:i + 4])), j)
            print(f"   first peak at r = {x[j]:.3f} nm, g = {y[j]:.3f}; first minimum at r = {x[k]:.3f} nm, g = {y[k]:.3f}")
    axes[-1][0].set_xlabel(clean(xlab)); fig.suptitle(title_of(path), fontsize=10); fig.tight_layout()
    fig.savefig(base + ".png", dpi=130); plt.close(fig)
