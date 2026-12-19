set -e
python E.py
cd RevE
kicad-cli sch erc -o erc.rpt *E.kicad_sch
head -25 erc.rpt
kicad-cli sch export netlist --format kicadxml -o nets.xml *E.kicad_sch
kicad-cli sch export pdf -o AFE32-RevE.pdf *E.kicad_sch
