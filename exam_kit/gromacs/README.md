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
