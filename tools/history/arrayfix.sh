set -e
export KICAD_CONFIG_HOME=/tmp/kg
(cd RevH/array;kicad-cli sch erc -o erc.rpt *sch; kicad-cli sch export netlist --format kicadxml -o nets.xml *sch; kicad-cli sch export pdf -o H-array.pdf *sch; grep -c '<comp ref=' nets.xml)
g++ -O3 harray.cpp -o harray
./harray <RevH/array/pads >RevH/array/routes
/usr/bin/python3 hboard.py array route
cd RevH/array;kicad-cli pcb drc --refill-zones --save-board --schematic-parity -o drc.rpt *pcb;head -12 drc.rpt
