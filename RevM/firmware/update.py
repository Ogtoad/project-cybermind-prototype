"""Reproduce M firmware in build/K from immutable Rev K sources."""
from pathlib import Path
import shutil
root=Path('build/K')
for folder in ('firmware','host','tests'):
    shutil.copytree(Path('../RevK')/folder,root/folder,dirs_exist_ok=True,
                    ignore=shutil.ignore_patterns('__pycache__','*.cmk'))
def edit(file,old,new):
    p=root/file
    s=p.read_text()
    assert s.count(old)==1,old
    p.write_text(s.replace(old,new))
shutil.copyfile('firmware/main.cpp',root/'firmware/main.cpp')
edit('tests/mock/Arduino.h','bool hold=false;', 'bool stop=false;bool hold=false;')
edit('tests/mock/Arduino.h','return count<8;', 'return count<8||stop;')
edit('tests/mock/Arduino.h','return buf[count++];',"if(stop){stop=false;return 'X';}return buf[count++];")
edit('tests/mock.cpp','   if(i==2)irq[23]();',"""   if(i==2)irq[23]();
   if(i==3 && mode>=10){
    Serial.stop=true;
    if(mode==10){irq[21]();irq[21]();}
    if(mode==11){irq[7]();irq[7]();}
    if(mode==12){irq[7]();loop();assert(k::active);sim+=k::period;loop();break;}
    if(mode==13)fault=4;
    if(mode==14)sim+=k::period;
   }""")
edit('tests/mock.cpp',"argv[1][0]-'0'",'atoi(argv[1])')
edit('tests/mock.cpp','#include "../firmware/main.cpp"','#include <cstdlib>\n#include "../firmware/main.cpp"')
edit('tests/mock.cpp','0,1,2,6,8,9,3,11,3,4};','0,1,2,6,8,9,3,11,3,4,11,3,3,8,5,0};\n if(mode==15)assert(k::indexK==4);')
edit('tests/run.sh','{1..9}','{1..15}')
edit('tests/pins.py',"../RevJ2","../../../RevJ2")
edit("tests/mock/SPI.h","sim+=8700;","sim+=12960;")
# Separate mock for the generated code-stream test. Keep K regression mocks intact.
shutil.copytree(root/'tests/mock','build/mock',dirs_exist_ok=True)
p=Path('build/mock/SPI.h')
s=p.read_text()
p.write_text(s[:s.index('   int x=d*8')]+'   int x=stimulus[d*8+i];\n'+s[s.index('   for(int b=0;'):])
edit('tests/mock/Arduino.h',"'M','K'","'M','M'")
edit('tests/mock/Arduino.h','#define INPUT 0','#define INPUT 0\n#define INPUT_PULLDOWN 2\nint guardTest=0;')
edit('tests/mock/Arduino.h','pins[p]=v;', '''pins[p]=v;
 if(p==0&&!v&&guardTest!=19)pins[32]=false;
 if(p==31&&v&&pins[0]&&guardTest!=16)pins[32]=true;
 if(p==32)assert(false);''')
edit('tests/mock/Arduino.h','return pins[p];','return p==32&&guardTest==17?true:pins[p];')
edit('tests/mock.cpp',' setup();',' guardTest=mode;setup();')
edit('tests/mock.cpp','   if(i==2)', '   if(mode==18&&i==2)pins[32]=false;\n   if(i==2)')
edit('tests/mock.cpp','8,5,0};','8,5,0,12,12,12,12};')
edit('tests/mock.cpp','assert(k::locked','assert(!pins[0]&&!pins[31]);assert(k::locked')
edit('tests/run.sh','{1..15}','{1..19}')
shutil.copyfile('firmware/record.py',root/'host/cybermind.py')
p=root/'tests/transport.py'
p.write_text(p.read_text().replace('ARMK','ARMM'))
