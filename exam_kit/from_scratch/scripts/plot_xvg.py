#!/usr/bin/env python3
"""Plot a GROMACS .xvg like xmgrace does (title, axis labels, legends from the @ lines).
Fallback when xmgrace is not installed.   Usage: python3 plot_xvg.py file.xvg [-o out.png] [--show]"""
import argparse, re
import numpy as np
import matplotlib
ap = argparse.ArgumentParser(); ap.add_argument("xvg"); ap.add_argument("-o"); ap.add_argument("--show", action="store_true")
a = ap.parse_args()
if not a.show:
    matplotlib.use("Agg")
import matplotlib.pyplot as plt
meta, rows, legends = {}, [], {}
for line in open(a.xvg):
    if line.startswith("#"):
        continue
    if line.startswith("@"):
        m = re.match(r'@\s+(title|xaxis\s+label|yaxis\s+label)\s+"(.*)"', line)
        if m: meta[m.group(1).split()[0]] = m.group(2)
        m = re.match(r'@\s+s(\d+)\s+legend\s+"(.*)"', line)
        if m: legends[int(m.group(1))] = m.group(2)
        continue
    try: rows.append([float(x) for x in line.split()])
    except ValueError: pass
d = np.array(rows)
fig, ax = plt.subplots(figsize=(7, 4.2))
for k in range(1, d.shape[1]):
    ax.plot(d[:, 0], d[:, k], lw=1, label=legends.get(k - 1, f"col {k}"))
clean = lambda s: re.sub(r"\\S(.*?)\\N", r"$^{\1}$", re.sub(r"\\s(.*?)\\N", r"$_{\1}$", s or ""))
ax.set_title(clean(meta.get("title"))); ax.set_xlabel(clean(meta.get("xaxis"))); ax.set_ylabel(clean(meta.get("yaxis")))
if d.shape[1] > 2 or legends: ax.legend()
fig.tight_layout()
out = a.o or a.xvg.rsplit(".", 1)[0] + ".png"
fig.savefig(out, dpi=140); print("wrote", out)
if a.show: plt.show()
