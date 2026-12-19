#include "acquire.h"
#include <assert.h>
#include <stdio.h>
#include <string.h>
static Capture c;
static int scenario,running;
static uint32_t now,num;
static uint8_t reg[4][13];
static int setup(void){now=0xffff0000;num=0;return scenario!=CLOCK_ERR;}
static int fast(void){return 1;}
static void wait_us(uint32_t t){(void)t;}
static uint32_t ticks(void){return now;}
static void start(int run){running=run;}
static int command(unsigned d,uint8_t op,uint8_t *v){
    if(op==0x11 || op==0x10)return 1;
    unsigned j=op&31;
    if(op&64) reg[d][j]=*v;
    else if(!j)*v=(d==2 && scenario==ID_ERR)?0x3d:0x3e;
    else *v=reg[d][j]^(scenario==CONFIG_ERR && j==6);
    return 1;
}
static int edge(uint32_t *t){
    assert(running);
    num++;now=0xffff0000u+num*8000u;
    if(num==13 && scenario==INTERVAL_ERR)now+=8000;
    *t=now;return !(num==13 && scenario==EDGE_ERR);
}
static int pair(unsigned first,volatile uint8_t *a,volatile uint8_t *b){
    assert(first<2);
    now+=scenario==LATE_ERR && num==13?3800:2000;
    a[0]=b[0]=(scenario==STATUS_ERR && num==13)?0:0xc0;
    a[5]=first+1;b[5]=first+3;
    a[6]=0x80;b[6]=0x7f;b[7]=b[8]=0xff;
    return !(scenario==SPI_ERR && num==13);
}
int main(int argc,char **argv){
    for(scenario=9;scenario>0;scenario--){
        c.result=acquire(&c);
        assert(c.result==(unsigned)scenario && !running);
        assert(c.count==(scenario==OK?FRAMES:scenario>=EDGE_ERR||scenario==SPI_ERR?4u:0u));
    }
    for(int i=0;i<4;i++){
        assert(reg[i][1]==0xd1 && reg[i][2]==(MODE==1?0xd1:0xc0) && reg[i][3]==0xe0);
        for(int j=5;j<=12;j++)assert(reg[i][j]==(MODE==0?97:MODE==1?101:96));
    }
    if(argc>1){FILE *f=fopen(argv[1],"wb");assert(f && fwrite(&c,sizeof c,1,f)==1);fclose(f);}
    printf("Mode %d PASS: complete burst and eight fault paths\n",MODE);
    return 0;
}
