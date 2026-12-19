set -e
export KICAD_CONFIG_HOME=/tmp/kg
python hs.py
for a in fixture array;do
(cd RevH/$a
kicad-cli sch erc -o erc.rpt *sch
kicad-cli sch export netlist --format kicadxml -o nets.xml *sch
kicad-cli sch export pdf -o H-$a.pdf *sch
head -8 erc.rpt)
done
