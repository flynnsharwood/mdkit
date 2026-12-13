# mdkit bundle: the files of https://github.com/flynnsharwood/mdkit in one document
Paths are relative to ~/mdkit on the PC the student is using.


=================== FILE: WEB_PROMPT.md
# No Claude Code on this PC? Use claude.ai in the browser

1. Get the kit: `curl -fsSL https://is.gd/mdkit26 | bash -s -- --kit` (or GitHub page > Code > Download ZIP, unzip to `~/mdkit`).
2. Open claude.ai, log in, start a new chat (best model), and **upload** `WEB_BUNDLE.md`. Then give the question: type it in (the paper may be on paper only), or upload it if there is a file.
3. Paste this:

> I have a 3 h open-book exam with one GROMACS and one LAMMPS problem; AI and internet are allowed. The uploaded bundle holds tested scripts that are also on this PC in ~/mdkit. gmx, lmp and vmd are installed natively. You cannot run anything here: I run your commands and paste the output back.
> I may have typed the question by hand from a printed paper: if a number, unit or stage is missing or looks odd, ask me. First list every number in the question in a table (N, box, T, P, time, timestep, ensembles, outputs asked). Then give me ONE copy-paste block at a time, starting from the kit's scripts and not from scratch, with a 2 to 5 ps test run before the full run. Wait for my output before the next block. After the runs, write the comments with my numbers, using INTERPRETATION.md.

4. When something fails, run this in the run folder and paste what it prints: `bash ~/mdkit/paste_me.sh`
5. For comments: paste `analysis/SUMMARY.txt` and upload the PNG plots.


=================== FILE: exam_kit/EXAM_BRIEF.md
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


=================== FILE: exam_kit/gromacs/README.md
# GROMACS kit (tested Dec 2026 on GROMACS 2026.3; pipeline and analysis also pass on the lab PC's 2025.4)

The GROMACS problem will look like **Class Test 3 (2026)** = **May 2024 P1** without the NVT stage
(50 PEG-5 in 5 nm water box, 400 K, 1 bar, 200 ps), or the harder **Dec 2025 P1**
(100 PEG-10 + 100 Na⁺ + 50 Cl⁻ + 50 I⁻ in 8 nm, NPT 400 K equilibration then NPT 300 K production,
+ interaction energies + MSD) or **Dec 2025 P2** (PVA-5 + water, Berendsen barostat).

**Hand this README and `../EXAM_BRIEF.md` to Claude Code first.** Theory for the comments:
`../basic_theory/BASIC_THEORY.pdf` (§ RDF, SASA, H-bonds, interaction energy, MSD all have a comment template).

## 0. Before you start (2 min)
| Check | Command | Expected |
|---|---|---|
| GROMACS | `gmx --version \| head -5` | a version line (tested on 2026.3 and 2025.4) |
| VMD | `vmd -dispdev text -e /dev/null` | "Exiting normally" |
| Python plots | `python3 -c "import numpy, matplotlib, PIL"` | no error |
| Offline PEG builder (only if LigParGen is down) | `micromamba run -n pegtools python3 tools/make_peg_opls.py 5` | `PEG5: 38 atoms ... net charge -0.000` |

## 1. The pipeline: three commands
```bash
mkdir run_ct3 && cd run_ct3
# (a) topology: LigParGen (exam) or tools/make_peg_opls.py (offline). Files: PEG5.pdb (or .gro) + PEG5.itp
MOL=PEG5 MOLFILES=../tools NMOL=50 BOX=5 STAGES="npt:400:200" bash ../run_pipeline.sh
bash ../analyse.sh                    # analyses the last stage
```
`run_pipeline.sh`: insert NMOL chains → insert ions → `topol.top` (OPLS-AA + TIP3P + OPLS ions) →
`gmx solvate` with `spc216.gro` (≈ 1 g/cm³) → EM (steepest descent, Fmax < 1000) → each stage of `STAGES`.
Each stage = `ENS:T:ps[:BAROSTAT]`; the first MD stage generates velocities, later ones continue from the checkpoint.

| Question | STAGES / options | Run time here (18 cores) |
|---|---|---|
| Class Test 3 (NPT only) | `STAGES="npt:400:200"` | ≈ 7 min (≈ 46 ns/day, 12 000 atoms) |
| May 2024 P1 (NVT 100 ps → NPT 200 ps) | `STAGES="nvt:400:100 npt:400:200"` | ≈ 10 min |
| Dec 2025 P1 | `MOL=PEG10 NMOL=100 BOX=8 IONS="NA:100 CL:50 I:50" STAGES="npt:400:200 npt:300:300" ENERGYGRPS="PEG SOL NA CL I"` then `EQ=npt1 IONS="NA CL I" bash ../analyse.sh npt2` | see §4 |
| Dec 2025 P2 (Berendsen) | `MOL=PVA5 NMOL=100 BOX=6 STAGES="npt:400:200:Berendsen"` | ≈ 10 min |

Thermostat is always V-rescale (τ_T 0.1 ps); barostat Parrinello–Rahman (τ_P 2 ps) unless the stage says
`Berendsen` or `C-rescale` (τ_P 1 ps). dt = 0.001 ps, constraints h-bonds, PME, cut-offs 1.0 nm, DispCorr EnerPres.
Edit `mdp/*.mdp` if the question sets something else. Frames every 1 ps (`nstxout-compressed 1000`), energies every 0.1 ps.

## 2. LigParGen in the exam (what to click, what to change)
1. https://zarbi.chem.yale.edu/ligpargen/ → SMILES. **PEG-n = `O` + `CCO`×n**: PEG-5 `OCCOCCOCCOCCOCCO`, PEG-10 = `O` + `CCO`×10.
   **PVA-5** (H-capped, 5 × CH2–CH(OH)) = `CC(O)CC(O)CC(O)CC(O)CC(O)` (hold the head-to-tail order). Charges: 1.14*CM1A-LBCC (neutral). Optimisation: 0.
2. Download the **GROMACS** files: `UNK_xxxx.gro` + `UNK_xxxx.itp` (also `.top`; you do not need it).
3. Rename for the pipeline: `PEG5.gro`, `PEG5.itp`; in the `.itp`, change the molecule name under `[ moleculetype ]`
   from `UNK` to `PEG5`, and the residue name in the `[ atoms ]` column 4 **and** in the `.gro` from `UNK` to `PEG`
   (`sed -i 's/UNK/PEG/g' PEG5.gro; sed -i 's/UNK/PEG/' ...`; or keep `UNK` and run `POLY=UNK bash ../analyse.sh`).
4. The LigParGen `.itp` starts with its own `[ atomtypes ]` (types `opls_8xx`): fine, `topol.top` includes it right
   after `oplsaa.ff/forcefield.itp`. If grompp says *"Atomtype opls_8xx was defined previously"* → rename them
   (e.g. `sed -i 's/opls_8/lpg_8/g' PEG5.itp`).
5. **PolyParGen** (May 2024 wording) is the polymer front-end of the same server: same OPLS-AA output, same steps.
6. LigParGen down? `micromamba run -n pegtools python3 tools/make_peg_opls.py 10` gives PEG10.pdb/.itp with standard
   OPLS-AA types from GROMACS's own `oplsaa.ff` (ether/alcohol types, neutral groups). Say in the answer which one you used.

## 3. Analysis: what `analyse.sh` writes (all in `analysis/` and `snapshots/`)
| Question part | File(s) | Command inside |
|---|---|---|
| Snapshots initial / post-equilibration / final, PEG only | `snapshots/initial.png`, `post_equilibration.png` (with `EQ=`), `final.png` | `trjconv -pbc mol` (whole chains) + VMD Licorice of `resname PEG`, TachyonInternal |
| T and total energy vs time (+ potential, P, density) | `energy_<stage>.csv/.png` | `gmx energy` → Temperature, Total-Energy, Potential, Pressure, Density |
| SASA of PEG vs time | `sasa_<stage>.csv/.png` | `gmx sasa -surface "resname PEG"` |
| RDF PEG–water (after equilibration) | `rdf_PEG_water_*.csv` (all PEG atoms), `rdf_PEGO_water_*.csv` (PEG oxygens → sharp H-bond peak), `cn_*.xvg` | `gmx rdf -b <half> -ref "resname PEG" -sel "resname SOL and name OW"` |
| H-bonds PEG–water vs time | `hbnum_PEG_water_*.csv/.png` | `gmx hbond -r "resname PEG" -t "resname SOL" -num` (2026 syntax; old `-num` + group prompts is gone) |
| MSD water (+ ions) → D | `msd_water_*.csv`, `msd_NA_*.csv`, …; D in `SUMMARY.txt` | `gmx msd -sel "resname SOL" -seltype mol_com` |
| RDF ions around PEG | `rdf_PEG_CL_*.csv`, … | `gmx rdf -ref "resname PEG" -sel "resname CL"` |
| Interaction energy PEG–ions, PEG–water | `inter_<stage>.csv` | needs `ENERGYGRPS` in the run; `gmx energy` → `Coul-SR:PEG-SOL` + `LJ-SR:PEG-SOL`, … |

`SUMMARY.txt` lists, per curve, mean ± std over the second half and the drift: copy those numbers into the comments.
Every `.csv` opens directly in Excel ("plot using Excel": insert → scatter with lines). `tools/xvg2csv.py any.xvg`
converts any other `.xvg`. GUI alternative to the snapshots: VMD → Graphics → Representations → Selected Atoms
`resname PEG` → Licorice → File → Render → TachyonInternal.

## 4. Tested results (11 Dec 2026, an 18-thread laptop, OPLS-AA via make_peg_opls.py, TIP3P)
**Speed decides the exam plan.** ns/day from `grep Performance *.log`; time = ps ÷ (ns/day) × 86.4 s.
| System | Atoms | ns/day here | 200 ps takes | Note |
|---|---|---|---|---|
| Class Test 3: 50 PEG-5 + 3 400 water, 5 nm | 12 100 | 46 alone, 9 with LAMMPS + another gmx running | 6 min alone, 31 min loaded | |
| Dec 2025 P1: 100 PEG-10 + 200 ions + 14 200 water, 8 nm | 50 300 | ≈ 5.5 (14 threads, LAMMPS running) | ≈ 50 min; the asked 200 + 300 ps ≈ 2 h | **start it in the first 20 min**; run LAMMPS on few cores meanwhile |
`mdrun` prints the expected finish time in `<stage>.log` after a few hundred steps: check it, and if the run cannot
finish with 40 min to spare, shorten the production (e.g. 300 → 100 ps) and state it in the answer.
Energy groups slow the MD several-fold: leave them out of the run; `analyse.sh` gets the interaction energies with a
`-rerun` of the saved trajectory (`EGRPS=...`).

**Class Test 3 / May 2024 P1** (`classtest3_peg5/`, full 200 ps NPT at 400 K, 1 bar, from EM):
| Quantity (equilibrated half, 100–200 ps) | Value |
|---|---|
| T | 399.8 ± 3.7 K (set 400; reached within ~2 ps) |
| Total energy | −70 940 ± 670 kJ/mol, drift +0.16 kJ/mol/ps (≈ 0 relative to the fluctuation) |
| Pressure | 10 ± 239 bar (set 1: big fluctuations are normal for 12 000 atoms) |
| Density | 890 ± 6 kg/m³ (superheated water at 400 K; starts at 972) |
| SASA of PEG | 188.8 ± 3.6 nm² (≈ 3.8 nm² per chain) |
| RDF PEG oxygens → water O | first peak 0.286 nm (H-bond distance), first minimum 0.348 nm |
| H-bonds PEG–water | 257 ± 10 (≈ 5.1 per chain, ≈ 0.86 per PEG oxygen) |
| D of water (MSD) | 1.40 × 10⁻⁴ cm²/s (TIP3P at 400 K; TIP3P overestimates D) |

**Dec 2025 P1** (`dec2025_p1/`, **shortened**: NPT 400 K 20 ps → NPT 300 K 30 ps instead of 200 + 300 ps, to test the
pipeline; numbers are only indicative). Command: `MOL=PEG10 NMOL=100 BOX=8 IONS="NA:100 CL:50 I:50" STAGES="npt:400:20 npt:300:30" bash ../run_pipeline.sh`
then `EQ=npt1 IONS="NA CL I" EGRPS="PEG SOL NA CL I" bash ../analyse.sh npt2`.
| Quantity (production, 15–30 ps) | Value |
|---|---|
| T / density | 300.2 ± 1.4 K / 1027 ± 3 kg/m³ (salt + PEG raise it above water's 997) |
| SASA PEG-10 | 737 nm² |
| RDF PEG oxygens → water O | first peak 0.282 nm, g = 1.01; first minimum 0.352 nm |
| H-bonds PEG–water | 1081 ± 18 (≈ 10.8 per chain) |
| D (10⁻⁵ cm²/s) | water 4.4, Na⁺ 2.5, Cl⁻ 2.8, I⁻ 3.5 (±0.6–0.9: far too short a run for ions) |
| Interaction energy (Coul-SR + LJ-SR) | PEG–water −39 700, PEG–Na⁺ −459, PEG–I⁻ −171, PEG–Cl⁻ −80 kJ/mol |
| Snapshots | `snapshots/initial.png`, `post_equilibration.png`, `final.png` |
Reading: Na⁺ binds most strongly to PEG (ether oxygens coordinate cations, as in crown ethers); of the anions the
large, soft I⁻ interacts more with PEG than Cl⁻ (Cl⁻ stays hydrated). Ion RDFs on 30 ps are noisy: on the full run, quote
the first peak from the plot, not the automatic finder.

## 5. Traps (each one cost a failed run or a wrong number)
- **gen_vel + Parrinello–Rahman** straight after EM (Class Test 3 has no NVT): grompp *warns* ("P-R can be unstable for
  equilibration"); the pipeline passes `-maxwarn 2` and the run was stable. If it crashes ("LINCS warnings", "particles
  moved more than..."), run `npt:400:20:C-rescale` first, then the asked NPT: say so in the answer.
- **Pressure coupling keys in an NVT mdp** → "Pressure coupling incorrect number of values": the pipeline only sets the
  barostat for `npt` stages.
- **Water at 400 K and 1 bar** is a superheated liquid in a 200 ps run: density ≈ 0.9 g/cm³ instead of 1, larger
  volume fluctuations (BASIC_THEORY §4). Not an error.
- **Broken chains in the final snapshot**: molecules cross the periodic box → always `trjconv -pbc mol` first (done).
- **`gmx hbond` in GROMACS ≥ 2024** takes selections `-r`/`-t`, not the old interactive groups. Old tutorials are wrong.
- **Interaction energies need `energygrps` set before the run** (CPU only; no GPU). Forgot it? Re-run without
  recomputing the trajectory: `gmx grompp` with `energygrps = PEG SOL NA CL I` → `gmx mdrun -rerun npt2.xtc -s rerun.tpr`.
  Only Coul-SR + LJ-SR are split by group (PME reciprocal is not): state it.
- **Insert ions before the water** (done): `gmx genion` instead needs one call per anion type and a grompp each time.
- **`[ molecules ]` order must match the `.gro`**: chains, then ions, then SOL (the pipeline writes it that way).
- **I⁻ exists in OPLS-AA** (`opls_403` in `oplsaa.ff/ions.itp`, molecule name `I`), Na⁺ = `NA`, Cl⁻ = `CL`.
- **gmx msd fit range**: D is fitted from 10 % to 90 % of the lag time by default; on 300 ps that is noisy for ions
  (only 50–100 of them). Quote D with the ± and say the run is short.

## 6. Submission (rules of the past papers)
Folder per problem (`Problem1_GROMACS/`: inputs `*.mdp`, `topol.top`, `*.itp`, `initial.gro`, final `*.gro`,
`analysis/`, `snapshots/`, a `answers.docx/.pdf` with plots + comments), master folder `name-ID`, zip, email to the IC
with the subject in the paper. Do not include `.trr`/`.cpt` (large); `.xtc` only if small.


=================== FILE: exam_kit/gromacs/run_pipeline.sh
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


=================== FILE: exam_kit/gromacs/analyse.sh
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


=================== FILE: exam_kit/gromacs/mdp/em.mdp
; Energy minimisation (steepest descent)
integrator      = steep
emtol           = 1000.0        ; stop when max force < 1000 kJ/mol/nm
emstep          = 0.01
nsteps          = 50000
cutoff-scheme   = Verlet
nstlist         = 10
coulombtype     = PME
rcoulomb        = 1.0
rvdw            = 1.0
pbc             = xyz


=================== FILE: exam_kit/gromacs/mdp/npt.mdp
; NPT: velocity rescale thermostat + Parrinello-Rahman barostat
integrator      = md
dt              = 0.001
nsteps          = 200000        ; 200 ps
nstxout-compressed = 1000
nstenergy       = 100
nstlog          = 1000
continuation    = yes           ; set by run_pipeline.sh: yes after NVT, no straight after EM
gen_vel         = no
gen_temp        = 400
gen_seed        = -1
constraints     = h-bonds
constraint_algorithm = lincs
cutoff-scheme   = Verlet
nstlist         = 10
coulombtype     = PME
rcoulomb        = 1.0
rvdw            = 1.0
DispCorr        = EnerPres
tcoupl          = V-rescale
tc-grps         = System
tau_t           = 0.1
ref_t           = 400
pcoupl          = Parrinello-Rahman   ; or Berendsen / C-rescale if the question says so
pcoupltype      = isotropic
tau_p           = 2.0
ref_p           = 1.0
compressibility = 4.5e-5
refcoord_scaling = com
pbc             = xyz
energygrps      = System        ; run_pipeline.sh sets e.g. "PEG SOL NA CL I" for interaction energies


=================== FILE: exam_kit/gromacs/mdp/nvt.mdp
; NVT equilibration: velocity rescale thermostat
integrator      = md
dt              = 0.001         ; ps (question: 0.001 ps)
nsteps          = 100000        ; 100 ps = nsteps * dt
nstxout-compressed = 1000       ; frame every 1 ps -> xtc
nstenergy       = 100
nstlog          = 1000
continuation    = no
gen_vel         = yes
gen_temp        = 400
gen_seed        = -1
constraints     = h-bonds
constraint_algorithm = lincs
cutoff-scheme   = Verlet
nstlist         = 10
coulombtype     = PME
rcoulomb        = 1.0
rvdw            = 1.0
DispCorr        = EnerPres
tcoupl          = V-rescale
tc-grps         = System
tau_t           = 0.1
ref_t           = 400
pcoupl          = no
pbc             = xyz


=================== FILE: exam_kit/gromacs/tools/snapshot.tcl
# VMD snapshot of selected molecules, no GUI needed.
#   SNAP_IN=initial.gro SNAP_OUT=snap_initial SNAP_SEL="resname PEG" micromamba run -n vmd vmd -dispdev text -e snapshot.tcl
# Writes snap_initial.tga (TachyonInternal); analyse.sh converts it to .png.
# In the GUI instead: Graphics > Representations > Selected Atoms "resname PEG", Drawing Method CPK/Licorice;
# File > Render > TachyonInternal.
set gro  $env(SNAP_IN)
set out  $env(SNAP_OUT)
set sel  $env(SNAP_SEL)
mol new $gro waitfor all
mol delrep 0 top
mol representation Licorice 0.2 12 12
mol color Name
mol selection $sel
mol addrep top
# periodic box outline
# box outline: in the GUI run "pbc box" in the Tk console (pbctools stops headless scripts)
color Display Background white
display projection Orthographic
# (no "display resize": it silently ends headless VMD scripts)
axes location Off
display resetview
rotate x by -20
rotate y by 25
scale by 1.3
render TachyonInternal $out.tga
# (no quit here: analyse.sh pipes "quit" on stdin; VMD skipped the render otherwise)


=================== FILE: exam_kit/lammps/README.md
# LAMMPS kit (tested 10 Dec 2026)

The LAMMPS problem will look like May 2024 P2 (GCMC water uptake) or P3 (Green–Kubo viscosity of N2), or a lab-style LJ fluid run (Demo 1–3). Each folder below has a **tested input**, its **outputs from a real run**, and the commands. Copy the folder, change the numbers, run.

**Hand this README (and `../EXAM_BRIEF.md`) to Claude Code first.**

## 0. Before you start (2 min)
| Check | Command | Expected |
|---|---|---|
| LAMMPS | `lmp -h \| head -3` | a version line |
| LAMMPS with MC | `lmp -h \| grep -w gcmc` | prints `gcmc` |
| MPI | `mpirun -np 4 lmp -in in.x` | 4 ranks are enough; at most 12 on the lab PCs |
| Python plots | `python3 -c "import numpy, matplotlib"` | no error |

`fix gcmc` needs the MC package. **The lab PCs' own `lmp` has it** (checked 13 Dec): use plain `lmp` there. If the second check prints nothing: `bash ~/mdkit/install.sh --tools`, then use `micromamba run -n lammps lmp` instead of `lmp`.

## 1. Folders
| Folder | Problem type | Run | Tested result |
|---|---|---|---|
| `n2_gk/` | May 2024 P3: N2 (200 molecules, 20 Å box, LJ 47.202 K / 3.17 Å, rc 15 Å, bond 1.2 Å, K 1.1): soft pre-run → NVT 50 000 → Green–Kubo 50 000, **shear + bulk viscosity in Pa s**, T and PE plots | `mpirun -np 4 lmp -var T 300 -var dt 1.0 -in in.n2_gk -log log_300.lammps` (and `T 700 dt 0.1`) | 300 K: shear **3.50e-4 Pa s**, bulk **5.5e-5 Pa s**, ⟨P⟩ ≈ 8 700 atm; 700 K: shear 2.68e-4, bulk 4.3e-5 (noisy: only 5 ps). Run time ~1.5 min per T on 4 ranks |
| `gcmc_water/` | May 2024 P2: SPC/E water, μVT at RH = 20 %, 300 K, 1.2 nm box, 100 000 steps; N vs step, density, volumetric capacity | `lmp -var RH 0.2 -in in.gcmc_water -log log_gcmc.lammps` | ⟨N⟩ = **0** (box empty in every production sample), which agrees with the ideal-gas estimate PV/kT = 8.5e-5: water vapour at 203 Pa. Check run at absurd RH = 1e5: box fills with liquid, 65 molecules, 1.13 g/cm³ (`check_highRH/`) |
| `lj_argon/` | Lab style (Demo 1–3): LJ argon at any T, ρ: minimise → NVT → production with RDF, MSD, trajectory | `mpirun -np 4 lmp -var T 90 -var rho 1.374 -var N 864 -in in.lj_argon -log log_lj.lammps` | liquid 90 K: RDF peak 3.71 Å (g = 2.88), first min 5.30 Å, **CN 12.6**; **D = 2.36e-9 m²/s** (exp ≈ 2.4e-9) |
| `tools/` | `make_diatomic_data.py` (data file with molecule IDs + bonds; replaces genlam.m), `log2csv.py` (thermo → CSV for Excel + PNG), `rdf_msd.py` (g(r), CN, MSD → D) | see each file's header | |

"Without the official function" (TA tip): `../from_scratch/` computes viscosity, D, RDF, Cv by hand from the raw data. Every `in.*` here also writes the raw pressure tensor (`press_T.dat`) so both routes work on the same run.

## 2. After each run: what to hand in
1. `python3 ../tools/log2csv.py log_X.lammps --dt <fs> --plot Temp PotEng Press TotEng` → `log_X_run<k>.csv` (one per `run` block; open in Excel if asked "using Excel") and PNGs. Run 1 = soft/minimise, run 2 = equilibration, run 3 = production.
2. Viscosity: last `RESULT` line of the log. Cross-check by hand: `python3 ../../from_scratch/scripts/gk_viscosity.py press_300.dat --units real --dt 1 --V 8000 --T 300 --tmax 2000 --blocks 5 --csv gk300.csv --plot gk300.png`.
3. RDF/MSD: `python3 ../tools/rdf_msd.py --rdf rdf.dat --msd msd.dat --dt 2.0`.
4. Snapshots: `vmd traj.lammpstrj` (or the data file: `topo readlammpsdata final.data`) → Graphics → Representations (VDW / CPK) → File → Render → TachyonInternal.
5. Folder per problem, master folder `name-ID`, zip, email to the IC (May 2024 rules).

## 3. Units (real) and conversions
| Quantity | LAMMPS real | SI |
|---|---|---|
| distance | Å | 1e-10 m |
| time | fs | 1e-15 s |
| energy | kcal/mol | 1 kcal/mol = 4184 J/mol; ε(kcal/mol) = ε/kB(K) × 0.0019872 |
| pressure | atm | 101 325 Pa |
| density | g/cm³ | 1000 kg/m³ |
| bond_coeff harmonic | K in E = K (r − r0)² (**no ½**) | |

Green–Kubo: η = V/(kB T) ∫⟨P_ab(t)P_ab(0)⟩dt (shear, average xy, xz, yz); η_bulk = V/(kB T) ∫⟨δP(t)δP(0)⟩dt with δP = P − ⟨P⟩. Conversion factor used in the inputs: `101325^2 * 1e-30 * 1e-15 * V(Å^3) / (kB * T) * dt(fs)` → Pa s.

## 4. Traps found while testing (each one cost a failed run)
- **An `lmp` without the MC package** → "Unrecognized fix style gcmc". Use the `lammps` env. (The lab PCs' `lmp` has the package.)
- **"Non-numeric atom coords" in GCMC**: a second `run` that starts with an empty box crashes. The input uses one continuous run; do not split it.
- **GCMC thermostat**: `fix nvt` kept a filled box at ~25 K instead of 300 K, because its degrees of freedom do not follow N (and with `dynamic/dof` it crashes on an empty box). The input uses Langevin. Say so in the answer, and always look at the Temp column. With 0 molecules Temp = 0 is normal.
- **GCMC μ**: the question writes μ − μ0 = kB T ln RH. In LAMMPS give `pressure P fugacity_coeff 1` with P = RH × P0 (P0 = 1017 Pa = 0.010037 atm for SPC/E at 300 K → 0.002007 atm at RH 0.2). Passing μ = kT ln 0.2 = −0.96 kcal/mol directly is wrong: LAMMPS's μ is absolute (includes the de Broglie term, Λ = 0.237 Å); the right absolute value is **−12.60 kcal/mol**, and −0.96 would overfill the box.
- **GCMC + rigid water**: `fix gcmc ... shake wshake` needs MC moves = 0 ("Cannot use fix gcmc shake with MC moves"); MD (`fix langevin` + `fix nve`) moves the molecules between exchanges. Use `compute_modify thermo_temp dynamic/dof yes`.
- **Empty box + Ewald**: "Must use kspace_modify gewald for uncharged system" → `kspace_modify gewald 0.3`.
- **Bulk viscosity**: ⟨P⟩ is ~8 700 atm, so ⟨P P⟩ − ⟨P⟩² loses all digits (gave 0.55 mPa s instead of 0.05). Correlate δP = P − ⟨P⟩_eq (mean frozen after equilibration) and subtract the small offset (done in `in.n2_gk`). Shear needs nothing (⟨P_xy⟩ = 0).
- **GK in NVT vs NVE**: with the Nose–Hoover thermostat kept on, shear came out 0.18–0.23 instead of 0.35 mPa s. Production is NVE (the thermostat only for equilibration). Say so in the answer.
- `reset_timestep` fails while a time-averaging fix is defined → `unfix` it first.
- `fix ave/time Nevery Nrepeat Nfreq`: Nfreq must be a multiple of Nevery×Nrepeat **and** the window must lie inside the run, or the average stays 0. For "average over the production run" use `ave running`.
- 700 K with dt 0.1 fs × 50 000 steps = 5 ps only: GK not converged (bulk ± 60 %). State it; more steps if time allows.
- The N2 box of the paper (200 N2 in 20 Å)³ is 1.16 g/cm³ at ~9 000 atm: a dense supercritical fluid, not a dilute gas, so viscosity is ~10× the real N2 gas (0.018 mPa s). Write that in the "describe" part.

## 5. What to write for "describe / comment"
- **T vs time**: fluctuates around the set point (±√(2/3N) relative for NVT); no drift → equilibrated.
- **PE vs time**: drops in the soft/minimise stage, then flat with fluctuations → equilibrium.
- **Viscosity vs T** (gas): kinetic theory η ∝ √T, rises with T; in this dense box the result fell (0.35 → 0.27 mPa s at 300 → 700 K), but the 700 K value has a large error (5 ps run), so say the trend is within the noise and that a dilute gas would rise with T.
- **RDF**: first peak ≈ σ·2^(1/6) (3.8 Å for Ar); coordination number ≈ 12 in a liquid; g → 1 at large r (no long-range order).
- **MSD**: linear at long times → diffusive; D = slope/6.
- **GCMC, flat zero at RH 0.2 is the right answer, not a failed run.** Ready sentence: *"The average number of water molecules is 0 within the sampling, because the reservoir is a vapour at only 203 Pa: the ideal-gas estimate PV/kT is 8.5 × 10⁻⁵ molecules in a 1.73 nm³ box, i.e. about one molecule in every 12 000 samples, and the production run has 800. A bulk box without an adsorbent therefore shows no uptake at RH = 20 %."* Show that the method works with a run at high RH (RH 200: the box fills, ⟨N⟩ ≈ 62, 1.08 g/cm³, 295 K; takes a few minutes).
- **GCMC**: N fluctuates (μVT); report the mean after equilibration; compare with the ideal gas PV/kT; a material/pore in the box raises uptake far above it.


=================== FILE: exam_kit/lammps/gcmc_water/in.gcmc_water
# ============================================================================
# May 2024 compre P2: GCMC water uptake at RH = 20 %, 300 K, 1.2 nm periodic box
# Needs the MC package. The lab PCs' own lmp HAS it. If lmp says "Unrecognized fix style gcmc":
#   bash ~/mdkit/install.sh --tools, then  micromamba run -n lammps lmp  instead of lmp
#
# Run:   lmp -var RH 0.2 -in in.gcmc_water -log log_gcmc.lammps
# Then:  python3 ../tools/log2csv.py log_gcmc.lammps --plot v_nwater
#        (N water vs step = question 1; the log's last lines give <N>, density, capacity = question 2)
#
# Chemical potential: the question writes mu - mu0 = kB T ln RH, ideal-gas vapour.
# Equivalent and unit-safe: give fix gcmc the reservoir PRESSURE P = RH * P0 (P0 = 1017 Pa for
# SPC/E at 300 K) with fugacity coefficient 1.  Do NOT pass "mu = kT ln RH = -0.96 kcal/mol":
# LAMMPS's mu is the absolute ideal-gas chemical potential (includes the de Broglie term);
# at RH = 0.2 the absolute value is -12.60 kcal/mol (see README).
# ============================================================================
units           real
atom_style      full
boundary        p p p
variable        T    equal 300.0
variable        P0   equal 1017.0/101325.0          # atm
variable        Pres equal ${RH}*${P0}               # reservoir pressure, atm
variable        L    equal 12.0                      # 1.2 nm

region          box block 0 ${L} 0 ${L} 0 ${L}
create_box      2 box bond/types 1 angle/types 1 &
                extra/bond/per/atom 2 extra/angle/per/atom 1 extra/special/per/atom 2
mass            1 15.9994
mass            2 1.008
molecule        h2o H2O.mol
create_atoms    0 random 4 34564 NULL mol h2o 25367 overlap 1.5 maxtry 500   # a few seed molecules

# SPC/E water
pair_style      lj/cut/coul/long 5.9                 # < half the 12 A box
pair_coeff      1 1 0.15535 3.166
pair_coeff      * 2 0.0 1.0
pair_modify     shift yes
kspace_style    ewald 1.0e-4
kspace_modify   gewald 0.3                           # fixed: the box can become empty (no charges)
bond_style      harmonic
bond_coeff      1 1000.0 1.0
angle_style     harmonic
angle_coeff     1 100.0 109.47
special_bonds   lj/coul 0.0 0.0 0.0
neighbor        2.0 bin
neigh_modify    every 1 delay 0 check yes

group           water type 1 2
velocity        all create ${T} 54654 mom yes rot yes
# Langevin, not fix nvt: with a changing number of molecules Nose-Hoover either crashed (empty box) or held a filled box at ~25 K
fix             lang water langevin ${T} ${T} 100.0 48271
fix             nve water nve
fix             wshake water shake 0.0001 50 0 b 1 a 1 mol h2o
compute_modify  thermo_temp dynamic/dof yes          # N changes: let T use the current dof

# GCMC: every 100 steps, 100 insert/delete attempts (MC moves must be 0 with shake; MD moves the molecules)
fix             mc water gcmc 100 100 0 0 29494 ${T} 0.0 0.5 mol h2o &
                pressure ${Pres} fugacity_coeff 1.0 full_energy shake wshake &
                tfac_insert $(5.0/3.0) group water

variable        nwater   equal count(water)/3
variable        rho      equal v_nwater*18.015/6.02214e23/(vol*1e-24)       # g/cm^3
variable        cap      equal v_nwater/(vol*1e-3)                           # molecules per nm^3
variable        iacc     equal f_mc[4]/(f_mc[3]+1e-10)                       # insertion acceptance
variable        dacc     equal f_mc[6]/(f_mc[5]+1e-10)                       # deletion acceptance
thermo_style    custom step temp pe v_nwater v_rho v_iacc v_dacc
thermo          1000
timestep        1.0
fix             avg all ave/time 100 1 100 v_nwater v_rho file nwater_vs_step.dat

fix             nav all ave/time 100 1 100 v_nwater v_rho v_cap ave running start 20100   # running mean, first 20000 steps left out
run             100000                                # one run: 20000 equilibration + 80000 production
# Do not split this into two run commands: starting a run with an empty box crashes ("Non-numeric atom coords").
print           "RESULT RH = ${RH}: <N_water> = $(f_nav[1]) ; density = $(f_nav[2]) g/cm^3 ; capacity = $(f_nav[3]) molecules/nm^3 = $(f_nav[2]*1000) kg/m^3"
print           "Ideal-gas check: N = P V / kT = $(v_Pres*101325*(v_L*1e-10)^3/(1.380649e-23*v_T)) molecules"


=================== FILE: exam_kit/lammps/lj_argon/in.lj_argon
# ============================================================================
# Generic LJ fluid (argon) like the lab demos: build box -> minimise -> NVT -> NPT (optional)
# -> production with RDF, MSD (-> diffusion coefficient), trajectory for VMD, thermo for plots.
# Change T, rho (g/cm^3), N on the command line:
#   lmp -var T 90 -var rho 1.374 -var N 864 -in in.lj_argon -log log_lj.lammps     (liquid)
#   lmp -var T 300 -var rho 0.0016 -var N 500 -in in.lj_argon -log log_gas.lammps (gas, 1 atm)
# Outputs: rdf.dat (g(r) + coordination number), msd.dat (MSD vs step), traj.lammpstrj (VMD),
#          thermo in the log -> ../tools/log2csv.py ; D and plots -> ../tools/rdf_msd.py
# ============================================================================
units           real                    # Angstrom, fs, kcal/mol, atm, K, g/cm^3
atom_style      atomic
boundary        p p p
variable        M     equal 39.948      # g/mol
variable        L     equal (${N}*${M}/6.02214e23/${rho})^(1.0/3.0)*1e8   # box edge in A
region          box block 0 ${L} 0 ${L} 0 ${L}
create_box      1 box
create_atoms    1 random ${N} 12345 box overlap 2.5 maxtry 200
mass            1 ${M}
pair_style      lj/cut 10.0             # ~3 sigma
pair_coeff      1 1 0.238066 3.405      # eps/kB = 119.8 K, sigma = 3.405 A (argon)
pair_modify     shift yes
neighbor        2.0 bin
neigh_modify    every 1 delay 0 check yes

minimize        1e-6 1e-8 1000 10000    # remove overlaps from random placement
reset_timestep  0
velocity        all create ${T} 87287 mom yes rot yes dist gaussian
timestep        2.0
thermo_style    custom step temp press pe ke etotal density vol
thermo          500

# ---- NVT equilibration (Nose-Hoover, Tdamp = 100 fs) ----
fix             nvt all nvt temp ${T} ${T} 100.0
run             25000                   # 50 ps

# ---- production (NVT; switch to "fix nve" for dynamics without a thermostat) ----
reset_timestep  0
compute         rdf all rdf 100 1 1 cutoff 9.9          # 100 bins to 9.9 A: g(r) and coordination number
fix             rdf all ave/time 100 250 25000 c_rdf[*] file rdf.dat mode vector
compute         msd all msd com yes
fix             msd all ave/time 100 1 100 c_msd[4] file msd.dat
dump            d all custom 500 traj.lammpstrj id type x y z
run             25000                   # 50 ps
write_data      final.data


=================== FILE: exam_kit/lammps/n2_gk/in.n2_gk
# ============================================================================
# May 2024 compre P3: diatomic N2 gas, Green-Kubo SHEAR + BULK viscosity
# with LAMMPS's own tools (fix ave/correlate), printed in Pa s.
#   200 N2 (400 atoms), 20x20x20 A box, real units, LJ eps/kB = 47.202 K, sigma = 3.17 A,
#   cutoff 15 A, bond 1.2 A, K = 1.1 (bond_coeff), soft pre-run dt 4, NVT 50000, GK 50000.
#
# Make the data file first:
#   python3 ../tools/make_diatomic_data.py --N 200 --L 20 --b 1.2 --mass 14.007 -o n2.data
# Run (one temperature per run; dt = 1 fs at 300 K, 0.1 fs at 700 K as the paper says):
#   mpirun -np 4 lmp -var T 300 -var dt 1.0 -in in.n2_gk -log log_300.lammps
#   mpirun -np 4 lmp -var T 700 -var dt 0.1 -in in.n2_gk -log log_700.lammps
# Then:
#   python3 ../tools/log2csv.py log_300.lammps --dt 1.0 --plot Temp PotEng Press
#   python3 ../tools/log2csv.py log_700.lammps --dt 0.1 --plot Temp PotEng Press
# The last lines of each log print the viscosities. The raw pressure tensor is also written
# (press_T.dat) so the "by hand" route works too: ../../from_scratch/scripts/gk_viscosity.py
# ============================================================================
units           real
atom_style      bond
boundary        p p p
read_data       n2.data
bond_style      harmonic
bond_coeff      1 1.1 1.2                 # K (kcal/mol/A^2, LAMMPS harmonic has no 1/2), r0 (A)
special_bonds   lj 0.0 0.0 0.0            # no LJ between the two atoms of one molecule
neighbor        2.0 bin
neigh_modify    every 1 delay 0 check yes

# ---- 1. soft pre-run: pushes overlapping atoms apart (tip in the paper) ----
pair_style      soft 3.0
pair_coeff      1 1 10.0
velocity        all create ${T} 4928459 mom yes rot yes dist gaussian
fix             lim all nve/limit 0.1
timestep        4.0
thermo          5000
run             50000
unfix           lim

# ---- 2. NVT equilibration with the real LJ potential ----
# eps = 47.202 K * kB = 47.202 * 0.0019872 kcal/mol = 0.093800 kcal/mol
pair_style      lj/cut 15.0
pair_coeff      1 1 0.093800 3.17
pair_modify     shift yes
timestep        ${dt}
reset_timestep  0
fix             nvt all nvt temp ${T} ${T} $(100.0*dt)     # Nose-Hoover, Tdamp = 100 steps
thermo_style    custom step temp press pe ke etotal
thermo          100
variable        p   equal press
fix             peq all ave/time 1 25000 50000 v_p      # mean pressure over the 2nd half of NVT
run             50000
variable        pm  equal $(f_peq)                      # frozen number, used for dP = P - <P>
print           "mean pressure during equilibration: ${pm} atm"

# ---- 3. Green-Kubo production in NVE (GK needs unperturbed dynamics; T stays ~constant) ----
unfix           nvt
unfix           peq
fix             nve all nve
reset_timestep  0
variable        pxy equal pxy
variable        pxz equal pxz
variable        pyz equal pyz
variable        dp  equal press-${pm}
# shear: <Pab(t)Pab(0)> (mean of Pab is 0) ; bulk: <dP(t)dP(0)>
variable        s   equal 1            # sample every s steps
variable        nc  equal 2000         # correlation length (samples); tmax = nc*s*dt
fix             cor all ave/correlate ${s} ${nc} $(v_s*v_nc) v_pxy v_pxz v_pyz v_dp type auto ave running file acf_${T}.dat
fix             pav all ave/time 1 50000 50000 v_p ave running
fix             pt  all ave/time 1 1 1 c_thermo_press[1] c_thermo_press[2] c_thermo_press[3] &
                c_thermo_press[4] c_thermo_press[5] c_thermo_press[6] file press_${T}.dat
# unit conversion real -> SI:  eta = V/(kB T) * integral <P P> dt
#   P: atm -> Pa (101325), V: A^3 -> m^3 (1e-30), t: fs -> s (1e-15)
variable        kB    equal 1.380649e-23
variable        scale equal 101325.0^2*1e-30*1e-15*vol/(v_kB*${T})*${s}*${dt}
thermo_style    custom step temp press pe ke etotal pxy
thermo          100
run             50000

variable        shear equal (trap(f_cor[3])+trap(f_cor[4])+trap(f_cor[5]))/3.0*v_scale
variable        bulk  equal (trap(f_cor[6])-(f_pav-v_pm)^2*(v_nc-1))*v_scale   # removes the offset (<P>_prod - <P>_eq)^2
print           "RESULT T = ${T} K : shear viscosity = ${shear} Pa s ; bulk viscosity = ${bulk} Pa s ; <P> = $(f_pav) atm"
write_data      final_${T}.data


=================== FILE: exam_kit/lammps/gcmc_water/H2O.mol
# SPC/E water molecule template for fix gcmc (O type 1, H type 2)

3 atoms
2 bonds
1 angles

Coords

1    1.12456   0.09298   1.27452
2    1.53683   0.75606   1.89928
3    0.49482   0.56390   0.65678

Types

1   1
2   2
3   2

Charges

1  -0.8476
2   0.4238
3   0.4238

Bonds

1   1   1   2
2   1   1   3

Angles

1   1   2   1   3

Shake Flags

1 1
2 1
3 1

Shake Atoms

1 1 2 3
2 1 2 3
3 1 2 3

Shake Bond Types

1 1 1 1
2 1 1 1
3 1 1 1


=================== FILE: exam_kit/INTERPRETATION.md
# INTERPRETATION: what to write for "comment / discuss / infer / interpret" (MST compre, 14 Dec 2026)

For you and for Claude Code (give it this file with `EXAM_BRIEF.md`). Marks come from the comments, not the runs.
Every comment = **3–5 sentences: observation with numbers → physical reason → conclusion**.
Numbers come from `analysis/SUMMARY.txt` (GROMACS) or `tools/log2csv.py` output (LAMMPS): mean ± std over the
equilibrated part, drift, peak positions. Longer explanations: `basic_theory/BASIC_THEORY.pdf` (sections named below).

## 0. The three checks before writing anything (red flags = the run is wrong, not "interesting")
| Check | OK | Red flag → do this |
|---|---|---|
| T vs set point | mean within ~1 % of the set T, std ≈ T·√(2/(3N)) | off by > 5 %: wrong `ref_t`/`tc-grps`, or you plotted the EM/heating stage |
| Energy drift | drift × run length ≪ std | steady drift in NVE: time step too big / no constraints; in NPT: not equilibrated yet → use the later half only |
| Density / volume | water ~0.99–1.00 g/cm³ at 300 K, ~0.93–0.97 at 350 K, ~0.89–0.92 at 400 K (TIP3P, superheated, BASIC_THEORY §4) | < 0.8: box exploded / vapour; > 1.2: wrong units/mass |
| LAMMPS log | `Loop time`, no `ERROR`, `Lost atoms: 0` | lost atoms: overlap in the start box → minimise / soft potential first |

## 1. Snapshots (VMD) (BASIC_THEORY §snapshots)
- Look for: chains coiled vs extended; chains clustered (aggregation) vs dispersed; ions near ether/hydroxyl O.
- Template: "Initially the N chains are placed randomly and extended (insert-molecules). After X ps they are
  more compact/coiled and [dispersed throughout the box / form small clusters], because [PEG/PVA is water-soluble:
  its O atoms H-bond to water, so chain–water contacts are preferred / at high T hydrophobic CH2 contacts
  increase]. No phase separation is seen on this time scale."
- Always: make molecules whole first (`trjconv -pbc mol`), show only the polymer, same view for both frames.

## 2. Temperature, energy, pressure vs time (BASIC_THEORY §equilibrium)
- Template: "T rises to the set 400 K within ~2 ps and fluctuates about ⟨T⟩ = 399.8 ± 3.7 K (expected relative
  fluctuation √(2/3N) ≈ 0.7 % for 12 100 atoms). Total energy: no drift after ~20 ps (+0.16 kJ/mol/ps, negligible
  against ±670 kJ/mol). The system is equilibrated and stable."
- Pressure: fluctuations of ±100s of bar are **normal** for ~10⁴ atoms; judge by the mean (e.g. 10 ± 239 bar vs 1 bar
  set: consistent). Say so, or the examiner thinks you missed it.
- Thermostat named in the paper: V-rescale = correct canonical ensemble; Berendsen = fast but suppresses fluctuations
  (fine for equilibration, wrong ensemble for production). Barostat: Parrinello–Rahman correct NPT, not for
  far-from-equilibrium starts; C-rescale correct and robust; Berendsen only for equilibration.

## 3. RDF g(r) (BASIC_THEORY §RDF)
- Read: first peak position r₁ and height, first minimum r_min, coordination number n(r_min) from `cn_*.xvg`
  (or ∫4πρ r² g dr), g → 1 at large r.
- Polymer O → water O: peak ~0.27–0.29 nm = H-bond distance (tested PEG: 0.286 nm; first min 0.348 nm).
- All polymer atoms → water: broad, low peak (CH2 groups are hydrophobic; no sharp shell).
- Ions: Na⁺ near ether O (crown-ether-like coordination, sharp peak ~0.24–0.26 nm from O); Cl⁻ stays hydrated
  (weak, broad); I⁻ large, soft, less strongly hydrated → more contact with the polymer than Cl⁻.
- LJ liquid (Ar, 90 K): peak 3.71 Å ≈ 2^(1/6)σ = 3.82 Å, g ≈ 3, CN ≈ 12.7 (close-packed-like), oscillations die
  out by ~3σ (no long-range order) → liquid. Gas: one low peak, g → 1 fast. Solid: split, persistent peaks.
- Template: "The first peak at r = … nm (g = …) is the first solvation shell, at the O–O hydrogen-bond distance; the
  minimum at … nm gives n = … water molecules per [atom/chain]. g(r) → 1 beyond ~1 nm: no long-range order, as
  expected for a liquid solution."

## 4. SASA (BASIC_THEORY §SASA)
- Template: "SASA of PEG is 188.8 ± 3.6 nm² (≈ 3.8 nm² per chain), flat after ~X ps: chains neither aggregate
  (SASA would fall) nor unfold further. A decrease over time means aggregation/collapse (burying surface); an
  increase means unfolding/dispersion."
- Compare with stage/T: higher T → chains more mobile; for PEG, solubility drops at high T (LCST behaviour), so a
  falling SASA at 400 K is physically sensible if seen.

## 5. Hydrogen bonds (BASIC_THEORY §H-bonds)
- Criterion (GROMACS default): donor–acceptor distance ≤ 0.35 nm and angle H–D–A ≤ 30°.
- Report: mean ± std, per chain and per acceptor O (tested PEG-5 at 400 K: 257 ± 10, 5.1 per chain, 0.86 per O).
- Template: "The number of PEG–water H-bonds fluctuates around … with no trend → equilibrium between bond
  formation and breaking (lifetimes ~ps). Each ether O accepts ~… H-bonds from water (fewer at 400 K than at 300 K:
  thermal motion breaks H-bonds). This is why PEG is water-soluble."
- PEG has no donors except the two end OH groups; PVA has one OH per unit (donor and acceptor) → many more H-bonds per
  unit and PVA–PVA H-bonds are possible.

## 6. Interaction energy (BASIC_THEORY §interaction energy)
- E_int = Coul-SR + LJ-SR between groups (PME reciprocal not split → state it). More negative = stronger attraction.
- Tested ranking (PEG-10 + ions, 300 K): PEG–water −39 700 ≫ PEG–Na⁺ −459 > PEG–I⁻ −171 > PEG–Cl⁻ −80 kJ/mol.
  Normalise per molecule/ion before comparing ions.
- Template: "PEG–water dominates (many contacts, H-bonds). Among ions Na⁺ binds most strongly (ether O lone pairs
  coordinate cations); of the anions I⁻ > Cl⁻ because Cl⁻ keeps a tight hydration shell, I⁻ is polarisable/weakly
  hydrated."

## 7. MSD and diffusion (BASIC_THEORY §MSD)
- D = slope/6 of the **linear** part (3D); skip the ballistic start (< ~1 ps) and the noisy end (> ~half the run).
  State the fit range. Units: 1 nm²/ps = 10⁻² cm²/s; 1 Å²/fs = 0.1 cm²/s; 1 cm²/s = 10⁻⁴ m²/s. `gmx msd` prints D in 10⁻⁵ cm²/s.
- Reference: water expt. 2.3 × 10⁻⁵ cm²/s (298 K); TIP3P ~5.5 × 10⁻⁵ (too fast); SPC/E ~2.5. Tested: TIP3P at
  400 K 14.0 × 10⁻⁵. Ions in water ~1–2 × 10⁻⁵ (expt.); Na⁺ < Cl⁻ ≈ I⁻ (small Na⁺ drags a tighter hydration shell).
- Ar liquid 90 K: 2.36 × 10⁻⁹ m²/s (= 2.36 × 10⁻⁵ cm²/s).
- Template: "MSD is linear from … to … ps (diffusive regime); D = … ± … cm²/s. Higher than experiment because
  [TIP3P is known to overestimate D / T is higher]; ions diffuse slower than water because of their hydration shells;
  short runs → large error bars for ~50–100 ions."

## 8. GCMC uptake (LAMMPS) (BASIC_THEORY §GCMC; lammps README §4)
- Plot N vs MC step: rises, then fluctuates (μVT: N is not conserved). Report ⟨N⟩ ± std after equilibration.
- Volumetric capacity = ⟨N⟩/V (molecules/nm³ or mol/L); density = ⟨N⟩·18.015/(N_A V) g/cm³.
- RH 0.2 in a 1.2 nm empty box: ⟨N⟩ ≈ 0 (ideal gas: P V/kT = 0.0007 molecules!). Say it: an empty box at sub-saturation
  holds essentially vapour; uptake needs a pore/adsorbent surface (that is what the method is for).
- Check run at large RH fills to ρ ≈ 1 g/cm³ → method works.

## 9. Green–Kubo viscosity (LAMMPS) (VISCOSITY_EXPLAINER.pdf)
- Show the running integral vs time: it must reach a plateau; read the plateau, not the end (noise grows).
- Units: real → Pa s via `variable scale equal 1.0/(${kB}*$T)*$V*$s*$dt` with atm²·Å³·fs conversion (in `in.n2_gk`).
- Tested N₂ box (dense, ~9 000 atm): shear 0.350 mPa s at 300 K, 0.268 at 700 K; bulk 0.055 / 0.043 (noisy).
- Template: "The integral plateaus after ~… ps at η = … Pa s. Gas: η rises with T (kinetic theory, η ∝ √T, momentum
  carried by molecular motion). Liquid/dense fluid: η falls with T (momentum transfer by collisions/cage escape,
  activated). Our box is a dense supercritical fluid, so [trend]; the 700 K value has a large error (5 ps run)."
- Production in **NVE** (thermostat distorts the correlation); bulk viscosity needs δP = P − ⟨P⟩.

## 10. One-line "why" answers
- Why EM first? Remove overlaps/high forces from the built box, else the first MD step blows up.
- Why NVT before NPT? Fix T (velocities) first; a barostat on a hot, unequilibrated box oscillates wildly.
- Why PME? Long-range electrostatics in a periodic box; cut-off Coulomb gives artefacts.
- Why 1 fs (2 fs with h-bond constraints)? Fastest motion (X–H vibration ~10 fs period) must be resolved.
- Why PBC? Remove surfaces; mimic bulk with ~10⁴ atoms.
- Why NVE for GK? Unperturbed dynamics; thermostats alter time correlations.
- Why the last half for averages? The first part is still relaxing (equilibration).


=================== FILE: SUBMISSION.md
# Submission: folders, answer files, zip, mail

**Tomorrow's paper decides.** This follows the May 2024 and Dec 2025 papers (same rules in both): one folder per problem, inside a
master folder `name-ID` (like `mohit-2022XXXX`), zipped, mailed to the IC, subject `MSTH Compre Answer Book - NAME`, last 10-15 min
for submission. If the new paper says something else, do that.

## 1. The folders
Runs and submission are kept **apart**. Runs are messy (backups, trajectories); the submission holds only what is marked.
Both are outside `~/mdkit`, because `cleanup.sh` deletes that folder.

```
~/run_gmx/   ~/run_lmp/            work here; never submitted as a whole
~/name-ID/                         the submission
  Problem1_gromacs/
    answers.html  -> answers.pdf   THE answer: every question, its figure, its comment
    figures/   Q1_initial.png  Q1_final.png  Q2_temperature.png ...
    data/      Q2_temperature.csv ...   numbers behind each plot
    inputs/    topol.top  *.itp  *.mdp  start .gro/.pdb
    logs/      em.log  npt1.log
    commands.txt                   every command, in order, with one line of why
  Problem2_lammps/                 the same; inputs = in.*  *.data  *.mol, logs = log.*
```
Use the problem numbers of the paper. Every figure and data file starts with its question number.

## 2. Step by step
**Minute 5**, when the problem order is known (put in your own name and ID):
```bash
N=~/name-ID; mkdir -p ~/run_gmx ~/run_lmp $N/{Problem1_gromacs,Problem2_lammps}/{figures,data,inputs,logs}
```
**While the runs go:** write `answers.html` with the questions, the simulation details and a `TODO` for each missing number.
**After each analysis:** copy figure + CSV over with the question number, replace the `TODO`, write the comment. Do not wait for the end.

**30 min before the end:** stop improving. Copy inputs and logs, finish `commands.txt`, then
```bash
python3 ~/mdkit/pack.py ~/name-ID
```
It makes both PDFs, warns about missing pictures, left-over `TODO`s and size, leaves out trajectories and backups, and writes `~/name-ID.zip`.
Running it again replaces the zip, so make a first one **early** (60 min before the end): then there is always something to send.

**15 min before the end:**
1. Open both `answers.pdf` and look at every page: figures there, axis labels readable, no `TODO`.
2. Mail: to the IC, subject as printed in the paper, attach the zip, your name and ID in the text.
3. Open the mail in **Sent** and check that the attachment is there.
4. Then `/logout`, `bash ~/mdkit/cleanup.sh`, delete `~/run_gmx ~/run_lmp ~/name-ID*`, log out of the browser.

## 3. answers.html
Plain HTML: Claude writes it, LibreOffice or the browser makes the PDF. One block per question, **in the order of the paper**:
```html
<meta charset="utf-8">
<h1>Problem 1 (GROMACS): PEG and water</h1>
<p>Name, ID</p>
<h2>Simulation details</h2>
<p>Force field, water model, number of molecules, box, time step, thermostat, barostat, cut-offs, length of each stage. Assumptions.</p>
<h2>Q2. Temperature and energy against time</h2>
<img src="figures/Q2_temperature.png" width="520">
<p><b>Result:</b> mean 400.4 K, standard deviation 3.3 K.</p>
<p><b>Comment:</b> 3 to 5 sentences with numbers.</p>
```

## 4. What changes compared with Class Test 4, and why
The comments were good (numbers, checks between questions): keep that style. The rest can be quicker and easier to mark.

| Class test | Now | Why |
|---|---|---|
| 5 folders with `answer.txt` + pictures apart | one `answers.pdf` per problem, figure directly above its comment | the marker opens 1 file, not 12 |
| Screenshots of the LibreOffice and VMD windows | the PNG files that `analyse.sh` / `log2csv.py` write | no grid lines, menus or terminal; minutes saved per figure |
| Legends "Column C, D, E" | real names and units | readable without a note |
| Snapshot of the chains **before solvation** as "initial" | same box, same view, same PEG-only selection for initial and final (`analyse.sh` does it) | the two can be compared |
| Work folder = submission: 78 files, 11 MB, with `#...#` backups, double plots, trajectory | separate run folder, `pack.py` filters | nothing to clean up at the end |
| `commands.txt` without the analysis commands; the full list hidden in `~procedure_used.txt` | one complete `commands.txt` per problem, added to after each step | the marker can follow it |
| Barostat C-rescale | **exactly the thermostat and barostat the paper names**; if one must change, say so under "Simulation details" | looks like an error if it is only in a side file |
| Everything collected at the end | skeleton at minute 5, filled as results come | the last 30 min are only for checking |

**"Using Excel" in the question?** Submit the CSV as well. For a chart made there: open the CSV, Insert > Chart, name the series and
both axes, then right-click the chart > **Export as Image**. Not a screenshot.

## 5. Tell Claude
> Read SUBMISSION.md. Create the folders for my name-ID and write answers.html for both problems now, with TODO for every missing
> result. After each analysis, copy the figure and CSV with the question number, fill in the answer, add the commands to
> commands.txt, and tell me what is still TODO. Follow the paper's submission rules where they differ.

I read every comment before it goes out: the answers are in my name.
