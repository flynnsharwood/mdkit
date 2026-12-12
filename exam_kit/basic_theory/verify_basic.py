import math
NA=6.02214076e23; kB=1.380649e-23
# water molecules per nm3 at 1 g/cm3
n=1.0/18.015*NA*1e-21; print("water /nm3",n)
for L in (5,6,8): print("water in empty %d nm box"%L, n*L**3)
# PEG-5 (HO-(CH2CH2O)5-H) mass and volume estimate
M5=5*44.053+18.015; print("PEG5 M",M5)
M10=10*44.053+18.015; print("PEG10 M",M10)
# ideal gas N at RH 0.2 in 1.2 nm box
V=1.2e-9**3; print("N ideal RH0.2",0.2*1017*V/(kB*300))
print("N ideal RH1",1017*V/(kB*300))
# kT
print("kT 300 K kJ/mol",kB*300*NA/1000,"kcal/mol",kB*300*NA/4184)
print("kT 400 K kJ/mol",kB*400*NA/1000)
# N2 eps
print("N2 eps kcal/mol",47.202*kB*NA/4184)
# T fluctuation relative sqrt(2/(3N)) for N atoms
for N in (3000,15000,60000): print("dT/T N=%d"%N, math.sqrt(2/(3*N)), "at 300K ->",300*math.sqrt(2/(3*N)))
# Rg scaling ratio: N=10 vs 5 for nu 0.588
print("Rg ratio 10/5 good solvent", 2**0.588, "theta",2**0.5)
# D unit
print("1e-5 cm2/s =",1e-5*1e-4,"m2/s")
# volumetric capacity example: 0.004 molecules in 1.728 nm3
print("mmol/cm3 per molecule/nm3", 1/NA*1e21*1e3)
print("g/cm3 for 1 water/nm3", 18.015/NA*1e21)
# ln RH
print("kT ln 0.2 kJ/mol", kB*300*NA/1000*math.log(0.2))
