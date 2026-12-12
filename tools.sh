#!/usr/bin/env bash
# What can this PC run? One line per tool.
export PATH="$HOME/.local/bin:$PATH" MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
env_has() { [ -x "$MAMBA_ROOT_PREFIX/envs/$1/bin/$2" ]; }
row() { printf '%-12s %s\n' "$1" "$2"; }
tool() { # label, command, env
  if command -v "$2" >/dev/null; then row "$1" "OK   $2 ($(command -v "$2"))"
  elif env_has "$3" "$2"; then row "$1" "OK   micromamba run -n $3 $2"
  else row "$1" "MISSING"; fi; }
tool "Claude Code" claude -; if command -v gmx_mpi >/dev/null && ! command -v gmx >/dev/null; then row GROMACS "OK   gmx_mpi"; else tool GROMACS gmx gromacs; fi; tool LAMMPS lmp lammps; tool VMD vmd vmd; tool packmol packmol lammps; tool xmgrace xmgrace -
if env_has lammps lmp; then row "fix gcmc" "OK   micromamba run -n lammps lmp"
elif command -v lmp >/dev/null && lmp -h 2>/dev/null | grep -qw gcmc; then row "fix gcmc" "OK   lmp"; else row "fix gcmc" "MISSING (no MC package)"; fi
if python3 -c 'import numpy, matplotlib' 2>/dev/null; then row "plots" "OK   python3"
elif env_has gromacs python3; then row "plots" "OK   micromamba run -n gromacs python3"; else row "plots" "MISSING numpy/matplotlib (use Excel/LibreOffice on the .xvg files)"; fi
row "CPU threads" "$(nproc)"; row "free disk" "$(df -h "$HOME" | awk 'NR==2{print $4}')"
