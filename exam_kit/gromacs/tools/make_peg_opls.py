#!/usr/bin/env python3
"""Offline stand-in for LigParGen: PEG-n (HO-(CH2CH2O)n-H) with OPLS-AA atom types.

Writes PEG<n>.pdb (3D, from Open Babel) and PEG<n>.itp (a [moleculetype] that
uses the opls_xxx types of GROMACS's own oplsaa.ff, so bonded parameters come
from oplsaa.ff/ffbonded.itp at grompp time).

Run (needs Open Babel, in the micromamba env 'pegtools'):
    micromamba run -n pegtools python3 make_peg_opls.py 5     # PEG-5  -> PEG5.pdb, PEG5.itp
    micromamba run -n pegtools python3 make_peg_opls.py 10    # PEG-10

Types (OPLS-AA, charges from oplsaa.ff/ffnonbonded.itp; each group is neutral):
    hydroxyl O opls_154 (-0.683), its H opls_155 (+0.418),
    C next to OH opls_157 (+0.145) with H opls_140 (+0.060),
    ether O opls_180 (-0.400), C next to ether O opls_182 (+0.140) with H opls_185 (+0.030).
In the exam use LigParGen instead (it gives its own .itp with [atomtypes]); this
file only exists so the pipeline could be tested offline. Same slot, same commands.
"""
import sys
from itertools import combinations
from openbabel import pybel, openbabel as ob

n = int(sys.argv[1]) if len(sys.argv) > 1 else 5
name = f"PEG{n}"
smiles = "O" + "CCO" * n            # HO-(CH2CH2O)n-H
mol = pybel.readstring("smi", smiles)
mol.addh()
mol.make3D(forcefield="mmff94", steps=500)
mol.localopt(forcefield="mmff94", steps=500)

CHARGE = {"opls_154": -0.683, "opls_155": 0.418, "opls_157": 0.145, "opls_140": 0.060,
          "opls_180": -0.400, "opls_182": 0.140, "opls_185": 0.030}
MASS = {"O": 15.9994, "C": 12.011, "H": 1.008}

atoms = list(ob.OBMolAtomIter(mol.OBMol))
idx = {a.GetIdx(): a for a in atoms}
nbr = {a.GetIdx(): [b.GetIdx() for b in ob.OBAtomAtomIter(a)] for a in atoms}
el = {i: ob.GetSymbol(a.GetAtomicNum()) for i, a in idx.items()}

def otype(i):                       # oxygen: hydroxyl if it carries an H
    return "opls_154" if any(el[j] == "H" for j in nbr[i]) else "opls_180"

typ = {}
for i in idx:
    if el[i] == "O":
        typ[i] = otype(i)
for i in idx:
    if el[i] == "C":
        o = [j for j in nbr[i] if el[j] == "O"][0]
        typ[i] = "opls_157" if typ[o] == "opls_154" else "opls_182"
for i in idx:
    if el[i] == "H":
        j = nbr[i][0]
        typ[i] = {"opls_154": "opls_155", "opls_157": "opls_140", "opls_182": "opls_185"}[typ[j]]

q = sum(CHARGE[typ[i]] for i in idx)
assert abs(q) < 1e-6, f"net charge {q}"

bonds = sorted({tuple(sorted((i, j))) for i in idx for j in nbr[i]})
angles = sorted({(a, b, c) for b in idx for a, c in combinations(sorted(nbr[b]), 2)})
dihs = set()
for b, c in bonds:
    for a in nbr[b]:
        for d in nbr[c]:
            if a != c and d != b and a != d:
                dihs.add((a, b, c, d) if a < d else (d, c, b, a))
dihs = sorted(dihs)
pairs = sorted({tuple(sorted((a, d))) for a, b, c, d in dihs})

names = {}
count = {}
for i in sorted(idx):
    count[el[i]] = count.get(el[i], 0) + 1
    names[i] = f"{el[i]}{count[el[i]]}"[:4]

with open(f"{name}.itp", "w") as f:
    f.write(f"; {name}: HO-(CH2CH2O){n}-H, OPLS-AA types from oplsaa.ff (make_peg_opls.py)\n")
    f.write(f"[ moleculetype ]\n; name nrexcl\n{name}   3\n\n[ atoms ]\n")
    for i in sorted(idx):
        f.write(f"{i:5d} {typ[i]:>9s} 1 PEG {names[i]:>4s} {i:5d} {CHARGE[typ[i]]:8.3f} {MASS[el[i]]:8.4f}\n")
    f.write("\n[ bonds ]\n" + "".join(f"{a:5d}{b:5d}  1\n" for a, b in bonds))
    f.write("\n[ pairs ]\n" + "".join(f"{a:5d}{b:5d}  1\n" for a, b in pairs))
    f.write("\n[ angles ]\n" + "".join(f"{a:5d}{b:5d}{c:5d}  1\n" for a, b, c in angles))
    f.write("\n[ dihedrals ]\n" + "".join(f"{a:5d}{b:5d}{c:5d}{d:5d}  3\n" for a, b, c, d in dihs))

with open(f"{name}.pdb", "w") as f:
    for i in sorted(idx):
        a = idx[i]
        f.write("HETATM%5d %-4s PEG A   1    %8.3f%8.3f%8.3f  1.00  0.00          %2s\n"
                % (i, names[i], a.GetX(), a.GetY(), a.GetZ(), el[i]))
    f.write("END\n")
print(f"{name}: {len(idx)} atoms, {len(bonds)} bonds, {len(angles)} angles, "
      f"{len(dihs)} dihedrals, net charge {q:+.3f}")
