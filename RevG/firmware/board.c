#include "acquire.h"
// STM32H743ZI, reset clock tree. No RTOS, caches, interrupts or HAL.
#define R(x) (*(volatile uint32_t *)(uintptr_t)(x))
#define B(x) (*(volatile uint8_t *)(uintptr_t)(x))
#define BIT(x) (1u<<(x))
#define RCC 0x58024400u
#define GPIO(i) (0x58020000u+1024u*(i))
#define A 0x40013000u
#define Z 0x40003c00u
#define CAP ((volatile Capture*)0x24000000u)
static uint32_t ticks(void){return R(0xe0001004);}
static void wait_us(uint32_t us){uint32_t t=ticks();while(ticks()-t<64*us){}}
static void put(unsigned port,unsigned pin,int high){
    R(GPIO(port)+24)=BIT(pin+(high?0:16));
}
static void pin(unsigned port,unsigned p,unsigned mode,unsigned af){
    uint32_t g=GPIO(port), r=g+32+4*(p/8),shift=4*(p%8);
    R(r)=(R(r)&~(15u<<shift))|(af<<shift);
    R(g+8)|=2u<<(2*p);
    R(g)=(R(g)&~(3u<<(2*p)))|(mode<<(2*p));
}
static void start(int run){put(4,3,run);}
static void cs(unsigned d,int enable){put(3,11+d,!enable);}
static void spi(unsigned s,unsigned div){
    R(s)=BIT(12);
    R(s+8)=7|(div<<28); // 8 bits, one-byte FIFO threshold
    R(s+12)=BIT(31)|BIT(26)|BIT(24)|BIT(22); // keep pins, software NSS, mode 1
}
static int setup(void){
    R(0xe000edfc)|=BIT(24); R(0xe0001fb0)=0xc5acce55;
    R(0xe0001000)|=1;
    uint32_t t=ticks();
    for(volatile int i=0;i<100;i++){}
    if(ticks()==t)return 0;
    // HSI / 10 * 60 / 3 -> PLL1Q 128 MHz. SYSCLK remains HSI.
    if(R(RCC)&BIT(24))return 0;
    R(RCC+0x28)=(10u<<4)|(10u<<12);
    R(RCC+0x38)=59|(1u<<9)|(3u<<16)|(1u<<24);
    R(RCC+0x30)=59|(1u<<9)|(2u<<16)|(1u<<24);
    R(RCC+0x2c)=(2u<<2)|BIT(17)|(2u<<6)|BIT(20);
    R(RCC+0x50)&=~(7u<<12); R(RCC)|=BIT(24);
    while(!(R(RCC)&BIT(25)))if(ticks()-t>6400000)return 0;
    R(RCC+0xe0)|=0x5f; R(RCC+0xe8)|=BIT(15); R(RCC+0xf0)|=BIT(12);
    (void)R(RCC+0xf0);
    for(unsigned i=0;i<4;i++){cs(i,0);pin(3,i+11,1,0);pin(3,i+4,0,0);}
    start(0);put(4,4,0);put(6,2,0);
    pin(4,3,1,0);pin(4,4,1,0);pin(6,2,1,0);
    spi(A,7);spi(Z,7);
    pin(0,5,2,5);pin(0,6,2,5);pin(1,5,2,5);
    for(unsigned i=10;i<=12;i++)pin(2,i,2,6);
    wait_us(10000);put(6,2,1);put(4,4,1);
    wait_us(1000000);put(4,4,0);wait_us(10);put(4,4,1);wait_us(100);
    return 1;
}
static int fast(void){spi(A,3);spi(Z,3);return 1;}
static inline void begin(unsigned s,unsigned n){
    R(s+24)=0xff8; R(s+4)=n; R(s)|=1;
}
static inline void end(unsigned s){R(s+24)=0xff8; R(s)&=~1u;}
static int command(unsigned d,uint8_t op,uint8_t *v){
    unsigned s=d<2?A:Z,n=v?3:1;
    cs(d,1);wait_us(1);begin(s,n);
    B(s+32)=op;
    if(v){B(s+32)=0;B(s+32)=(op&0x40)?*v:0;}
    R(s)|=BIT(9);
    uint32_t t=ticks();int good=1;
    for(unsigned j=0;j<n;j++){
        while(!(R(s+20)&1))if(ticks()-t>64000){good=0;goto done;}
        uint8_t x=B(s+48);if(j==2)*v=x;
    }
    while(!(R(s+20)&8))if(ticks()-t>64000){good=0;break;}
done:
    wait_us(4);end(s);cs(d,0);wait_us(4);return good;
}
static int edge(uint32_t *out){
    uint32_t t=ticks();
    while((R(GPIO(3)+16)&0xf0)!=0xf0)if(ticks()-t>128000)return 0;
    while(R(GPIO(3)+16)&0xf0)if(ticks()-t>128000)return 0;
    *out=ticks();return 1;
}
// Preload 16 bytes on both full-size SPI peripherals, then feed both FIFOs.
static int pair(unsigned d,volatile uint8_t *a,volatile uint8_t *b){
    uint32_t t=ticks();unsigned tx=16,rx=0;int good=0;
    cs(d,1);cs(d+2,1);begin(A,27);begin(Z,27);
    for(unsigned i=0;i<16;i++){B(A+32)=0;B(Z+32)=0;}
    R(A)|=BIT(9);R(Z)|=BIT(9);
    while(rx<27){
        uint32_t sa=R(A+20),sz=R(Z+20);
        if(((sa|sz)&0x270)||ticks()-t>6400)goto done;
        if(tx<27 && (sa&sz&2)){B(A+32)=0;B(Z+32)=0;tx++;}
        if(sa&sz&1){a[rx]=B(A+48);b[rx]=B(Z+48);rx++;}
    }
    while(!(R(A+20)&R(Z+20)&8))if(ticks()-t>6400)goto done;
    good=1;
done:
    wait_us(3);end(A);end(Z);cs(d,0);cs(d+2,0);wait_us(2);return good;
}
#ifdef STREAM
#include "uart.h"
#endif
void fault(void){for(;;){}}
void reset(void){
    __asm volatile("cpsid i");
    R(0x5802480c)=(R(0x5802480c)&~7u)|2u; // internal LDO, MB1364
    while(!(R(0x58024804)&BIT(13))){}
#ifdef STREAM
    CAP->result=stream(CAP,(volatile Packet*)0x24040000u,0);
#else
    CAP->result=acquire(CAP);
#endif
    __asm volatile("dsb");
    fault();
}
__attribute__((section(".vectors"),used))
const uintptr_t vectors[16]={0x20020000,(uintptr_t)reset,[2 ... 15]=(uintptr_t)fault};
