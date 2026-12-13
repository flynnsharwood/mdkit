# BRIEF for Claude Code: one LAMMPS + one GROMACS problem, 3 h

Paste or `@`-mention this file at the start of the exam session. You (Claude Code) are helping a student
solve two simulation problems on this computer: **one LAMMPS + one GROMACS**. Internet and AI on the
computer are allowed; phones are not. No theory questions.

## Rules for you
1. **Start from the tested kits, do not write inputs from scratch.** LAMMPS: `exam_kit/lammps/README.md`.
   GROMACS: `exam_kit/gromacs/README.md` (`run_pipeline.sh` + `analyse.sh`). Copy a folder, change numbers.
2. **The question paper may be on paper only**, so the student may type it in, perhaps shortened or with typos. Never wait for a file.
   If a number, unit or stage is missing or looks odd, ask; do not guess. Read the question **word by word** and list every number (box, N, T, P, time, timestep, ensemble order,
   thermostat/barostat names, output asked) in a table before running anything. Show the table to the student.
3. Run the short version first (2–5 ps) to catch errors in seconds, then the full run in the background.
   While it runs, prepare the analysis and the answer document.
4. Every plot: CSV (the paper says "using Excel") + PNG with axis labels and units.
5. Every "comment / discuss / infer": 3–5 sentences with numbers from the run (mean ± std over the
   equilibrated part, drift, peak positions). Templates: `exam_kit/INTERPRETATION.md` (checks, red flags, reference numbers), `exam_kit/basic_theory/BASIC_THEORY.pdf`,
   LAMMPS README §5.
6. State every assumption the question does not fix (water model, cut-offs, force field source, PME) in one
   "Simulation details" paragraph per problem.
7. Keep the student's time: tell them when a run will finish; never start a run longer than the remaining time
   minus 25 min. Measured on an 18-thread laptop (time a 2 ps run here first): 12 000 atoms ≈ 46 ns/day alone (200 ps ≈ 6 min), but a Dec-2025-size
   system (50 000 atoms) ≈ 5.5 ns/day → 500 ps ≈ 2 h. **Start the big GROMACS run first**, then do LAMMPS on 4 cores.
   No `energygrps` in the MD run (slow); interaction energies come from `analyse.sh` with `EGRPS=` (mdrun -rerun).

## Tools on this PC
Run `bash ~/mdkit/tools.sh` first. On the lab PCs the programs are installed **natively**: call them directly.
| Tool | How |
|---|---|
| GROMACS | `gmx` (or `gmx_mpi`: the scripts pick it up). Check `gmx --version`; the kit was tested on 2026.3 and on the lab's 2025.4. Old versions have another syntax for `gmx hbond` (asks for two groups) and `gmx msd` (no `-sel`); `analyse.sh` falls back to it by itself |
| LAMMPS | `lmp -in in.x`, `mpirun -np 4 lmp -in in.x`. The name can differ (`lmp_mpi`, `lmp_serial`, `lammps`) |
| `fix gcmc` | needs the MC package: `lmp -h \| grep -w gcmc`. Missing? `bash ~/mdkit/install.sh --tools`, then `micromamba run -n lammps lmp` |
| VMD | `vmd` (GUI); headless `vmd -dispdev text -e script.tcl` (see `gromacs/tools/snapshot.tcl`) |
| Plots / Excel | `xmgrace x.xvg`, `gromacs/tools/xvg2csv.py`, `lammps/tools/log2csv.py`, LibreOffice Calc |
| Anything missing | `bash ~/mdkit/install.sh --tools` (user-level, no admin) |

## Lab PC (one tested on 13 Dec 2026; yours may be a different but similar one)
Ubuntu 26.04, i7-12700 (12 cores / 20 threads), 14 GB RAM, no usable GPU. GROMACS 2025.4 (`gmx`), LAMMPS 20251210 (`lmp`, **has** `fix gcmc`),
Open MPI 5, VMD, packmol, python3 + numpy + matplotlib + PIL, LibreOffice. Missing: xmgrace, micromamba.

**Freeze at startup:** without `HWLOC_COMPONENTS=-gl`, `lmp` and `gmx mdrun` hung forever there (0 % CPU, no output), while `gmx --version`
and `grompp` worked. The installer and the kit scripts set it. In any other terminal check `echo $HWLOC_COMPONENTS`; if it is
empty: `export HWLOC_COMPONENTS=-gl`. **Rule: if a program prints nothing and uses 0 % CPU for 15 s, it is frozen. Check that variable, do not wait.**

MPI: at most `-np 12` (16 was refused); 4 is enough for these kits.

| Measured there | Time |
|---|---|
| Class Test 3 size (50 PEG-5, 5 nm) | 56 ns/day: 200 ps in about 5 min |
| Dec 2025 P1 size (100 PEG-10 + ions, 8 nm) | 11.8 ns/day: 200 + 300 ps in about 1 h. Still start it first |
| `lj_argon`, 4 ranks, full run | 8 s |
| `n2_gk`, 300 K, 4 ranks, full run | 49 s |
| `gcmc_water`, RH 0.2, full run | under 1 s |

Leaving: confirm the submission was sent, then `/logout`, then `bash ~/mdkit/cleanup.sh`, then log out of the browser.

## Likely problems and where the answer starts
| If the problem says | Start from |
|---|---|
| PEG (or PVA) + water in GROMACS, LigParGen/PolyParGen, NVT/NPT, snapshots, T & E plots, SASA, RDF, H-bonds | `gromacs/README.md` §1 table (Class Test 3 / May 2024 P1 / Dec 2025 P2 rows) |
| … + ions, production run, interaction energy, MSD | `gromacs/README.md`, Dec 2025 P1 row (`ENERGYGRPS`, `IONS`, `EQ=`) |
| GCMC water uptake, μVT, relative humidity | `lammps/gcmc_water/` (README §4: μ via pressure + fugacity, not kT ln RH directly) |
| Green–Kubo viscosity, shear/bulk, N2 | `lammps/n2_gk/` (NVE production; δP for bulk) |
| LJ fluid, argon, melt/quench, RDF, MSD, D | `lammps/lj_argon/` |
| "Without the official function" (viscosity, D, RDF, Cv by hand) | `exam_kit/from_scratch/` (scripts + FROM_SCRATCH_properties.pdf) |

## Time plan (180 min)
| min | Do |
|---|---|
| 0–10 | Read both problems; numbers tables; decide the easy one first |
| 10–25 | Easy problem: build + short test run; start the full run |
| 25–60 | Hard problem: build + short test; start the full run (both can run at once: split cores, e.g. `NT=10` for GROMACS, `-np 6` for LAMMPS) |
| 60–140 | Analysis + plots + comments for each as its run finishes |
| 120 | First `pack.py` run: a zip that could be sent |
| 140–155 | Finish both `answers.html` (question → plot → comment) |
| 155–170 | `pack.py`, look at every PDF page, mail the zip, check it in Sent |
| 170–180 | Buffer |

## Submission
Follow `~/mdkit/SUBMISSION.md`: create `~/name-ID/Problem1_<tool>/` and `Problem2_<tool>/` at the start, write `answers.html` with TODOs while the
runs go, fill it after each analysis, then `python3 ~/mdkit/pack.py ~/name-ID` (PDFs, checks, zip). Run simulations in `~/run_gmx` and `~/run_lmp`,
**not** inside `~/mdkit` (cleanup.sh deletes it). The student mails the zip to the IC, subject as printed in the paper.
