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
