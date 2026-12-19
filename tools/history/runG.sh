set -e
python genG.py
cd RevG
kicad-cli sch export netlist --format kicadxml -o nets.xml afe*sch
cd ..
/usr/bin/python3 boardG.py
./var4 14 < padsG > rawG 2> failG; cat failG
