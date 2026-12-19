set -e
/usr/bin/python3 pcb.py "$@"
cd RevE
kicad-cli pcb drc --refill-zones --save-board --schematic-parity -o drc.rpt *pcb
grep '^\[' drc.rpt|cut -d: -f1|sort|uniq -c|head -25
