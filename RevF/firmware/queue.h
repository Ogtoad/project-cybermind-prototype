// Fixed FIFO, one producer. Retain packet order through short USB stalls.
static uint8_t fifo[128][sizeof(Packet)];
static unsigned head,tail;
template<class Port> static int enqueue(volatile Packet *src,Port &port){
    if(head-tail==128)return 0;
    auto b=reinterpret_cast<volatile uint8_t*>(src);
    for(unsigned i=0;i<sizeof(Packet);i++)fifo[head&127][i]=b[i];
    ++head;
    for(unsigned i=0;i<2 && tail!=head && port.availableForWrite()>=(int)sizeof(Packet);i++){
        if(port.write(fifo[tail&127],sizeof(Packet))!=sizeof(Packet))return 0;
        ++tail;
    }
    return 1;
}
