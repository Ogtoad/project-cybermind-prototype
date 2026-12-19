set -e
python make.py
cd RevD
kicad-cli sch erc -o erc.rpt *D.kicad_sch
head -25 erc.rpt
kicad-cli sch export netlist --format kicadxml -o nets.xml *D.kicad_sch
kicad-cli sch export pdf -o AFE32-RevD.pdf *D.kicad_sch
