#!/usr/bin/env bash
# Analysis for the GROMACS problems. Run inside the run folder, `gmx` on the PATH.
#   bash ../analyse.sh npt1                  # analyse stage npt1 (default: the last stage)
#   EQ=npt1 bash ../analyse.sh npt2          # Dec 2025: post-equilibration snapshot from npt1
#   IONS="NA CL I" EGRPS="PEG SOL NA CL I" bash ../analyse.sh npt2   # + ion RDF/MSD, PEG-ion/water energies
# Output: analysis/*.xvg + *.csv (open in Excel) + *.png, snapshots/*.png, analysis/SUMMARY.txt
set -uo pipefail
# hwloc's OpenGL plugin can freeze lmp and gmx mdrun at startup (0 % CPU, no output): skip it
export HWLOC_COMPONENTS=-gl
# native gmx, gmx_mpi, or the micromamba env
command -v gmx >/dev/null || { if command -v gmx_mpi >/dev/null; then gmx() { gmx_mpi "$@"; }; else gmx() { micromamba run -n gromacs gmx "$@"; }; fi; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
ST=${1:-$(cat LAST_STAGE)}
POLY=${POLY:-PEG}              # residue name of the polymer (LigParGen gives UNK unless renamed)
IONS=${IONS:-}
EQ=${EQ:-}                     # stage whose end = "post-equilibration" structure
BEGIN=${BEGIN:-}               # ps; RDF/MSD from here (default: second half of the stage)
mkdir -p analysis snapshots
A=analysis
T_END=$(gmx -quiet check -f $ST.xtc 2>&1 | awk '/^Step/{n=$2; dt=$3} END{print (n-1)*dt}')
T0=$(gmx -quiet dump -f $ST.xtc -e 0 2>/dev/null | awk '/frame 0/{f=1} f && /t=/{for(i=1;i<=NF;i++) if($i ~ /^t=/){sub("t=","",$i); print $i; exit}}')
T0=${T0:-0}; BEGIN=${BEGIN:-$(python3 -c "print(${T0} + ${T_END}/2)")}
echo "stage $ST: t = $T0 .. $(python3 -c "print($T0+$T_END)") ps; equilibrated part from $BEGIN ps" | tee $A/SUMMARY.txt
xvg() { python3 "$HERE/tools/xvg2csv.py" "$@" | tee -a $A/SUMMARY.txt; }

# 1. snapshots (polymer only), whole molecules
for g in initial.gro $ST.gro; do [ -f $g ] && ! grep -qE "^ *[0-9]+$POLY " $g && echo "!! $g has no residue '$POLY': its snapshot will be EMPTY. Rename the residue in it, or set POLY= (names there: $(awk 'NR>2 && NF>3{sub(/^[0-9]+/,"",$1); print $1}' $g | sort -u | head -5 | tr '\n' ' '))" | tee -a $A/SUMMARY.txt; done
gmx -quiet trjconv -s $ST.tpr -f $ST.gro -o final_whole.gro -pbc mol <<< "0" >/dev/null 2>&1
snap() { echo quit | SNAP_IN="$1" SNAP_OUT="snapshots/$2" SNAP_SEL="resname $POLY" ${VMD_CMD:-$(command -v vmd >/dev/null && echo vmd || echo micromamba run -n vmd vmd)} -dispdev text -e "$HERE/tools/snapshot.tcl" >/dev/null 2>&1
         python3 -c "from PIL import Image; Image.open('snapshots/$2.tga').save('snapshots/$2.png')" && rm -f snapshots/$2.tga; }
snap initial.gro initial
[ -n "$EQ" ] && { gmx -quiet trjconv -s $EQ.tpr -f $EQ.gro -o eq_whole.gro -pbc mol <<< "0" >/dev/null 2>&1; snap eq_whole.gro post_equilibration; }
snap final_whole.gro final
echo "snapshots: $(ls snapshots | tr '\n' ' ')" | tee -a $A/SUMMARY.txt

# 2. temperature, total energy (+ potential, pressure, density)
printf "Temperature\nTotal-Energy\nPotential\nPressure\nDensity\n\n" | gmx -quiet energy -f $ST.edr -o $A/energy_$ST.xvg >/dev/null 2>&1
xvg $A/energy_$ST.xvg

# 3. SASA of the polymer (surface = polymer only)
gmx -quiet sasa -s $ST.tpr -f $ST.xtc -surface "resname $POLY" -o $A/sasa_$ST.xvg >/dev/null 2>&1
xvg $A/sasa_$ST.xvg

# 4. RDF: water oxygen around polymer atoms (equilibrated part) + coordination number
gmx -quiet rdf -s $ST.tpr -f $ST.xtc -b $BEGIN -ref "resname $POLY" -sel "resname SOL and name OW" \
    -o $A/rdf_${POLY}_water_$ST.xvg -cn $A/cn_${POLY}_water_$ST.xvg >/dev/null 2>&1
xvg $A/rdf_${POLY}_water_$ST.xvg --peaks
# RDF around the polymer's oxygens only (the H-bonding sites): sharper first peak
gmx -quiet rdf -s $ST.tpr -f $ST.xtc -b $BEGIN -ref "resname $POLY and name \"O.*\"" -sel "resname SOL and name OW" \
    -o $A/rdf_${POLY}O_water_$ST.xvg >/dev/null 2>&1
xvg $A/rdf_${POLY}O_water_$ST.xvg --peaks

# 5. hydrogen bonds polymer-water vs time
gmx -quiet hbond -s $ST.tpr -f $ST.xtc -r "resname $POLY" -t "resname SOL" -num $A/hbnum_${POLY}_water_$ST.xvg -o $A/hbond.ndx >/dev/null 2>&1
# older GROMACS: two groups on stdin instead of -r/-t
HB=$A/hbnum_${POLY}_water_$ST.xvg
if [ ! -s "$HB" ]; then
  gmx -quiet select -s $ST.tpr -select "resname $POLY; resname SOL" -on $A/hb_groups.ndx >/dev/null 2>&1
  for c in hbond hbond-legacy; do [ -s "$HB" ] || printf "0\n1\n" | gmx -quiet $c -s $ST.tpr -f $ST.xtc -n $A/hb_groups.ndx -num "$HB" >/dev/null 2>&1; done
fi
xvg $A/hbnum_${POLY}_water_$ST.xvg

# 6. MSD -> diffusion coefficient (water; ions if given). Per-molecule COM for water.
gmx -quiet msd -s $ST.tpr -f $ST.xtc -b $BEGIN -sel "resname SOL" -seltype mol_com -o $A/msd_water_$ST.xvg >$A/msd_water.log 2>&1
if [ ! -s $A/msd_water_$ST.xvg ]; then   # older GROMACS: group on stdin
  gmx -quiet select -s $ST.tpr -select "resname SOL and name OW" -on $A/ow.ndx >/dev/null 2>&1
  echo 0 | gmx -quiet msd -s $ST.tpr -f $ST.xtc -n $A/ow.ndx -b $BEGIN -o $A/msd_water_$ST.xvg >$A/msd_water.log 2>&1
fi
grep -E "D\[" $A/msd_water.log | sed "s/$/\n/" | tee -a $A/SUMMARY.txt
xvg $A/msd_water_$ST.xvg
for ion in $IONS; do
  gmx -quiet msd -s $ST.tpr -f $ST.xtc -b $BEGIN -sel "resname $ion" -o $A/msd_${ion}_$ST.xvg >$A/msd_$ion.log 2>&1
  grep -E "D\[" $A/msd_$ion.log | sed "s/$/\n/" | tee -a $A/SUMMARY.txt
  xvg $A/msd_${ion}_$ST.xvg
done

# 7. ion RDFs around the polymer
for ion in $IONS; do
  gmx -quiet rdf -s $ST.tpr -f $ST.xtc -b $BEGIN -ref "resname $POLY" -sel "resname $ion" -o $A/rdf_${POLY}_${ion}_$ST.xvg >/dev/null 2>&1
  xvg $A/rdf_${POLY}_${ion}_$ST.xvg --peaks
done

# 8. non-bonded interaction energies between groups (Dec 2025 P1 Q4).
#    EGRPS="PEG SOL NA CL I" (residue names): re-evaluates the saved trajectory with energy groups
#    (mdrun -rerun), so the MD itself runs at full speed without energygrps.
EGRPS=${EGRPS:-}
TERMS=$(printf "q\n" | gmx -quiet energy -f $ST.edr 2>&1 | grep -oE "(Coul|LJ)-SR:[A-Za-z0-9_]+-[A-Za-z0-9_]+" | sort -u)
EDR=$ST.edr
if [ -z "$TERMS" ] && [ -n "$EGRPS" ]; then
  sed "s/^energygrps .*/energygrps      = $EGRPS/" $ST.mdp > rerun_$ST.mdp
  grep -q "^energygrps" rerun_$ST.mdp || echo "energygrps      = $EGRPS" >> rerun_$ST.mdp
  gmx -quiet grompp -f rerun_$ST.mdp -c $ST.gro -p topol.top -o rerun_$ST.tpr -maxwarn 3 >$A/grompp_rerun.log 2>&1
  gmx -quiet mdrun -s rerun_$ST.tpr -rerun $ST.xtc -deffnm rerun_$ST >$A/mdrun_rerun.log 2>&1
  EDR=rerun_$ST.edr
  TERMS=$(printf "q\n" | gmx -quiet energy -f $EDR 2>&1 | grep -oE "(Coul|LJ)-SR:[A-Za-z0-9_]+-[A-Za-z0-9_]+" | sort -u)
fi
TERMS=$(echo "$TERMS" | grep -E ":$POLY-|-$POLY\$" | grep -vE ":$POLY-$POLY\$" || true)
if [ -n "$TERMS" ]; then
  printf "%s\n\n" "$TERMS" | gmx -quiet energy -f $EDR -o $A/inter_$ST.xvg >/dev/null 2>&1
  xvg $A/inter_$ST.xvg
  python3 - "$A/inter_$ST.csv" <<'PY' | tee -a $A/SUMMARY.txt
import csv, sys, collections
rows = list(csv.reader(open(sys.argv[1]))); head, data = rows[0], [[float(v) for v in r] for r in rows[1:]]
half = data[len(data)//2:]; tot = collections.defaultdict(float)
for j, h in enumerate(head[1:], 1):
    pair = h.split(":")[1]; tot[pair] += sum(r[j] for r in half) / len(half)
for pair, e in tot.items():
    print(f"   interaction energy {pair:12s} = Coul-SR + LJ-SR = {e:10.1f} kJ/mol (mean, 2nd half)")
PY
  echo "   (only short-range Coulomb + LJ are split by group; PME reciprocal is not)" | tee -a $A/SUMMARY.txt
fi
echo "done: $A/SUMMARY.txt"
