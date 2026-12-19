#define main burst_test
#include "test.c"
#undef main
#include "stream.h"
static Packet slots[2];
static FILE *sink;
static unsigned sent;
static int tx_init(void){return scenario!=TX_INIT_ERR;}
static int submit(volatile Packet *p){
    assert(p==&slots[sent%2] && p->f.seq==sent);
    if(scenario==TX_ERR && sent==4)return 0;
    sent++;
    if(scenario==OK)assert(fwrite((const void*)p,sizeof *p,1,sink)==1);
    return 1;
}
int main(void){
    sink=stdout;
    for(scenario=11;scenario>0;scenario--){
        sent=0;
        int ret=stream(&c,slots,10000);
        assert(ret==scenario && !running && sent==c.count);
        if(scenario==OK)assert(sent==10000);
        if(scenario==TX_ERR)assert(sent==4);
    }
    return 0;
}
