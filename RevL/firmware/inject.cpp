// Feed an array of 48 signed 32-bit test codes per epoch into the actual DMA calls.
#include <cstdint>
int32_t stimulus[48];
#include "main.cpp"
volatile uint8_t usb_high_speed=1;
int main(){
    setup();loop();
    assert(k::active);
    uint32_t t=k::last;
    while(size_t bytes=fread(stimulus,1,sizeof(stimulus),stdin)){
        assert(bytes==sizeof(stimulus));
        sim=(t+=k::period);
        if(k::indexK%RATE==0)irq[21]();
        if(k::indexK%RATE==RATE/100)irq[23]();
        for(int p:k::drdy)irq[p]();
        loop();
        assert(!k::locked);
    }
    assert(feof(stdin));
    Serial.stop=true;loop();
    assert(k::locked && k::terminal.error==0);
}
