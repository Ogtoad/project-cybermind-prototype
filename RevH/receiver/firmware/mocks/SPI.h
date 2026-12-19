#pragma once
#include <cstring>
#define MSBFIRST 1
#define SPI_MODE1 1
struct SPISettings{SPISettings(int,int,int){}};
uint8_t regs[4][13];
struct SPIClass{
 int id;
 void begin(){}
 void beginTransaction(SPISettings){}
 void endTransaction(){}
 uint8_t transfer(uint8_t b){
  assert(active>=0 && active/2==id);
  if(!idx)op=b;
  if(++idx==3){
   int r=op&31;
   if(op&64)regs[active][r]=b;
   return r?regs[active][r]:0x3e;
  }
  return 0;
 }
 void transfer(const void*,void *buf,int n){
  assert(active>=0 && active/2==id && n==27);
  uint8_t *p=(uint8_t*)buf;
  memset(p,0,n);p[0]=0xc0;p[5]=active+1;
  ARM_DWT_CYCCNT+=9000;
 }
} SPI{0},SPI1{1};
