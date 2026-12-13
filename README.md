# mdkit: tested GROMACS + LAMMPS starting points

**Linux PC or WSL** (no admin rights needed):

```
curl -fsSL https://is.gd/mdkit26 | bash
```

Then open a new terminal: `cd ~/mdkit && claude`, log in, and say: *read exam_kit/EXAM_BRIEF.md, then run tools.sh*.

**No Claude Code possible?** Use claude.ai in the browser: follow `WEB_PROMPT.md`, upload `WEB_BUNDLE.md`.

**Windows without WSL:** PowerShell: `irm https://claude.ai/install.ps1 | iex`; get this page's *Code > Download ZIP*. The shell scripts need Linux/WSL; the input files (`.mdp`, `in.*`) work anywhere.

**A program is missing?** `bash ~/mdkit/install.sh --tools` installs only the missing ones, without admin rights.

**Kit only, seconds:** `curl -fsSL https://is.gd/mdkit26 | bash -s -- --kit`

| Open | For |
|---|---|
| `exam_kit/EXAM_BRIEF.md` | give this to Claude Code first |
| `exam_kit/gromacs/README.md` | polymer + water (+ ions): build, EM, NVT/NPT, analysis |
| `exam_kit/lammps/README.md` | argon RDF/MSD, N2 Green-Kubo viscosity, water GCMC |
| `exam_kit/INTERPRETATION.md` | what to write for "comment / discuss" |
| `SUBMISSION.md`, `pack.py` | folders, answer files, zip, mail |
| `tools.sh` | which programs this PC has |

On a shared PC, finish with `/logout` in Claude Code, then `bash ~/mdkit/cleanup.sh` (asks before it deletes), and log out of the browser.
