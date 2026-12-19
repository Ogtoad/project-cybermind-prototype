"""Apply M build variant after routing. Use KiCad 10 pcbnew Python."""
import pcbnew as k,re
from pathlib import Path
for stem in ('receiver/AFE48-M','guard/Guard-M'):
 p=Path(stem+'.kicad_pcb')
 b=k.LoadBoard(str(p))
 t=b.GetTitleBlock();t.SetRevision('M');t.SetTitle(stem.split('/')[1]+'    /    LAB REVIEW ONLY');b.SetTitleBlock(t)
 if stem.startswith('receiver'):
  for f in b.GetFootprints():
   if f.GetReference() in ('J9','J10'):f.SetDNP(True)
  for t in b.GetDrawings():
   if isinstance(t,k.PCB_TEXT) and t.GetText() in ('J9   EVENTS','J10   I2C'):t.SetText(t.GetText().split()[0]+' DNP')
  s=Path(stem+'.kicad_sch')
  txt=re.sub(r'\(dnp no\)(?= \(uuid "[^"]+"\) \(property "Reference" "J(?:9|10)")','(dnp yes)',s.read_text())
  assert txt.count('(dnp yes)')==2
  s.write_text(txt.replace('EVENTS    /    SENSOR BUS','J9 + J10   /   DNP').replace('J10 requires external pull-ups to controller 3V3.','Do not fit either header under Guard M.').replace('03   BENCH EVENTS','03   DISCONNECTED IN M').replace('External sensor power.','Leave unpopulated.'))
 k.SaveBoard(str(p),b)
