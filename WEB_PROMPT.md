# No Claude Code on this PC? Use claude.ai in the browser

1. Get the kit: `curl -fsSL https://is.gd/mdkit26 | bash -s -- --kit` (or GitHub page > Code > Download ZIP, unzip to `~/mdkit`).
2. Open claude.ai, log in, start a new chat (best model), and **upload** `WEB_BUNDLE.md`. Then give the question: type it in (the paper may be on paper only), or upload it if there is a file.
3. Paste this:

> I have a 3 h open-book exam with one GROMACS and one LAMMPS problem; AI and internet are allowed. The uploaded bundle holds tested scripts that are also on this PC in ~/mdkit. gmx, lmp and vmd are installed natively. You cannot run anything here: I run your commands and paste the output back.
> I may have typed the question by hand from a printed paper: if a number, unit or stage is missing or looks odd, ask me. First list every number in the question in a table (N, box, T, P, time, timestep, ensembles, outputs asked). Then give me ONE copy-paste block at a time, starting from the kit's scripts and not from scratch, with a 2 to 5 ps test run before the full run. Wait for my output before the next block. After the runs, write the comments with my numbers, using INTERPRETATION.md.

4. When something fails, run this in the run folder and paste what it prints: `bash ~/mdkit/paste_me.sh`
5. For comments: paste `analysis/SUMMARY.txt` and upload the PNG plots.
