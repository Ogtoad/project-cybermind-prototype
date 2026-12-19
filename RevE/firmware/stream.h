// Fixed 124-byte records. The last magic byte encodes the input mode.
typedef struct { uint32_t magic; Frame f; uint32_t crc; } Packet;
_Static_assert(sizeof(Packet)==124,"wire layout");
enum {TX_INIT_ERR=10,TX_ERR=11};
static int tx_init(void);
static int submit(volatile Packet *p);
static uint32_t checksum(volatile Packet *p){
    static const uint32_t lut[256]={
#include "crc.inc"
    };
    volatile unsigned char *b=(volatile unsigned char*)p;
    uint32_t v=~0u;
    for(unsigned i=0;i<120;i++)v=(v>>8)^lut[(v^b[i])&255];
    return ~v;
}
static int stream(volatile Capture *c,volatile Packet slots[2],uint32_t limit){
    c->magic=0x45323341;c->count=c->result=c->ids=c->peak=0;
    c->mode=MODE;c->hz=64000000;c->rate=8000;
    if(!setup())return CLOCK_ERR;
    int err=configure(c);
    if(err)return err;
    if(!tx_init())return TX_INIT_ERR;
    uint32_t prev=0,seq=0,warm=8;
    start(1);
    do {
        volatile Packet *p=&slots[seq&1];
        volatile Frame *f=&p->f;
        uint32_t t;
        if(!edge(&t)){err=EDGE_ERR;break;}
        if(warm!=8 && (t-prev<7200 || t-prev>8800)){err=INTERVAL_ERR;break;}
        prev=t;
        if(!pair(0,f->raw[0],f->raw[2])||!pair(1,f->raw[1],f->raw[3])){err=SPI_ERR;break;}
        for(unsigned k=0;k<4;k++)if((f->raw[k][0]&0xf0)!=0xc0)err=STATUS_ERR;
        if(err)break;
        if(!warm){
            p->magic=0x30323345u+((unsigned)MODE<<24);
            f->seq=seq;f->tick=t;p->crc=checksum(p);
        }
        uint32_t dt=ticks()-t;
        if(dt>c->peak)c->peak=dt;
        if(dt>=7200){err=LATE_ERR;break;}
        if(warm){warm--;continue;}
        if(!submit(p)){err=TX_ERR;break;}
        c->count=++seq;
    }while(!limit||seq!=limit);
    start(0);
    return err?err:OK;
}
