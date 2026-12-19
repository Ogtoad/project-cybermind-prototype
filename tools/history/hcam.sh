set -e
export KICAD_CONFIG_HOME=/tmp/kg
for a in fixture array;do
(cd RevH/$a
mkdir -p CAM-review
layers=F.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts
if [ "$a" = fixture ];then layers=$layers,F.Paste; fi
kicad-cli pcb export gerbers -o CAM-review/ -l $layers *pcb >/dev/null
kicad-cli pcb export drill --excellon-separate-th -o CAM-review/ *pcb
kicad-cli pcb export pos -o placement.csv --format csv --units mm *pcb
grep -c ^X CAM-review/*drl || true
pdftoppm -scale-to 860 -singlefile -png H-$a.pdf /tmp/h$a
rm -f *.kicad_prl)
done
