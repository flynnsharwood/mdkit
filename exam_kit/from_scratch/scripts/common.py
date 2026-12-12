"""Shared helpers: unit constants, file readers, autocorrelation, block errors.

Readers
  read_columns(path)       LAMMPS fix ave/time / fix print file, or any whitespace table
                           (lines starting with # or @ are skipped: works for GROMACS .xvg too)
  read_lammps_log(path)    every thermo block of a LAMMPS log -> list of dicts {column: array}
  read_dump(path)          LAMMPS text dump (dump custom) -> list of frames
"""
import numpy as np

KB = 1.380649e-23          # J/K
NA = 6.02214076e23
ATM = 101325.0             # Pa
BAR = 1.0e5                # Pa

# Per LAMMPS/GROMACS unit system: pressure -> Pa, time -> s, length -> m,
# energy -> J per molecule (real: kcal/mol, metal: eV, gromacs: kJ/mol)
UNITS = {
    "real":    dict(P=ATM, t=1e-15, L=1e-10, E=4184.0 / NA, m=1e-3 / NA),
    "metal":   dict(P=BAR, t=1e-12, L=1e-10, E=1.602176634e-19, m=1e-3 / NA),
    "gromacs": dict(P=BAR, t=1e-12, L=1e-9,  E=1000.0 / NA, m=1e-3 / NA),
}


def read_columns(path):
    rows = []
    with open(path) as fh:
        for line in fh:
            s = line.strip()
            if not s or s[0] in "#@&":
                continue
            try:
                rows.append([float(x) for x in s.split()])
            except ValueError:
                continue
    n = min(len(r) for r in rows)
    return np.array([r[:n] for r in rows])


def read_lammps_log(path):
    """Return a list of thermo blocks; each is {column_name: np.array}."""
    blocks, cols, data = [], None, []
    with open(path) as fh:
        for line in fh:
            w = line.split()
            if w and w[0] == "Step":
                cols, data = w, []
                continue
            if cols is not None:
                if line.startswith("Loop time") or not w:
                    if data:
                        a = np.array(data)
                        blocks.append({c: a[:, i] for i, c in enumerate(cols)})
                    cols, data = None, []
                    continue
                try:
                    vals = [float(x) for x in w]
                    if len(vals) == len(cols):
                        data.append(vals)
                except ValueError:
                    pass
    if cols is not None and data:
        a = np.array(data)
        blocks.append({c: a[:, i] for i, c in enumerate(cols)})
    return blocks


def read_dump(path, cols_wanted=None):
    """LAMMPS 'dump custom' text file -> list of dict(step, box (3x2), cols {name: array}) sorted by id."""
    frames = []
    with open(path) as fh:
        while True:
            line = fh.readline()
            if not line:
                break
            if not line.startswith("ITEM: TIMESTEP"):
                continue
            step = int(fh.readline())
            fh.readline()
            n = int(fh.readline())
            fh.readline()
            box = np.array([[float(x) for x in fh.readline().split()[:2]] for _ in range(3)])
            names = fh.readline().split()[2:]
            a = np.loadtxt([fh.readline() for _ in range(n)], ndmin=2)
            d = {c: a[:, i] for i, c in enumerate(names)}
            if "id" in d:
                order = np.argsort(d["id"])
                d = {c: v[order] for c, v in d.items()}
            frames.append(dict(step=step, box=box, cols=d))
    return frames


def acf(x, nmax=None):
    """Unbiased autocorrelation <x(0)x(t)> over all time origins (FFT, zero padded).
    x: 1-D array (subtract the mean yourself if you need fluctuations)."""
    x = np.asarray(x, float)
    n = len(x)
    nmax = n if nmax is None else min(nmax, n)
    f = np.fft.rfft(x, 2 * n)
    c = np.fft.irfft(f * np.conj(f))[:nmax]
    return c / (n - np.arange(nmax))


def cumtrapz(y, dt):
    out = np.zeros_like(y)
    out[1:] = np.cumsum(0.5 * (y[1:] + y[:-1])) * dt
    return out


def block_values(x, nblocks, fn):
    """Apply fn to nblocks equal consecutive blocks of x (axis 0); return array of results."""
    m = len(x) // nblocks
    return np.array([fn(x[i * m:(i + 1) * m]) for i in range(nblocks)])


def mean_sem(vals):
    vals = np.asarray(vals)
    return vals.mean(), vals.std(ddof=1) / np.sqrt(len(vals)) if len(vals) > 1 else 0.0
