#!/usr/bin/env bash
# Rebuild WEB_BUNDLE.md (everything claude.ai needs in one upload).
cd "$(dirname "$0")"
{ echo "# mdkit bundle: the files of https://github.com/flynnsharwood/mdkit in one document"; echo "Paths are relative to ~/mdkit on the PC the student is using."
for f in WEB_PROMPT.md exam_kit/EXAM_BRIEF.md exam_kit/gromacs/README.md exam_kit/gromacs/run_pipeline.sh exam_kit/gromacs/analyse.sh exam_kit/gromacs/mdp/*.mdp exam_kit/gromacs/tools/snapshot.tcl exam_kit/lammps/README.md exam_kit/lammps/*/in.* exam_kit/lammps/gcmc_water/H2O.mol exam_kit/INTERPRETATION.md SUBMISSION.md; do
  printf '\n\n=================== FILE: %s\n' "$f"; cat "$f"; done; } > WEB_BUNDLE.md
wc -c WEB_BUNDLE.md
