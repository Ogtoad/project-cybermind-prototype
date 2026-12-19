# Rev K • Synchronous acquisition for AFE48 J2

**Bench prototype for an electronic phantom only.** Follow [J2 release checks](../RevJ2/README.md) before powering any assembly. No connection to humans or animals. No validated fault containment. The host confirmation is manual and cannot detect unsafe power conditions.

## K1 • Controller and clock

Teensy 4.1 at 600 MHz, shared 2.048 MHz conversion clock, six ADS1299 devices. GPIO30 RUN controls the clock. The firmware holds control outputs low during idle, waits for high-speed USB CDC with DTR and an eight-byte arm request, deselects all converters, starts both SPI ports, releases PWDN and enables RUN. It waits one second before reset sequencing, checks device IDs and register readback, waits 500 ms for settling, primes DMA with selects high and starts conversion via GPIO2.

The fixed delays are hypotheses. Check VCAP1 on each converter against [TI ADS1299 power-up and timing requirements](https://www.ti.com/lit/ds/symlink/ads1299.pdf) before accepting the reset timing. J2 has no firmware-readable VCAP1 monitor. Validate startup, brownout, clock stop and USB loss externally. Keep logic from driving an unpowered receiver.

## K2 • Readout

| Wire banks | Physical devices | Channel roles |
|---|---|---|
| 1–4 | U1, U2, U3, U4 | 1–32 cervical |
| 5 | U8 | 33–40 auxiliary |
| 6 | U9 | 41–48 EEG |

Mode 1 SPI uses a 500 kHz configuration request and 15 MHz read request. Three DMA pairs run in order U1/U3, U2/U4, U9/U8 across SPI and SPI1. Each port transfers 648 bits per frame. Ideal wire time is 43.2 µs at 15 MHz plus three 3 µs holds, software, bus setup and USB overhead. The 8 kS/s period is 125 µs. Measure actual SCLK and chip-select timing. The 256-frame queue offers at most 32 ms of backlog at 8 kS/s. A blocked main loop can miss a conversion sooner.

The six falling DRDY interrupts record software observation times. The 2 µs spread and ±10% frame interval cutoffs are provisional. Interrupt latency can mimic converter skew. GPIO22 marks the read window. GPIO21, 23, 24 and 25 mark rising trigger, display, IMU IRQ and force-ready events respectively. Sensor values are outside this protocol. Repeated observed edges on one event input in one interval abort capture. Hardware may merge edges before the ISR.

## K3 • Build and run

From RevK on Linux x86-64 use Bash, Python 3.10+, g++ with C++17, GNU tar, zstd, curl and sha256sum. The native tests need no board. The cross-build uses [pinned PJRC downloads](firmware/toolchain.txt) and checks their hashes.

```sh
bash tests/run.sh
export T4="$PWD/.toolchain"
bash firmware/bootstrap.sh    # once, new absolute path
for hz in 2000 4000 8000; do RATE=$hz bash firmware/build.sh; done
python3 host/cybermind.py simulate example.cmk --rate 8000 --frames 8000
python3 host/cybermind.py replay example.cmk --csv example.csv
```

Images are build/afe48-RATE-MODE.hex. Mode 0 shorts inputs internally, 1 selects the internal test signal and 2 selects external phantom inputs. Gain is 24. Use Teensy Loader for the selected image. Begin with 2000-0 after hardware review. Only physical recording needs pyserial. Use a fresh output name each time.

```sh
python3 -m venv .venv
.venv/bin/pip install -r host/requirements.txt
.venv/bin/python host/cybermind.py record /dev/ttyACM0 run.cmk --seconds 10 --bench-ready
python3 host/cybermind.py replay run.cmk
python3 host/cybermind.py replay run.cmk --csv run.csv --speed 1
```

The host sends ARMK followed by a random little-endian uint32 session ID, then X after the requested sample count. USB buffering can extend the recording. A stop or fault latches the firmware until reset. Preserve rejected captures for diagnosis. Discard any partial CSV after an error. CSV stores signed raw counts and timestamps. Keep the binary for complete ADC status.

## K4 • CMK1 format

Each record has 228 bytes. Integers are unsigned little-endian unless marked. The 8 kS/s stream requires 1.824 MB/s or 6.5664 GB/hour before filesystem overhead.

| Byte range | Meaning |
|---|---|
| 0–7 | ASCII CMK1 then one byte each for version 1, mode, kind (0 data, 1 terminal), fault |
| 8–15 | Rate and session ID, 32 bits each |
| 16–31 | Zero-based frame index and earliest observed DRDY tick, 64 bits each. One tick is 1/600 MHz from START |
| 32–43 | Six 16-bit offsets from the earliest DRDY in cycles |
| 44–45 | Rising-edge mask and separately sampled levels, bit 0 trigger through bit 3 force |
| 46–207 | Six 27-byte banks in channel order. Each starts with three status bytes followed by eight big-endian signed 24-bit values |
| 208–223 | Four signed 32-bit cycle offsets relative to the frame tick, valid when masked |
| 224–227 | CRC-32 as in zlib over bytes 0–223 |

Terminal records carry the count and, on clean stop, last tick. Ignore their payload. Fault codes 0–11 are OK, ID, REG, EDGE, SKEW, INTERVAL, DMA, LATE, STATUS, OVERFLOW, LINK and EVENT. A disconnected device may never deliver its terminal record. The reader rejects missing or faulty termination, CRC failures, gaps and timing inconsistencies. CRC covers transport after assembly. It cannot detect every SPI bit error.

## K5 • Evidence and next experiment

[Results](verification.txt) cover nine native builds of the firmware against mock peripherals, 40,000 frames per configuration, counter wrap, bank order, signed limits, event timing, fault injection and fragmented host reads. Nine ARM builds also linked using Teensyduino 1.61 and Arm GCC 11.3.1. Mock timing cannot establish silicon behavior.

1. Review the seven J2 return paths above 3 mm. On an approved bench assembly scope power, RUN, RESET, START, all DRDYs and MARK. Confirm actual SCLK, final hold and the 6 µs DMA and 3 µs read deadline margins.
2. Run shorted and internal test modes for 10 minutes per rate. Require a clean stop, no gaps and expected polarity and amplitude on every bank. Log noise spectra, observed skew and maximum read duration. Inject USB loss and verify shutdown and rejection.
3. Drive one phantom channel at a time, then a common waveform. Check the map, crosstalk, gain and phase against a reference instrument. Correlate trigger and display offsets with an external logic capture. Keep 4 and 8 kS/s experimental pending these measurements.
