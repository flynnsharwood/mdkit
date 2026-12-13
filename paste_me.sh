#!/usr/bin/env bash
# Run in the folder where something failed; paste the output into the chat.
# hwloc's OpenGL plugin can freeze lmp and gmx mdrun at startup (0 % CPU, no output): skip it
export HWLOC_COMPONENTS=-gl
echo "## folder"; ls -t | head -25
echo "## versions"; { gmx --version 2>/dev/null || gmx_mpi --version 2>/dev/null; } | grep -m1 "GROMACS version"; timeout 10 lmp -h </dev/null 2>/dev/null | grep -m1 -i "large-scale"
for f in $(ls -t -- *.log log.* *.out 2>/dev/null | head -2); do echo "## last lines of $f"; tail -25 -- "$f"; done
echo "## errors"; grep -hiE -A6 "fatal error|^ERROR|not found" -- *.log log.* 2>/dev/null | tail -25
[ -f analysis/SUMMARY.txt ] && { echo "## analysis/SUMMARY.txt"; cat analysis/SUMMARY.txt; }
exit 0
