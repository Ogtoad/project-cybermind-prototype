## Continuous acquisition

stream0.elf, stream1.elf and stream2.elf use the same respective modes as the burst images. The code discards eight conversions and alternates two 124-byte buffers at 0x24040000 in AXI SRAM. SPI remains polled. UART4 uses PLL2Q at 96 MHz, oversampling by eight, DMA1 stream 0 and DMAMUX request 64. One packet occupies about 103.3 µs at 12 Mbaud. The stream needs 992,000 bytes/s or 9.92 Mbit/s including framing. Verify the receiver and driver support this exact rate. The onboard debug serial port is not used.

| Offset | Bytes | Contents |
|---|---:|---|
| 0 | 4 | ASCII E320, E321 or E322 according to mode |
| 4 | 4 | Little-endian sequence starting at zero |
| 8 | 4 | Little-endian DWT cycle count at polling detection |
| 12 | 108 | U1, U2, U3, U4 records in burst byte order |
| 120 | 4 | Little-endian CRC-32 over bytes 0–119, compatible with zlib |

From firmware/ with a dedicated receiver and the correct device path, capture raw bytes first. Use a new output filename each run.

    python3 -m pip install -r requirements.txt
    python3 record.py /dev/ttyUSB0 run.bin --seconds 60
    python3 receive.py run.bin
    python3 receive.py --csv run.bin > run.csv

The raw file preserves status bytes. CSV contains mode, sequence, cycles and 32 signed counts. The decoder resynchronizes after corrupt bytes and exits nonzero for any anomaly, including partial packets at file boundaries. Arbitrary start and stop times can produce partial first and last packets. Investigate any interior loss. Both counters wrap modulo 2³². A clean file cannot reveal missing whole packets before or after its boundaries. No retransmission, flow control or host feedback is provided. A stalled receiver can lose data silently at the transmitter.

The streaming SWD header uses magic A32E, count of submitted packets modulo 2³² and the same result codes as burst, plus 10 for UART initialization failure and 11 for DMA busy or error. Result 0 can mean running or stalled. Confirm advancing count and live traffic. The peak covers reads and CRC up to submission. A busy DMA or detected acquisition error lowers START and halts. A CPU fault can halt without cleanup. Reset to restart. The nominal throughput calculation excludes firmware overhead and jitter. Measure peak and edge timing before relying on sustained operation.
