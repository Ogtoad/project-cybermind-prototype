#pragma once
#include <cassert>
#include <cstdint>
#include <cstdio>
#include <cstring>
#define F_CPU 600000000
#define HIGH 1
#define LOW 0
#define OUTPUT 1
#define INPUT 0
#define RISING 1
#define FALLING 2
#define USB_SERIAL_DTR 1
#define DMAMEM
unsigned ARM_DEMCR,ARM_DWT_CTRL,ARM_DEMCR_TRCENA,ARM_DWT_CTRL_CYCCNTENA;
uint32_t sim=0;
#define ARM_DWT_CYCCNT (sim+=6)
bool pins[42],usb_configuration=true,usb_cdc_line_rtsdtr=true;
void (*irq[42])();
void attachInterrupt(int p,void(*fn)(),int){irq[p]=fn;}
void detachInterrupt(int p){irq[p]=nullptr;}
void digitalWrite(int p,int v){pins[p]=v;}
int digitalRead(int p){return pins[p];}
void pinMode(int,int){}
void delayMicroseconds(int n){sim+=600*n;}
void delayNanoseconds(int n){sim+=n*3/5;}
void delay(int n){sim+=600000*n;}
void noInterrupts(){}
void interrupts(){}
struct SerialMock{
 bool hold=false;int count=0;uint8_t buf[8]={'A','R','M','K',1,0,0,0};
 void begin(int){}
 int availableForWrite(){return hold?0:512;}
 int available(){return count<8;}
 int read(){return buf[count++];}
 size_t write(const uint8_t*p,size_t n){return fwrite(p,1,n,stdout);}
}Serial;
