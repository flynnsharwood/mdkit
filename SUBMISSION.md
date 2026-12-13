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
