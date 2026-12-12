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
