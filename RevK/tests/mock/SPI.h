#pragma once
#define MSBFIRST 1
#define SPI_MODE1 1
struct SPISettings{SPISettings(int,int,int){}};
struct EventResponder{bool done=false;operator bool(){return done;}};
int fault;uint8_t regs[6][13];int pending;
struct SPIClass{
 int bus,idx=0,op=0;
 void begin(){}
 void end(){}
 void beginTransaction(SPISettings){}
 void endTransaction(){}
 int select(){
  int pin[]={5,6,9,10,17,28},d=-1;
  for(int i=0;i<6;i++)if(!pins[pin[i]]&&((i==0||i==1||i==5)?0:1)==bus){assert(d==-1);d=i;}
  return d;
 }
 uint8_t transfer(uint8_t v){
  int d=select();assert(d>=0&&pins[30]&&pins[4]&&pins[3]);
  if(!idx){op=v;idx=v>=32;return 0;}
  if(++idx==2)return 0;
  idx=0;int r=op&31;assert(r<=12);
  if(op&64)regs[d][r]=v;
  return r?(regs[d][r]^(fault==2)):(fault==1?0:0x3e);
 }
 bool transfer(const void*,void*result,size_t len,EventResponder&done){
  assert(len==27);int d=select();
  assert(bus==pending);pending^=1;
  if(bus)sim+=8700;
  done.done=fault!=3;
  if(d<0){assert(!pins[2]);return true;}
  assert(pins[2]&&pins[22]);
  auto p=(uint8_t*)result;memset(p,0,len);p[0]=fault==4?0:0xc0;
  for(int i=0;i<8;i++){
   int x=d*8+i+1;
   if(x==48)x=-8388608;
   if(x==47)x=8388607;
   for(int b=0;b<3;b++)p[3+i*3+b]=x>>(16-b*8);
  }
  return true;
 }
} SPI{0},SPI1{1};
