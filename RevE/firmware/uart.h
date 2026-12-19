#include "stream.h"
#define UART 0x40004c00u
#define DMA 0x40020000u
static int tx_init(void){
    // PLL2Q = 64 MHz / 10 * 60 / 4 = 96 MHz
    uint32_t t=ticks();
    R(RCC)|=BIT(26);
    while(!(R(RCC)&BIT(27)))if(ticks()-t>6400000)return 0;
    R(RCC+0x54)=(R(RCC+0x54)&~7u)|1;
    R(RCC+0xd8)|=1;
    R(RCC+0xe8)|=BIT(19);
    (void)R(RCC+0xe8);
    pin(3,1,2,8); // PD1 UART4_TX
    R(UART)=BIT(15);
    R(UART+12)=0x10;
    R(UART+8)=BIT(7);
    R(UART)|=BIT(3)|1;
    while(!(R(UART+28)&BIT(21)))if(ticks()-t>12800000)return 0;
    if(R(DMA+16)&1)return 0;
    R(0x40020800)=64; // DMAMUX1 channel 0, UART4_TX
    R(DMA+24)=UART+40;
    R(DMA+8)=0x3d;
    return 1;
}
static int submit(volatile Packet *p){
    if((R(DMA+16)&1)||(R(DMA)&0x0d))return 0;
    R(DMA+8)=0x3d;
    R(DMA+28)=(uint32_t)(uintptr_t)p;
    R(DMA+20)=sizeof(Packet);
    __asm volatile("dsb" ::: "memory");
    R(DMA+16)=BIT(10)|BIT(6)|1;
    return 1;
}
