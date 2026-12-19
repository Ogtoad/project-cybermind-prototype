#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
mkdir -p build checks
for item in receiver/AFE48-M guard/Guard-M; do
 dir=${item%/*}; p=$item.kicad_pcb; s=$item.kicad_sch
 mkdir -p "$dir/CAM-review"
 kicad-cli sch erc --exit-code-violations -o checks/$dir.erc "$s"
 kicad-cli sch export netlist --format kicadxml -o build/$dir.xml "$s"
 kicad-cli sch export pdf -o "$item.pdf" "$s"
 kicad-cli pcb drc --refill-zones --save-board --schematic-parity --exit-code-violations -o checks/$dir.drc "$p"
 kicad-cli pcb export pos --format csv --units mm -o "$dir/all_positions.csv" "$p"
 kicad-cli pcb export pos --format csv --units mm --smd-only -o "$dir/pick_place.csv" "$p"
 kicad-cli pcb export gerbers -o "$dir/CAM-review/" -l F.Cu,In1.Cu,In2.Cu,In3.Cu,In4.Cu,B.Cu,F.Mask,B.Mask,F.Silkscreen,Edge.Cuts,F.Paste "$p"
 kicad-cli pcb export drill --excellon-separate-th -o "$dir/CAM-review/" "$p"
 kicad-cli pcb export dxf --layers Edge.Cuts --output "$dir/outline.dxf" --mode-single "$p"
done
