#!/usr/bin/env python3
"""Last step of the exam: answers.html -> answers.pdf (pictures inside), check the folder, zip it.
    python3 ~/mdkit/pack.py ~/name-ID          -> ~/name-ID.zip
Changes nothing inside your folder except writing answers.pdf. Safe to run many times. See SUBMISSION.md."""
import base64, re, shutil, subprocess, sys, tempfile, zipfile
from pathlib import Path

if len(sys.argv) != 2 or not Path(sys.argv[1]).expanduser().is_dir():
    sys.exit("usage: python3 pack.py ~/name-ID   (the master folder)")
D = Path(sys.argv[1]).expanduser().resolve()
BIG = (".xtc", ".trr", ".cpt", ".dump", ".dcd", ".lammpstrj")      # trajectories: not needed, too big for email
junk = lambda f: f.name.startswith(("#", ".~lock", ".")) or f.name.endswith("~") or "__pycache__" in f.parts
warn = []

problems = sorted(p for p in D.iterdir() if p.is_dir() and not p.name.startswith("."))
if len(problems) != 2: warn.append(f"{len(problems)} problem folder(s), expected 2")
office = shutil.which("libreoffice") or shutil.which("soffice")
for p in problems:
    html, pdf = p / "answers.html", p / "answers.pdf"
    if not html.exists():
        if not pdf.exists(): warn.append(f"{p.name}: no answers.html and no answers.pdf")
        continue
    text = html.read_text(encoding="utf-8")
    if re.search(r"TODO|FIXME|XXX", text): warn.append(f"{p.name}: TODO / XXX still in answers.html")
    def embed(m):
        img = p / m[1]
        if not img.exists():
            warn.append(f"{p.name}: picture missing: {m[1]}"); return m[0]
        return f'src="data:image/{"jpeg" if img.suffix.lower() in (".jpg", ".jpeg") else "png"};base64,{base64.b64encode(img.read_bytes()).decode()}"'
    text = re.sub(r'src="(?!data:|https?:)([^"]+\.(?:png|jpe?g))"', embed, text, flags=re.I)
    if "charset" not in text[:500].lower(): text = '<meta charset="utf-8">' + text
    done = False
    if office:      # work in a visible folder in $HOME: the snap version of LibreOffice cannot read /tmp
        with tempfile.TemporaryDirectory(dir=Path.home(), prefix="pack_tmp_") as t:
            (Path(t) / "answers.html").write_text(text, encoding="utf-8")
            try:
                subprocess.run([office, "--headless", "--infilter=HTML (StarWriter)", "--convert-to", "pdf", "--outdir", t, f"{t}/answers.html"],
                               stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, timeout=120)
            except subprocess.TimeoutExpired: pass
            if (Path(t) / "answers.pdf").exists():
                shutil.copy(Path(t) / "answers.pdf", pdf); done = True
    if not done:
        warn.append(f"{p.name}: PDF NOT made now. Close LibreOffice and run again, or open answers.html in the browser, Ctrl+P, save as answers.pdf"
                    + (" (an OLDER answers.pdf is in the folder)" if pdf.exists() else ""))

out = D.parent / (D.name + ".zip"); out.unlink(missing_ok=True); left = []
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for f in sorted(D.rglob("*")):
        if not f.is_file() or junk(f.relative_to(D)): continue
        if f.suffix.lower() in BIG: left.append(f.name); continue
        z.write(f, f.relative_to(D.parent)); print(f"  {f.stat().st_size/1e6:7.2f} MB  {f.relative_to(D.parent)}")
mb = out.stat().st_size / 1e6
if mb > 20: warn.append(f"zip is {mb:.0f} MB: many mail servers stop at 20-25 MB; take out the largest files above")
if left: print("left out (trajectories):", ", ".join(left))
print(f"\n{out}  {mb:.1f} MB")
print("\n".join("!! " + w for w in warn) if warn else "checks: OK")
print("Now OPEN both answers.pdf files and look at every page, then mail the zip.")
