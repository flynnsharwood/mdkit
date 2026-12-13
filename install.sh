#!/usr/bin/env bash
# MD exam kit: download + set up on a Linux PC or WSL. No admin rights needed. Safe to run twice.
#   bash install.sh            kit + Claude Code (GROMACS, LAMMPS, VMD are expected to be installed already)
#   bash install.sh --tools    also GROMACS / LAMMPS (with fix gcmc) / VMD through micromamba, only the missing ones
#   bash install.sh --kit      kit only (a few seconds)
#   bash install.sh --peg      also the offline PEG topology builder (only if LigParGen is down; large)
set -uo pipefail
# hwloc's OpenGL plugin can freeze lmp and gmx mdrun at startup (0 % CPU, no output): skip it
export HWLOC_COMPONENTS=-gl
REPO=https://github.com/flynnsharwood/mdkit
D="$HOME/mdkit"; BIN="$HOME/.local/bin"; mkdir -p "$BIN"; export PATH="$BIN:$PATH"
get() { if command -v curl >/dev/null; then curl -fsSL "$1"; else wget -qO- "$1"; fi; }
echo "== 1/4 kit -> $D"
mkdir -p "$D"; get "$REPO/archive/refs/heads/main.tar.gz" | tar xz --strip-components=1 -C "$D" || { echo "download failed: is the internet on?"; exit 1; }
[ "${1:-}" = "--kit" ] && { echo "done: cd $D"; exit 0; }
echo "== 2/4 Claude Code"
command -v claude >/dev/null || get https://claude.ai/install.sh | bash || echo "!! Claude Code did not install; use claude.ai in the browser: see ~/mdkit/WEB_PROMPT.md"
echo "== 3/4 simulation programs (only what is missing)"
need=()
if [ "${1:-}" = "--tools" ] || [ "${1:-}" = "--peg" ]; then
command -v gmx >/dev/null || command -v gmx_mpi >/dev/null || need+=(gromacs); command -v vmd >/dev/null || need+=(vmd)
{ command -v lmp >/dev/null && timeout 10 lmp -h </dev/null 2>/dev/null | grep -w gcmc >/dev/null; } || need+=(lammps)
[ "${1:-}" = "--peg" ] && need+=(pegtools)
fi
if [ ${#need[@]} -gt 0 ]; then
  command -v micromamba >/dev/null || { get https://micro.mamba.pm/api/micromamba/linux-64/latest | tar xj -C "$HOME/.local" bin/micromamba; }
  export MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"
  for n in "${need[@]}"; do
    [ -d "$MAMBA_ROOT_PREFIX/envs/$n" ] && { echo "have env $n"; continue; }
    case $n in
      gromacs)  p="gromacs numpy matplotlib pillow" ;;
      lammps)   p="lammps packmol numpy matplotlib" ;;
      vmd)      p="vmd" ;;
      pegtools) p="acpype ambertools openbabel rdkit" ;;
    esac
    echo "-- $n"; micromamba create -y -q -n "$n" -c conda-forge $p || echo "!! $n failed"
  done
fi
grep -q 'mdkit PATH' "$HOME/.bashrc" 2>/dev/null || printf '%s\n' '# mdkit PATH' 'export PATH="$HOME/.local/bin:$PATH" MAMBA_ROOT_PREFIX="${MAMBA_ROOT_PREFIX:-$HOME/micromamba}"' 'command -v micromamba >/dev/null && eval "$(micromamba shell hook -s bash)"' >> "$HOME/.bashrc"
grep -q 'HWLOC_COMPONENTS' "$HOME/.bashrc" 2>/dev/null || printf '%s\n' 'export HWLOC_COMPONENTS=-gl  # mdkit: stops lmp / gmx mdrun freezing at startup' >> "$HOME/.bashrc"
echo "== 4/4 check"; bash "$D/tools.sh"
echo; echo "Now open a NEW terminal, then:  cd ~/mdkit && claude"
