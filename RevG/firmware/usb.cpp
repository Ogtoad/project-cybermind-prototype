#include <Arduino.h>
#include <SPI.h>
extern "C" volatile uint8_t usb_high_speed;
namespace afe {
#include "acquire.h"
#include "stream.h"
constexpr int cs[]={5,6,9,10}, ready[]={7,8,14,15};
constexpr int go=2,rst=3,pwd=4;
static Capture diag;
static Packet slots[2];
static uint32_t ticks(){return ARM_DWT_CYCCNT;}
static void wait_us(uint32_t us){delayMicroseconds(us);}
static void start(int run){digitalWriteFast(go,run);}
static void rate(unsigned hz){
    SPISettings settings(hz,MSBFIRST,SPI_MODE1);
    SPI.beginTransaction(settings); SPI1.beginTransaction(settings);
}
static int setup(){
    ARM_DEMCR|=ARM_DEMCR_TRCENA;
    ARM_DWT_CTRL|=ARM_DWT_CTRL_CYCCNTENA;
    for(int i=0;i<4;i++){
        pinMode(cs[i],OUTPUT);digitalWrite(cs[i],HIGH);pinMode(ready[i],INPUT);
    }
    for(int pin : {go,rst,pwd}){pinMode(pin,OUTPUT);digitalWrite(pin,LOW);}
    SPI.begin();SPI1.begin();rate(500000);
    delay(10); digitalWriteFast(pwd,HIGH);digitalWriteFast(rst,HIGH);
    delay(1000);digitalWriteFast(rst,LOW);wait_us(10);digitalWriteFast(rst,HIGH);wait_us(100);
    return 1;
}
static int fast(){SPI.endTransaction();SPI1.endTransaction();rate(15000000);return 1;}
static int command(unsigned d,uint8_t op,uint8_t *v){
    SPIClass &bus=d<2?SPI:SPI1;
    digitalWrite(cs[d],LOW);wait_us(1);
    bus.transfer(op);
    if(v){bus.transfer(0);*v=bus.transfer((op&0x40)?*v:0);}
    wait_us(4);digitalWrite(cs[d],HIGH);wait_us(4);
    return 1;
}
static int edge(uint32_t *t){
    uint32_t begin=ticks();
    for(int level=1;level>=0;--level){
        while(digitalReadFast(7)!=level||digitalReadFast(8)!=level||
              digitalReadFast(14)!=level||digitalReadFast(15)!=level)
            if(ticks()-begin>1200000)return 0;
    }
    *t=ticks();return 1;
}
static void read_adc(SPIClass &bus,unsigned d,volatile uint8_t *out){
    static const uint8_t zeros[27]={};
    uint8_t input[27];
    digitalWrite(cs[d],LOW);delayNanoseconds(150);
    bus.transfer(zeros,input,27);
    wait_us(3);digitalWrite(cs[d],HIGH);
    for(int i=0;i<27;i++)out[i]=input[i];
}
static int pair(unsigned d,volatile uint8_t *a,volatile uint8_t *b){
    read_adc(SPI,d,a);read_adc(SPI1,d+2,b);return 1;
}
#include "queue.h"
static int tx_init(){return usb_high_speed && Serial;}
static int submit(volatile Packet *p){
    if(!usb_configuration || !(usb_cdc_line_rtsdtr & USB_SERIAL_DTR))return 0;
    return enqueue(p,Serial);
}
}
void setup(){
    Serial.begin(115200);
    while(!Serial)delay(5);
    afe::diag.result=afe::stream(&afe::diag,afe::slots,0);
    pinMode(16,OUTPUT);
}
void loop(){
    for(unsigned i=0;i<afe::diag.result;i++){
        digitalWriteFast(16,HIGH);delay(120);digitalWriteFast(16,LOW);delay(150);
    }
    delay(1200);
}
