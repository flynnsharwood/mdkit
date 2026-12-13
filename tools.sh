#!/usr/bin/env bash
# What can this PC run? One line per tool. Every program start has a time limit, so this cannot hang.
# hwloc's OpenGL plugin can freeze lmp and gmx mdrun at startup (0 % CPU, no output): skip it
export HWLOC_COMPONENTS=-gl
export PATH="$HOME/.local/bin:$PATH" MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
env_has() { [ -x "$MAMBA_ROOT_PREFIX/envs/$1/bin/$2" ]; }
row() { printf '%-12s %s\n' "$1" "$2"; }
tool() { # label, command, env
  if command -v "$2" >/dev/null; then row "$1" "OK   $2 ($(command -v "$2"))"
  elif env_has "$3" "$2"; then row "$1" "OK   micromamba run -n $3 $2"
  else row "$1" "MISSING"; fi; }
tool "Claude Code" claude -; if command -v gmx_mpi >/dev/null && ! command -v gmx >/dev/null; then row GROMACS "OK   gmx_mpi"; else tool GROMACS gmx gromacs; fi; tool LAMMPS lmp lammps; tool VMD vmd vmd; tool packmol packmol lammps; tool xmgrace xmgrace -
if env_has lammps lmp; then row "fix gcmc" "OK   micromamba run -n lammps lmp"
elif command -v lmp >/dev/null; then
  h=$(timeout 10 lmp -h </dev/null 2>/dev/null); rc=$?
  if [ $rc -eq 124 ]; then row "LAMMPS run" "HANGS (no answer in 10 s; echo \$HWLOC_COMPONENTS must print -gl)"
  elif grep -qw gcmc <<<"$h"; then row "fix gcmc" "OK   lmp"; else row "fix gcmc" "MISSING (no MC package)"; fi
else row "fix gcmc" "MISSING (no LAMMPS)"; fi
# real start of mdrun: gmx --version works even on a PC where mdrun freezes
GMX=(); if command -v gmx >/dev/null; then GMX=(gmx); elif command -v gmx_mpi >/dev/null; then GMX=(gmx_mpi); elif env_has gromacs gmx; then GMX=(micromamba run -n gromacs gmx); fi
if [ ${#GMX[@]} -gt 0 ]; then
  t=$(mktemp -d); (
    cd "$t" || exit 1
    printf '%s\n' '#include "oplsaa.ff/forcefield.itp"' '#include "oplsaa.ff/spce.itp"' '[ system ]' 'water' '[ molecules ]' > t.top
    printf '%s\n' 'integrator = md' 'dt = 0.001' 'nsteps = 20' 'coulombtype = PME' 'rcoulomb = 0.8' 'rvdw = 0.8' 'gen_vel = yes' 'gen_temp = 300' > t.mdp
    timeout 20 "${GMX[@]}" -quiet solvate -cs spc216.gro -box 2 2 2 -p t.top -o t.gro </dev/null >log 2>&1 &&
    timeout 20 "${GMX[@]}" -quiet grompp -f t.mdp -c t.gro -p t.top -o t.tpr -maxwarn 5 </dev/null >>log 2>&1 || exit 1
    timeout 20 "${GMX[@]}" -quiet mdrun -s t.tpr -nsteps 20 -deffnm o </dev/null >>log 2>&1 ); rc=$?
  case $rc in 0) row "mdrun" "OK   20 steps of water ran"; rm -rf "$t" ;; 124) row "mdrun" "HANGS (no end in 20 s; echo \$HWLOC_COMPONENTS must print -gl)" ;; *) row "mdrun" "FAILED (exit $rc), see $t/log" ;; esac
fi
if python3 -c 'import numpy, matplotlib' 2>/dev/null; then row "plots" "OK   python3"
elif env_has gromacs python3; then row "plots" "OK   micromamba run -n gromacs python3"; else row "plots" "MISSING numpy/matplotlib (use Excel/LibreOffice on the .xvg files)"; fi
row "CPU threads" "$(nproc)"; row "free disk" "$(df -h "$HOME" | awk 'NR==2{print $4}')"
