set -e
python layoutF.py
python fp.py
/usr/bin/python3 boardF.py route
cd RevF
kicad-cli pcb drc --refill-zones --save-board --schematic-parity -o drc.rpt *pcb
head -18 drc.rpt
