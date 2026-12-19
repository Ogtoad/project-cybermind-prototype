set -e
export KICAD_CONFIG_HOME=/tmp/kg
python hp.py
for a in fixture array;do
g++ -O3 h$a.cpp -o h$a
/usr/bin/python3 hboard.py $a
./h$a < RevH/$a/pads >RevH/$a/routes
/usr/bin/python3 hboard.py $a route
(cd RevH/$a;kicad-cli pcb drc --refill-zones --save-board --schematic-parity -o drc.rpt *pcb;head -18 drc.rpt)
done
