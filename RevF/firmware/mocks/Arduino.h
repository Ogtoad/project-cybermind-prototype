#pragma once
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <initializer_list>
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT 0
#define ARM_DEMCR_TRCENA 1
#define ARM_DWT_CTRL_CYCCNTENA 1
uint32_t ARM_DEMCR,ARM_DWT_CTRL,ARM_DWT_CYCCNT;
int usb_configuration=1,usb_cdc_line_rtsdtr=1,USB_SERIAL_DTR=1;
int pins[40],reading,num,hold,active=-1,idx,op;
uint32_t tick;
struct MockPort{
 void begin(int){}
 operator bool(){return true;}
 int availableForWrite(){return hold || (num>12&&num<90)?0:4096;}
 unsigned write(uint8_t *b,unsigned n){return fwrite(b,1,n,stdout);}
} Serial;
void delay(int){}
void delayMicroseconds(unsigned us){ARM_DWT_CYCCNT+=600*us;}
void delayNanoseconds(int){}
void pinMode(int,int){}
void digitalWrite(int p,int v){
 pins[p]=v;
 if(p==2&&v){tick=0xfffe0000;reading=num=0;}
 if(p==5||p==6||p==9||p==10){
  active=v?-1:(p==5?0:p==6?1:p==9?2:3);idx=0;
 }
}
#define digitalWriteFast digitalWrite
int digitalReadFast(int p){
 int val=!reading;
 if(p==15){
  reading=!reading;
  if(!reading){num++;tick+=75000;ARM_DWT_CYCCNT=tick;}
 }
 return val;
}
