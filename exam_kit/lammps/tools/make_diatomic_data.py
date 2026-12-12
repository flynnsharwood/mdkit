#!/usr/bin/env python3
"""Write a LAMMPS data file of N diatomic molecules (e.g. N2) in a cubic box, with molecule IDs
and bonds (atom_style bond / molecular / full layout without charge for 'bond').

Molecule centres on a simple cubic grid (spacing L / ceil(N^(1/3))), random orientation,
the two atoms +- b/2 from the centre. Replaces the MATLAB genlam.m of the labs.

Usage:  python3 make_diatomic_data.py --N 200 --L 20 --b 1.2 --mass 14.007 -o n2.data [--seed 1]
Then in LAMMPS:
    units real ; atom_style bond ; read_data n2.data
    bond_style harmonic ; bond_coeff 1 K b
"""
import argparse
import numpy as np


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--N", type=int, required=True, help="number of molecules")
    ap.add_argument("--L", type=float, required=True, help="box edge (A)")
    ap.add_argument("--b", type=float, required=True, help="bond length (A)")
    ap.add_argument("--mass", type=float, required=True, help="atom mass (g/mol)")
    ap.add_argument("--seed", type=int, default=1)
    ap.add_argument("-o", default="diatomic.data")
    a = ap.parse_args()
    rng = np.random.default_rng(a.seed)
    k = int(np.ceil(a.N ** (1 / 3)))
    h = a.L / k
    grid = np.array([(i, j, l) for i in range(k) for j in range(k) for l in range(k)], float)[:a.N]
    centres = (grid + 0.5) * h
    u = rng.normal(size=(a.N, 3))
    u /= np.linalg.norm(u, axis=1)[:, None]
    with open(a.o, "w") as f:
        f.write(f"{a.N} diatomic molecules, bond {a.b} A, box {a.L} A\n\n")
        f.write(f"{2*a.N} atoms\n{a.N} bonds\n\n1 atom types\n1 bond types\n\n")
        f.write(f"0 {a.L} xlo xhi\n0 {a.L} ylo yhi\n0 {a.L} zlo zhi\n\n")
        f.write(f"Masses\n\n1 {a.mass}\n\nAtoms # bond\n\n")
        for m in range(a.N):
            for s in (-0.5, 0.5):
                x = (centres[m] + s * a.b * u[m]) % a.L
                f.write(f"{2*m + (1 if s < 0 else 2)} {m+1} 1 {x[0]:.5f} {x[1]:.5f} {x[2]:.5f}\n")
        f.write("\nBonds\n\n")
        for m in range(a.N):
            f.write(f"{m+1} 1 {2*m+1} {2*m+2}\n")
    print(f"wrote {a.o}: {a.N} molecules, {2*a.N} atoms, grid spacing {h:.3f} A "
          f"(must exceed ~sigma to avoid overlaps), number density {a.N/a.L**3:.4g} molecules/A^3")


if __name__ == "__main__":
    main()
