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
