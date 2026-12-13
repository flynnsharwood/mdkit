#!/usr/bin/env bash
# GROMACS pipeline: polymer chains (+ ions) in water -> EM -> NVT/NPT stages.
# Tested Dec 2026 on GROMACS 2026.3 and, on a lab PC, 2025.4.
#
# Usage (from an empty run folder):
#   MOL=PEG5 MOLFILES=../tools NMOL=50 BOX=5 STAGES="npt:400:200" bash ../run_pipeline.sh
#
# Variables (defaults = Class Test 3 2026):
#   MOL       molecule name = basename of MOL.pdb/.gro + MOL.itp (LigParGen: rename UNK -> MOL, see README)
#   MOLFILES  folder holding MOL.pdb (or MOL.gro) and MOL.itp
#   NMOL      number of chains            BOX   cubic box edge in nm
#   IONS      e.g. "NA:100 CL:50 I:50" (OPLS-AA ion names in oplsaa.ff/ions.itp); empty = none
#   WATER     tip3p (default) | spce | spc   (all 3-site, filled from spc216.gro to ~1 g/cm3)
#   STAGES    space-separated ENS:T(K):TIME(ps)[:BARO], run in order after EM, e.g.
#               "nvt:400:100 npt:400:200"                      May 2024 P1 (NVT then NPT)
#               "npt:400:200"                                  Class Test 3 (NPT only)
#               "npt:400:200 npt:300:300"                      Dec 2025 P1 (equil + production)
#               "npt:400:200:Berendsen"                        Dec 2025 P2 (Berendsen barostat)
#             BARO = Parrinello-Rahman (default) | Berendsen | C-rescale
#   ENERGYGRPS  index groups = RESIDUE names, e.g. "PEG SOL NA CL I" -> interaction energies in gmx energy (CPU only)
#   DT        timestep in ps (default 0.001)      NT  threads for mdrun (default: all)
set -euo pipefail
# hwloc's OpenGL plugin can freeze lmp and gmx mdrun at startup (0 % CPU, no output): skip it
export HWLOC_COMPONENTS=-gl
# native gmx, gmx_mpi, or the micromamba env
command -v gmx >/dev/null || { if command -v gmx_mpi >/dev/null; then gmx() { gmx_mpi "$@"; }; else gmx() { micromamba run -n gromacs gmx "$@"; }; fi; }
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
MOL=${MOL:-PEG5}; MOLFILES=${MOLFILES:-$HERE/tools}; NMOL=${NMOL:-50}; BOX=${BOX:-5}
IONS=${IONS:-}; WATER=${WATER:-tip3p}; STAGES=${STAGES:-"npt:400:200"}
ENERGYGRPS=${ENERGYGRPS:-System}; DT=${DT:-0.001}; NT=${NT:-0}
NTFLAG=""; [ "$NT" != "0" ] && NTFLAG="-nt $NT"
log() { echo "== $(date +%H:%M:%S) $*"; }

# 1. one molecule -> .gro, then NMOL copies in the box
if [ -f "$MOLFILES/$MOL.gro" ]; then cp "$MOLFILES/$MOL.gro" mol.gro
else gmx -quiet editconf -f "$MOLFILES/$MOL.pdb" -o mol.gro >/dev/null 2>&1; fi
cp "$MOLFILES/$MOL.itp" .
log "insert $NMOL x $MOL in a ${BOX} nm box"
gmx -quiet insert-molecules -ci mol.gro -nmol "$NMOL" -box "$BOX" "$BOX" "$BOX" -try 200 -o box0.gro >insert.log 2>&1
grep -E "Added [0-9]+ molecules" insert.log || true
grep -q "Added $NMOL molecules" insert.log || { echo "!! fewer than $NMOL chains fit: bigger box, more -try, or a more compact chain"; exit 1; }

# 2. ions (single atoms) inserted before the water, so [molecules] order = chains, ions, water
cur=box0.gro; IONLINES=""
for spec in $IONS; do
  name=${spec%%:*}; num=${spec##*:}
  printf "ion\n1\n    1%-5s%5s    1   0.000   0.000   0.000\n   1.0   1.0   1.0\n" "$name" "$name" > ion_$name.gro
  gmx -quiet insert-molecules -f $cur -ci ion_$name.gro -nmol "$num" -try 500 -o box_$name.gro >/dev/null 2>&1
  cur=box_$name.gro; IONLINES+="$name $num"$'\n'
  log "inserted $num $name"
done

# 3. topology (OPLS-AA). A LigParGen .itp brings its own [ atomtypes ]: fine here, it is included
#    right after forcefield.itp and before any other [ moleculetype ].
cat > topol.top <<EOF
#include "oplsaa.ff/forcefield.itp"
#include "$MOL.itp"
#include "oplsaa.ff/$WATER.itp"
#include "oplsaa.ff/ions.itp"

[ system ]
$NMOL $MOL $( [ -n "$IONS" ] && echo "+ ions" ) in water

[ molecules ]
$MOL $NMOL
${IONLINES}
EOF

# 4. water at ~1 g/cm3 (spc216.gro is an equilibrated 3-site water box; solvate adds SOL to topol.top)
gmx -quiet solvate -cp $cur -cs spc216.gro -p topol.top -o solv.gro 2>&1 | grep -E "Number of solvent molecules|Density" || true
cp solv.gro initial.gro

# 5. EM
log "EM"
gmx -quiet grompp -f "$HERE/mdp/em.mdp" -c solv.gro -p topol.top -o em.tpr -maxwarn 2 >grompp_em.log 2>&1 || { tail -30 grompp_em.log; exit 1; }
gmx -quiet mdrun -deffnm em $NTFLAG >mdrun_em.log 2>&1
grep -E "Potential Energy|Maximum force" em.log | tail -2

# 6. stages
prev=em; k=0; prev_was_md=no
for st in $STAGES; do
  IFS=: read -r ens T ps baro <<<"$st"; baro=${baro:-Parrinello-Rahman}
  k=$((k+1)); name=${ens}${k}
  nsteps=$(python3 -c "print(round($ps/$DT))")
  src=$HERE/mdp/$ens.mdp
  if [ "$prev_was_md" = yes ]; then cont=yes; gv=no; else cont=no; gv=yes; fi
  sed -e "s/^nsteps .*/nsteps          = $nsteps/" -e "s/^dt .*/dt              = $DT/" \
      -e "s/^ref_t .*/ref_t           = $T/" -e "s/^gen_temp .*/gen_temp        = $T/" \
      -e "s/^continuation .*/continuation    = $cont/" -e "s/^gen_vel .*/gen_vel         = $gv/" \
      -e "s/^energygrps .*/energygrps      = $ENERGYGRPS/" \
      "$src" > $name.mdp
  [ "$ens" = npt ] && sed -i "s/^pcoupl .*/pcoupl          = $baro/" $name.mdp
  # Berendsen/C-rescale: tau_p 1.0 is the usual choice; P-R keeps 2.0
  [ "$ens" = npt ] && [ "$baro" != "Parrinello-Rahman" ] && sed -i "s/^tau_p .*/tau_p           = 1.0/" $name.mdp
  log "$name: $ens $T K, $ps ps ($nsteps steps)$( [ "$ens" = npt ] && echo ", barostat $baro")"
  tpr_extra=""; [ "$prev_was_md" = yes ] && tpr_extra="-t $prev.cpt"
  gmx -quiet grompp -f $name.mdp -c $prev.gro $tpr_extra -p topol.top -o $name.tpr -maxwarn 2 >grompp_$name.log 2>&1 || { tail -30 grompp_$name.log; exit 1; }
  grep -iE "^WARNING|^NOTE" -A3 grompp_$name.log | head -12 || true
  gmx -quiet mdrun -deffnm $name $NTFLAG >mdrun_$name.log 2>&1
  grep -E "Performance" $name.log || true
  prev=$name; prev_was_md=yes
done
echo "$prev" > LAST_STAGE
log "done. Stages: em $(ls -1 *.tpr | grep -v em.tpr | sed 's/.tpr//' | tr '\n' ' '). Next: bash $HERE/analyse.sh $prev"
