// Rev M, Guard-M required, Teensy 4.1. Electronic phantom only. Never connect to a body.
#include <Arduino.h>
#include <SPI.h>
#include <string.h>
extern "C" volatile uint8_t usb_high_speed;
#ifndef RATE
#define RATE 2000
#endif
#ifndef MODE
#define MODE 0
#endif
namespace k {
static_assert(RATE==2000||RATE==4000||RATE==8000);
static_assert(MODE>=0&&MODE<=2);
static_assert(F_CPU==600000000);
constexpr uint32_t us=F_CPU/1000000, period=F_CPU/RATE;
constexpr int cs[]={5,6,9,10,17,28}, drdy[]={7,8,14,15,20,29};
constexpr int inputs[]={21,23,24,25},start=2,rst=3,pwd=4,run=30,mark=22;
constexpr int order[][2]={{0,2},{1,3},{5,4}};
enum Fault:uint8_t {OK,ID,REG,EDGE,SKEW,INTERVAL,DMA,LATE,STATUS,OVERFLOW,LINK,EVENT,GUARD};
struct Frame {
    char magic[4];
    uint8_t version,mode,kind,error;
    uint32_t rate,epoch;
    uint64_t index,tick;
    uint16_t skew[6]; // cycles since first observed falling edge
    uint8_t mask,levels;
    uint8_t adc[162];
    int32_t event[4]; // cycles relative to tick, valid only if mask bit set
    uint32_t crc;
} __attribute__((packed));
static_assert(sizeof(Frame)==228);
static constexpr uint32_t lut[]={
#include "crc.inc"
};
uint32_t checksum(const Frame &f){
    uint32_t v=~0u;const auto *b=(const uint8_t*)&f;
    for(unsigned i=0;i<sizeof(f)-4;++i)v=(v>>8)^lut[(v^b[i])&255];
    return ~v;
}
uint32_t now(){return ARM_DWT_CYCCNT;}
volatile uint32_t stamp[6],events[4],edges,mask;
volatile bool duplicate,eventLoss;
template<int I> void ready(){
    uint32_t t=now();
    if(edges&(1u<<I))duplicate=true;
    stamp[I]=t;edges|=1u<<I;
}
template<int I> void external(){
    uint32_t t=now();
    if(mask&(1u<<I))eventLoss=true;
    events[I]=t;mask|=1u<<I;
}
void (*const adcIRQ[])()={ready<0>,ready<1>,ready<2>,ready<3>,ready<4>,ready<5>};
void (*const extIRQ[])()={external<0>,external<1>,external<2>,external<3>};
DMAMEM static uint8_t tx[32] __attribute__((aligned(32)));
DMAMEM static uint8_t rx[2][32] __attribute__((aligned(32)));
EventResponder doneA,doneB;
Frame queue[256],terminal;
uint32_t head,tail,last,epoch;
uint64_t indexK,extended;
bool active,locked;
constexpr int allowPin=0,armPin=31,feedback=32;
bool spiReady=false;
bool enabled(){return digitalRead(feedback)==HIGH;}
void pinsLow(){
    const int low[]={allowPin,armPin,start,run,rst,pwd,mark,13,11,26,27};
    for(int p:low){digitalWrite(p,LOW);pinMode(p,OUTPUT);}
    for(int p:cs){digitalWrite(p,LOW);pinMode(p,OUTPUT);}
    for(int p:drdy)pinMode(p,INPUT);
    for(int p:inputs)pinMode(p,INPUT_PULLDOWN);
    pinMode(feedback,INPUT_PULLDOWN);
}
void speed(unsigned hz){
    SPISettings set(hz,MSBFIRST,SPI_MODE1);
    SPI.beginTransaction(set);SPI1.beginTransaction(set);
}
uint8_t command(int d,uint8_t op,uint8_t val=0){
    SPIClass &port=(d==0||d==1||d==5)?SPI:SPI1;
    digitalWrite(cs[d],LOW);delayMicroseconds(1);
    port.transfer(op);
    if(op>=0x20){port.transfer(0);val=port.transfer(val);}
    delayMicroseconds(3);digitalWrite(cs[d],HIGH);delayMicroseconds(3);
    return val;
}
bool complete(uint32_t begin,uint32_t limit){
    // PJRC EventResponder stores completion in a nonvolatile bool.
    for(;;){
        asm volatile("" ::: "memory");
        if(now()-begin>=limit)return false;
        if(doneA && doneB)return true;
    }
}
bool link();
Fault configure(){
    // Hold MR low until controls are quiescent. No retry after an undervoltage.
    delay(2);
    if(enabled())return GUARD;
    digitalWrite(allowPin,HIGH);
    delay(100);
    if(enabled())return GUARD;
    if(!link())return LINK;
    digitalWrite(armPin,HIGH);delayMicroseconds(10);
    digitalWrite(armPin,LOW);delayMicroseconds(10);
    if(!enabled())return GUARD;
    for(int p:cs)digitalWrite(p,HIGH);
    SPI.begin();SPI1.begin();spiReady=true;speed(1000000);
    digitalWrite(pwd,HIGH);delayMicroseconds(10);
    digitalWrite(run,HIGH);delay(1000);
    if(!enabled())return GUARD;
    // Only arm after validating worst-case VCAP1 rise on the physical assembly.
    digitalWrite(rst,HIGH);delayMicroseconds(50);
    digitalWrite(rst,LOW);delayMicroseconds(10);
    digitalWrite(rst,HIGH);delayMicroseconds(100);
    constexpr uint8_t cfg[]={0,uint8_t(RATE==2000?0xd3:RATE==4000?0xd2:0xd1),
        uint8_t(MODE==1?0xd1:0xc0),0xe0,0};
    for(int d=0;d<6;d++){
        command(d,0x11);
        if((command(d,0x20)&31)!=0x1e)return ID;
        for(int r=1;r<=12;r++){
            uint8_t want=r<5?cfg[r]:(MODE==0?0x61:MODE==1?0x65:0x60);
            command(d,0x40+r,want);
            if((command(d,0x20+r)^want)&(r==3?0xfe:0xff))return REG;
        }
    }
    delay(500);
    if(!enabled())return GUARD;
    if(!link())return LINK;
    for(int d=0;d<6;d++)command(d,0x10);
    SPI.endTransaction();SPI1.endTransaction();speed(10000000);
    memset(tx,0,sizeof(tx));
    // Allocate and warm both DMA channels with all chip selects high.
    uint32_t t=now();
    if(!SPI.transfer(tx,rx[0],27,doneA)||!SPI1.transfer(tx,rx[1],27,doneB)
       ||!complete(t,5000*us))return DMA;
    for(int i=0;i<6;i++)attachInterrupt(drdy[i],adcIRQ[i],FALLING);
    for(int i=0;i<4;i++)attachInterrupt(inputs[i],extIRQ[i],RISING);
    noInterrupts();mask=edges=0;duplicate=eventLoss=false;
    last=now();digitalWrite(start,HIGH);interrupts();
    return OK;
}
void shutdown(){
    digitalWrite(mark,LOW);digitalWrite(start,LOW);
    for(int p:drdy)detachInterrupt(p);
    for(int p:inputs)detachInterrupt(p);
    for(int p:cs)digitalWrite(p,HIGH);
    digitalWrite(rst,LOW);digitalWrite(pwd,LOW);delayMicroseconds(5);
    digitalWrite(run,LOW);digitalWrite(allowPin,LOW);
    if(spiReady){SPI.endTransaction();SPI1.endTransaction();SPI.end();SPI1.end();}
    pinsLow();
}
void header(Frame &f){
    memcpy(f.magic,"CMK1",4);f.version=1;f.mode=MODE;f.rate=RATE;
    f.epoch=epoch;f.index=indexK;f.tick=extended;
}
Fault sample(Frame &f){
    uint32_t s[6],ev[4];bool dup,loss;
    noInterrupts();
    for(int i=0;i<6;i++)s[i]=stamp[i];
    for(int i=0;i<4;i++)ev[i]=events[i];
    f.mask=mask;mask=edges=0;dup=duplicate;loss=eventLoss;
    interrupts();
    if(dup)return EDGE;
    if(loss)return EVENT;
    uint32_t first=s[0];
    for(auto t:s)if(int32_t(t-first)<0)first=t;
    for(int i=0;i<6;i++){
        uint32_t dt=s[i]-first;
        if(dt>us*2)return SKEW;
        f.skew[i]=dt;
    }
    uint32_t delta=first-last;
    if(indexK && (delta<period-period/10||delta>period+period/10))return INTERVAL;
    extended+=delta;last=first;header(f);f.kind=f.error=f.levels=0;
    for(int i=0;i<4;i++){
        f.event[i]=(f.mask&(1<<i))?int32_t(ev[i]-first):0;
        f.levels|=digitalRead(inputs[i])<<i;
    }
    digitalWrite(mark,HIGH);
    for(auto &pair:order){
        int a=pair[0],b=pair[1];
        digitalWrite(cs[a],LOW);digitalWrite(cs[b],LOW);delayNanoseconds(250);
        if(!SPI.transfer(tx,rx[0],27,doneA)||!SPI1.transfer(tx,rx[1],27,doneB)
            ||!complete(first,period-6*us))return DMA;
        delayMicroseconds(3);
        digitalWrite(cs[a],HIGH);digitalWrite(cs[b],HIGH);
        for(int j=0;j<2;j++){
            if((rx[j][0]&0xf0)!=0xc0)return STATUS;
            memcpy(f.adc+27*pair[j],rx[j],27);
        }
    }
    digitalWrite(mark,LOW);
    if(!enabled())return GUARD;
    if(edges||now()-first>=period-3*us)return LATE;
    f.crc=checksum(f);++indexK;
    return OK;
}
bool link(){return usb_high_speed && usb_configuration && (usb_cdc_line_rtsdtr&USB_SERIAL_DTR);}
bool writeFrame(const Frame &f){return Serial.write((const uint8_t*)&f,sizeof(f))==sizeof(f);}
Fault pump(){
    if(!link())return LINK;
    if(head!=tail && Serial.availableForWrite()>=int(sizeof(Frame))){
        if(!writeFrame(queue[tail&255]))return LINK;
        ++tail;
    }
    return OK;
}
void finish(Fault cause){
    if(cause==OK && !enabled())cause=GUARD;
    shutdown();delayMicroseconds(100);
    if(enabled())cause=GUARD;
    active=false;locked=true;
    uint32_t t=now();
    while(head!=tail && now()-t<us*100000)if(pump()!=OK)break;
    header(terminal);terminal.kind=1;terminal.error=cause;
    terminal.crc=checksum(terminal);
    if(head==tail&&link())writeFrame(terminal);
}
void service(){
    if(!active)return;
    if(!enabled()){finish(GUARD);return;}
    if(!link()){finish(LINK);return;}
    // A stop is a request to finish the last observed conversion.
    // Drain a partial bank set or fail the normal edge deadline.
    static bool stopping=false;
    if(Serial.available()&&Serial.read()=='X')stopping=true;
    if(duplicate){finish(EDGE);return;}
    if(eventLoss){finish(EVENT);return;}
    if(edges==63){
        if(head-tail>=256){finish(OVERFLOW);return;}
        Fault e=sample(queue[head&255]);
        if(e!=OK){finish(e);return;}
        ++head;
    }else if(duplicate||now()-last>(indexK?period+period/4:period*16)){
        finish(EDGE);return;
    }
    if(stopping && indexK){
        // Snapshot the acquisition boundary before committing a clean terminal.
        noInterrupts();
        bool quiet=!edges && !duplicate && !eventLoss;
        if(quiet){
            digitalWrite(start,LOW);
            for(int p:drdy)detachInterrupt(p);
            for(int p:inputs)detachInterrupt(p);
        }
        interrupts();
        if(quiet){finish(OK);return;}
    }
    if(!edges && pump()!=OK)finish(LINK);
}
}
void setup(){
    ARM_DEMCR|=ARM_DEMCR_TRCENA;ARM_DWT_CTRL|=ARM_DWT_CTRL_CYCCNTENA;
    k::pinsLow();Serial.begin(115200);
}
void loop(){
    using namespace k;
    static uint8_t arm[8];static int used;
    if(locked)return;
    if(active){service();return;}
    if(!link()){used=0;return;}
    while(Serial.available()){
        arm[used++]=Serial.read();
        if(used<8)continue;
        if(memcmp(arm,"ARMM",4)){memmove(arm,arm+1,7);used=7;continue;}
        memcpy(&epoch,arm+4,4);used=0;
        Fault e=configure();
        if(e!=OK)finish(e);else active=true;
        return;
    }
}
