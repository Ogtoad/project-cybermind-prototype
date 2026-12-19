#ifdef __cplusplus
#define SIZE_ASSERT static_assert
#else
#define SIZE_ASSERT _Static_assert
#endif
// Laboratory only. No electrode use. STM32H743, ADS1299 x4.
#include <stdint.h>
#ifndef MODE
#define MODE 0
#endif
#if MODE < 0 || MODE > 2
#error MODE must be 0 (short), 1 (test), or 2 (simulator)
#endif
#define FRAMES 2048u
typedef struct { uint32_t seq,tick; uint8_t raw[4][27]; } Frame;
typedef struct { uint32_t magic,mode,count,result,hz,rate,ids,peak; Frame f[FRAMES]; } Capture;
SIZE_ASSERT(sizeof(Frame)==116 && sizeof(Capture)==237600,"capture layout");
enum {OK=1, CLOCK_ERR=2, SPI_ERR=3, ID_ERR=4, CONFIG_ERR=5, EDGE_ERR=6,
      INTERVAL_ERR=7, STATUS_ERR=8, LATE_ERR=9};
static int setup(void);
static int command(unsigned dev,uint8_t op,uint8_t *value);
static int fast(void);
static void start(int run);
static uint32_t ticks(void);
static int edge(uint32_t *t);
static int pair(unsigned first, volatile uint8_t *a,volatile uint8_t *b);
static void wait_us(uint32_t us);
static int configure(volatile Capture *c){
    // CONFIG1 multiple readback, external clock, 8 kSPS. CONFIG3 internal reference.
    const uint8_t regs[]={0xd1,MODE==1?0xd1:0xc0,0xe0,0};
    for(unsigned i=0;i<4;i++){
        uint8_t v=0;
        if(!command(i,0x11,0)||!command(i,0x20,&v))return SPI_ERR;
        c->ids|=(uint32_t)v<<(8*i);
        if((v&31)!=0x1e)return ID_ERR;
        for(unsigned j=1;j<=12;j++){
            uint8_t want=j<=4?regs[j-1]:(MODE==0?0x61:MODE==1?0x65:0x60);
            v=want;
            if(!command(i,0x40+j,&v)||!command(i,0x20+j,&v))return SPI_ERR;
            if((v^want)&(j==3?0xfe:0xff))return CONFIG_ERR;
        }
    }
    wait_us(500000);
    for(unsigned i=0;i<4;i++)if(!command(i,0x10,0))return SPI_ERR;
    return fast()?0:SPI_ERR;
}
static __attribute__((unused)) int acquire(volatile Capture *c){
    c->magic=0x44323341; c->count=c->result=c->ids=c->peak=0;
    c->mode=MODE; c->hz=64000000; c->rate=8000;
    if(!setup())return CLOCK_ERR;
    int err=configure(c);
    if(err)return err;
    start(1);
    uint32_t prev=0;
    for(unsigned i=0;i<FRAMES+8;i++){
        volatile Frame *f=&c->f[i<8?0:i-8];
        uint32_t t;
        if(!edge(&t)){err=EDGE_ERR;break;}
        if(i && (t-prev<7200 || t-prev>8800)){err=INTERVAL_ERR;break;}
        prev=t;
        if(!pair(0,f->raw[0],f->raw[2])||!pair(1,f->raw[1],f->raw[3])){err=SPI_ERR;break;}
        uint32_t elapsed=ticks()-t;
        if(elapsed>c->peak)c->peak=elapsed;
        if(elapsed>=7200){err=LATE_ERR;break;}
        for(unsigned k=0;k<4;k++)if((f->raw[k][0]&0xf0)!=0xc0)err=STATUS_ERR;
        if(err)break;
        if(i>=8){f->seq=i-8; f->tick=t; c->count=i-7;}
    }
    start(0);
    return err?err:OK;
}
