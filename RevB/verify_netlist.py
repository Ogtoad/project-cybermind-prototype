"""Cross-check exported KiCad connectivity against design intent.
Run from the package directory after exporting the XML netlist.
This is a connectivity check, not a simulator or medical-safety validation.
"""
import csv
import xml.etree.ElementTree as ET
from pathlib import Path
p=Path(__file__).resolve().parent
tree=ET.parse(p/'afe8-bench-revB.xml')
actual={}
for net in tree.getroot().find('nets'):
    for node in net.findall('node'):
        key=(node.attrib['ref'],node.attrib['pin'])
        if key in actual: raise AssertionError(f'Pin appears more than once: {key}')
        actual[key]=net.attrib['name'].lstrip('/')
expect={}
with (p/'intended-pin-nets.csv').open() as f:
    for row in csv.DictReader(f):
        expect[(row['Ref'],row['Pin'])]=row['Expected net']
bad=[]
for key,want in expect.items():
    have=actual.get(key,'NC')
    if have!=want and not (want=='NC' and have.startswith('unconnected-')):
        bad.append((key,want,have))
adc_expected={key for key in expect if key[0]=='U1'}
assert len(adc_expected)==64,'A pin is missing from the ADC connectivity specification'
assert len({actual.get(('U1',str(i))) for i in range(1,17)})==16,'Analog signal nets are not independent'
if bad:
    raise SystemExit('\n'.join(f'{key}: expected {want}; received {have}' for key,want,have in bad))
print(f'PASS: {len(expect)} expected pin assignments match the exported KiCad netlist; all 64 ADC pins accounted for.')
print('PASS: 16 analog input nets independent (eight differential channels).')
print('NC entries expected to be either missing from the netlist or explicitly unconnected.')
