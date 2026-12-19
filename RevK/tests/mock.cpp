#include "../firmware/main.cpp"
volatile uint8_t usb_high_speed=1;
int main(int argc,char**argv){
 assert(argc==2);int mode=argv[1][0]-'0';
 if(mode==1||mode==2)fault=mode;
 setup();assert(!pins[30]&&!pins[2]);loop();
 if(!k::locked){
  assert(k::active&&pins[2]&&pins[30]);
  for(auto &reg:regs)assert(reg[5]==(MODE==0?97:MODE==1?101:96));
  uint32_t t=k::last;
  for(int i=0;i<40000&&!k::locked;i++){
   t+=k::period;sim=t;
   if(mode==3||mode==4)fault=mode;
   if(mode==5)Serial.hold=true;
   if(mode==6)irq[7]();
   if(mode==7){irq[21]();irq[21]();}
   if(mode==8){sim+=k::period*17;loop();break;}
   if(i==2)irq[23]();
   for(int p:k::drdy){if(mode==9&&p==29)sim+=2000;irq[p]();}
   loop();
  }
  if(mode==0){assert(k::indexK==40000);k::finish(k::OK);}
 }
 const int errors[]={0,1,2,6,8,9,3,11,3,4};
 assert(k::locked&&k::terminal.error==errors[mode]);
 assert(!pins[2]&&!pins[30]&&!pins[22]&&!pins[3]&&!pins[4]);
}
