#include "usb.cpp"
volatile uint8_t usb_high_speed=1;
int main(){
 using namespace afe;
 assert(stream(&diag,slots,100000)==OK);
 assert(!pins[2] && head==tail && tail==100000);
 for(auto &r:regs)assert(r[5]==(MODE==0?97:MODE==1?101:96));
 usb_high_speed=0;
 assert(stream(&diag,slots,1)==TX_INIT_ERR);
 usb_high_speed=1;hold=1;
 assert(stream(&diag,slots,200)==TX_ERR && diag.count==128 && !pins[2]);
}
