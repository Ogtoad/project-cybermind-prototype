# AFE32 · Rev F0 | USB acquisition and board review

**Laboratory simulator only. Never connect this prototype to a person.** The USB isolation design uses external equipment. It does not establish patient protection. The hardware has not been built or measured. Hold fabrication until the layout, mechanical fit, protection and timing reviews are complete.

Open afe32-bench-revF.kicad_pro in KiCad 10 with its six sheets and local symbol library. AFE32-RevF.pdf shows the circuits. AFE32-RevF-routing.png shows the routing, with clocks highlighted in amber and planes hidden. The primary controller is an external Teensy 4.1. The STM32 firmware remains available for comparison with Rev E.

## Board changes

The six-layer board is 164 × 132 mm. From front to back the stack is signal and components, ground, signal, analog 5 V, ground, signal. Four 2.7 mm unplated mounting holes sit 4 mm from the adjacent edges. Check M2.5 hardware against connector and cable clearances. There is no enclosure model. The two ground planes share 20 additional return vias near clock transitions. Review the actual return paths with the chosen stackup.

Signal tracks are 0.16 mm with 0.20 mm minimum clearance and 0.55/0.30 mm vias. About 41 of 48 mm of routed 7 V segments and 84 of 273 mm of 3.3 V segments were widened to 0.20–0.50 mm. The numbers sum segment lengths including branches. Inspect remaining narrow sections, solid plane connections, supply drops, stubs, bypass placement and analog symmetry. The underlying Rev E routing was automated.

CAM-review contains six copper plots, both masks, front paste and silk, outline, job metadata and separate plated and unplated drill files. The 716 plated holes comprise 622 vias and 94 connector holes. Confirm copper thickness, solder mask, drill tolerances, tenting, panel clearances, part rotations, polarity and pad shapes in an independent CAM viewer with the fabricator. Most silkscreen references are hidden. Use placement.csv and the board editor. The ERC and DRC reports list ignored checks. Plot end markers and drill counts are sanity checks only.

## Analog tradeoff

Each leg has 1 kΩ before a BAV199 clamp junction, then 1 kΩ to the ADC. Pins 1 and 2 go to ground and A5V. Pin 3 is the junction. A 10 nF C0G capacitor bridges each differential pair. Rev E had 2.2 kΩ before the clamp and 4.7 nF across the pair. The new population assumes a low-impedance simulator.

| Calculated quantity | Rev E | Rev F |
|---|---:|---:|
| Series resistance across pair | 6.4 kΩ | 4 kΩ |
| Flat 0–1.5 kHz resistor noise at 300 K | 0.399 µV RMS | 0.315 µV RMS |
| RC corner at zero source impedance | 5.29 kHz | 3.98 kHz |
| Combined gain at 1.5 kHz, ideal source | −1.86 dB | −2.10 dB |
| Combined gain at 1.5 kHz, 5 kΩ per leg | −3.37 dB | −5.90 dB |

The resistor noise reduction is about 21%. TI lists 0.80 µV RMS typical ADC noise at gain 24 and 8 kS/s with a 2,096 Hz bandwidth. These figures cover different bandwidths. A comparable improvement in total noise cannot be inferred. For matched source resistance Rs per leg, the F corner is 1 / [2π × (4000 Ω + 2Rs) × 10 nF]. filter.py combines this with ideal sinc³ decimation at 1.024 MHz modulation frequency. filter.csv includes flat and integrated in-band resistor noise. plot.py reproduces the figure with NumPy and Matplotlib. The model omits alias folding, source noise, reactive loads, tolerance, leakage and converter noise.

At a fixed voltage across the outer resistor the potential clamp current increases by 2.2×. The A5V rail can rise under injection. The diode drop can exceed allowable pin overvoltage. There is no verified fault rating, surge rating or ESD rating for this circuit. Do not drive an unpowered input. Before external testing, bound source energy, review ADC pin limits, reverse leakage and rail absorption. Keep Rev E values available for a fixture comparison. Measure the actual source impedance before selecting a production population.

Y1 drives all four U7 inputs. The SN74LVC125A enables are tied low. Each output has a 33 Ω series resistor, feeding CLK1–4 with CLKSEL low. The nominal 2.048 MHz conversion clock is independent of the host SPI clocks. Probe for duty cycle, amplitude, reflections, relative skew and START setup at each converter. Tune the series values after measurement. Confirm the ASEM1 land pattern against the ASE library footprint. Clock routes include pull resistors and vias and are not length tuned.

## Bench interfaces

| Port | Assignment | Design intent |
|---|---|---|
| J1–J4 | Eight differential inputs each, local k on 2k−1 (+) and 2k (−), pins 17 and 18 ground | Simulator only. Global channel = 8 × (connector number − 1) + k |
| J5 | 3.3 V logic, common ground, separate controller supply | See usb-map.csv for Teensy 4.1. Confirm fitted headers, jumpers and continuity before power |
| J6 | Keyed JST XH 2.50 mm. Pin 1 +7 V regulated DC, pin 2 ground | **Rev C cable incompatible.** No reverse or overvoltage protection. Current-limited source only |
| STM32 fallback only | PD1 on CN11 pin 55 to external 3.3 V UART receiver RX, plus common ground | 12 Mbaud, 8N1. Leave adapter TX and supply disconnected. J7 was removed |

Channels 1–16 represent spinal, 17–24 scalp, 25–30 muscle and 31–32 cardiac test waveforms. The allocation is provisional. No inference of neural origin follows from the channel names.

## Supply design and parts

U5 and U6 are fixed-output LT1763 SO-8 devices. Tie SHDN to input and SENSE to the local output. Each 10 nF bypass capacitor connects between BYP and OUT. Each regulator has nominal 22 µF ceramic input and output capacitance. Check effective capacitance versus DC bias, tolerance, temperature and aging, especially at 7 V. Check output stability with distributed loads and startup surge. Keep supply and bypass loops short with a continuous return plane. Provide copper around the ground pins. Validate analog noise with the final clock and digital activity.

| Rail | Typical ADC load × 4 | Estimated regulator dissipation at this load | Proposed bench load step |
|---|---:|---:|---:|
| 5 V | 28.56 mA | 57.1 mW | 5–60 mA |
| 3.3 V | 4 mA | 14.8 mW | 2–30 mA |

The 3.3 V estimate covers only the converters. Add oscillator and driver currents, including line charging, before sizing the rail. Estimates use TI §7.5 normal-mode currents and (7 − Vout) × I. They exclude regulator ground current, switching activity, pull resistors and startup. Load steps are exploratory. Verify temperatures, current, settling and overshoot under actual conditions. No worst-case thermal or noise qualification is implied.

bom.csv groups 366 placements into 18 candidate MPNs. All have footprints. The four VCAP1 capacitors are polarized KEMET D 100 µF, positive pad 1 toward VCAP1. Check leakage, ESR, startup voltage and package polarity. All digital pull resistors are 12 kΩ ±1% to allow tolerance above 10 kΩ. Check combined parallel loading on shared controls. Stock, approved alternates and land patterns still need review before ordering. See external.csv for the primary USB setup.

## USB isolation and native acquisition

Use a single controller on J5. The USB build uses usb-map.csv. The separate STM32 option uses host-map.csv. Do not interchange harnesses. Both require 3.3 V logic and a common ground with the analog board. Neither receives power on J5. external.csv lists the off-board items.

Connect the computer to the upstream port of an EVAL-ADuM4166EBZ. Connect its downstream port to the Teensy device USB connector. The isolator needs a separately powered downstream side. Follow the evaluation board manual for power, current capability, clock and jumper settings. Confirm downstream VBUS under load before attaching the controller. Do not also feed Teensy VIN while VUSB and VIN are linked. The AFE uses its own current-limited 7 V supply. Power and measurement equipment, cable shields, grounded supplies and a second debugger can bypass the intended boundary. Review every return path, including the simulator, with power off. Never remove protective earth. Use independently powered downstream equipment. No isolation test or compliance assessment has been performed.

The Teensy board handles high-speed USB natively. No USB differential traces run across the AFE board. Use a short J5 harness, all ground returns, and verify pin 13 clock loading from the onboard LED. The firmware requests SPI mode 1 at 500 kHz for configuration and 15 MHz for reads. It polls four DRDY inputs and reads U1, U3, U2 and U4 sequentially, storing them in numerical order. Shared START and the common conversion clock establish the intended timing. At the requested rate, 864 bits take 57.6 µs plus four 3 µs holds, software overhead and SPI gaps. The actual divider and timing need measurement. A 125 µs frame has 75,000 core cycles at 600 MHz. The read and CRC cutoff is 67,500 cycles. Queue submission occurs afterwards.

| Image | Input | First test |
|---|---|---|
| usb0.hex | Internal short | Measure ADC baseline with all channels active |
| usb1.hex | Internal test | Check polarity, amplitude, frequency and alignment |
| usb2.hex | Differential simulator | Sweep calibrated signals and source impedance |

Use a standard non-locked Teensy 4.1 reserved for testing. Back up existing work before programming. Load the selected HEX with Teensy Loader. Reset for each run. The firmware waits for the host to open CDC with DTR asserted. Verify 480 Mbit/s enumeration with the host USB tree. A non-high-speed link stops acquisition. Close serial monitors before capture.

From firmware/ after resetting into usb0.hex on a Linux host, substitute the actual device path.

    python3 -m pip install -r requirements.txt
    python3 record_usb.py /dev/ttyACM0 run.bin --seconds 60 --mode 0
    python3 receive.py run.bin
    python3 receive.py --csv run.bin > run.csv

The recorder takes a whole number of nominal frames and validates the file after closing the port. It preserves partial files on failure. The CDC line setting of 115200 does not limit USB throughput. Each 124-byte packet holds ASCII F320, F321 or F322, then little-endian uint32 sequence and 600 MHz detection timestamp, then four 27-byte ADC records with three status bytes and eight big-endian signed 24-bit values each, then little-endian CRC-32 over the first 120 bytes. One second requires 992,000 bytes. Ticks wrap every 7.16 seconds. Use unsigned differences. Sequence wraps after about 6.21 days. CSV omits status bytes. Preserve raw files.

The FIFO holds 128 packets, nominally 16 ms. It attempts two writes per acquisition to recover from short stalls. USB library calls and SPI reads may still block. A sequence gap, bad status, CRC error or timing excursion invalidates a continuous run. The firmware lowers START on detected faults. Pin 16 pulses the result code repeatedly with a long pause between groups. Codes 4–9 denote ID, register, DRDY, interval, status and deadline failures. Code 10 means USB startup failed. Code 11 covers disconnect, write error or full queue, including the expected DTR drop after recording. There is no guaranteed drain on stop. A blocked driver can prevent fault reporting.

## Release tests

1. Inspect bare power circuitry first. With converters absent, verify J6 polarity and rail-to-ground resistance. Test both rails unloaded and with dummy loads. Scope startup and shutdown. Investigate rail interaction and any current limiting before fitting converters.
2. With the ADCs fitted, keep controller pins high impedance until both rails are valid. Prevent clock or logic back-powering through unpowered pins. Confirm 4.75–5.25 V analog and nominal 3.3 V logic at the chips, common ground, correct clock amplitude and stable 2.048 MHz. Check all VCAP1 nodes exceed 1.1 V before the post-startup reset. The firmware waits one second after leaving power-down and cannot measure these voltages. Stop if hardware timing does not satisfy TI Figure 76.
3. Check all four clocks, START setup, data-ready skew and SPI timing at the packages. Probe CS handover and the shared MISO lines. Reject clipping or ringing beyond device limits. Verify the reference, gain and common-mode range before any simulator input.
4. Record usb0 and usb1 with logic traces. Require 4,800,000 consecutive frames and 595,200,000 bytes over a nominal ten-minute test for each mode. Verify actual elapsed time externally. Repeat with usb2 only after fixture review. Compare internal short with a balanced external short at valid common mode. Check noise spectra, gain, phase, channel bleed and alias rejection. Exercise stalls and power cycling. No physical test results are included.

## STM32 fallback

The following burst and UART instructions apply only to the separate NUCLEO-H743ZI2 and its Rev E harness. They bypass the native USB path. Review grounding separately.

### Burst firmware and common settings

The firmware directory contains six Cortex-M7 ELF builds and source. These are experimental images for the STM32H743ZI on MB1364 with internal LDO, normal reset boot and a separate debugger. They have not run on a physical board. Do not overwrite another project. Use a dedicated test board and preserve its previous flash contents. Boot from reset after programming. The code assumes the HSI reset clock, 64 MHz core, PLL1Q 128 MHz, SPI mode 1 at 500 kHz for configuration and 8 MHz for data. Check those assumptions with instruments. Only the stream builds enable UART DMA. Caches and interrupts stay off.

| Image | MUX | Purpose |
|---|---|---|
| mode0.elf | Internal short | Baseline |
| mode1.elf | Internal test | Converter test |
| mode2.elf | Normal differential | External bench simulator |

SPI1 reads U1 then U2. SPI3 concurrently reads U3 then U4. At 8 kS/s there are 125 µs per frame. Two 216-bit transfers require 54 µs wire time per bus. Code allows 3 µs before CS rises and 2 µs after each deselection. The remaining time includes setup and polling overhead. The 112.5 µs software limit leaves a nominal 12.5 µs guard. Actual completion time is unverified. A gap aborts the burst. No frame interpolation occurs.

In burst mode, after a complete run the CPU spins. Read the capture over SWD. The 32-byte little-endian header contains magic A32D, mode, count, result, nominal CPU Hz, nominal sample rate, packed device IDs and peak read cycles. Result at 0x2400000C is 0 for pending, 1 for success, 2 clock, 3 SPI, 4 ID, 5 register readback, 6 DRDY timeout, 7 sample interval, 8 status prefix, 9 late read. Confirm a fresh reset and completion before trusting RAM. A fault can leave stale RAM. With GDB already connected and halted, use

    x/8wx 0x24000000
    dump binary memory burst.bin 0x24000000 0x2403a020

Then run from firmware/

    python3 decode.py burst.bin > burst.csv

Each of 2,048 records contains a little-endian sequence and cycle timestamp followed by four groups of 3 status bytes and eight big-endian signed 24-bit samples. The decoder rejects partial or malformed captures. CSV contains raw ADC counts. Approximate µV = counts × 4,500,000 / (24 × 8,388,607). Use calibrated reference and gain for measurement.

### Continuous UART acquisition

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

## Reproduction and limits

From the project directory with KiCad 10.0.8 and Python 3

    kicad-cli sch erc -o erc.rpt afe32-bench-revF.kicad_sch
    kicad-cli sch export netlist --format kicadxml -o nets.xml afe32-bench-revF.kicad_sch
    kicad-cli pcb drc --refill-zones --schematic-parity -o drc.rpt afe32-bench-revF.kicad_pcb
    python3 verify.py
    python3 parts.py
    cd firmware
    sh build.sh
    T4=/path/to/teensy-packages bash build-usb.sh
    sh test.sh
    cd ..
    python3 audit.py

The STM32 build requires Zig 0.13.0 on PATH. For USB use Linux x86-64, PJRC 1.61.0 and its GCC 11.3.1 package. firmware/toolchain.txt records both archive URLs and SHA-256 digests. Verify and extract both archives under T4 so it contains avr and tools. The SPI source and notices are under third-party. Tests require GCC, G++ and Python. test_usb.cpp compiles the USB application against mock GPIO, SPI, timing and CDC implementations. It covers 100,000 packets per mode and tests stalls, rollover, overflow, link speed and sequence integrity. Tests do not time the real core or check physical enumeration. verify.py expands the inherited Rev B wiring table, adds the input networks, four clock branches, host and power pin expectations and compares every pin to the new netlist. It does not prove analog operation. ERC defaults and ignored checks appear in erc.rpt. Firmware tests substitute a software device model for board.c, exercising acquisition logic, error handling and decoder behavior. They do not execute the peripheral driver or establish actual sampling speed.

## Primary references

- [TI ADS1299 SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • pin functions, supply currents, SPI, register map, Figures 76–77.
- [Analog Devices LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) • S8 fixed pinout, sense, bypass and stability.
- [ST UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf) • MB1364 connectors.
- [ST RM0433](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and [ST H743 definitions](https://github.com/STMicroelectronics/cmsis-device-h7/blob/master/Include/stm32h743xx.h) • startup, clocks, GPIO and SPI.

- [Nexperia BAV199](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf) • series diode pinning, reverse leakage and capacitance.
- [TI SN74LVC125A](https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf) • output enables, package and switching characteristics.
- [Abracon ASEM1 candidate listing](https://www.digikey.com/en/products/detail/abracon-llc/ASEM1-2-048MHZ-E/29263837) • check the exact ordered option and recommended pads before assembly.
- [ST H743 data sheet](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) • PD1 AF8. [ST HAL definitions](https://github.com/STMicroelectronics/stm32h7xx-hal-driver/tree/master/Inc) • UART4 clock selection and DMA request mapping.

- [PJRC Teensy 4.1](https://www.pjrc.com/store/teensy41.html) • USB speed, power and pinout.
- [Analog Devices EVAL-ADuM4166](https://www.analog.com/en/resources/evaluation-hardware-and-software/evaluation-boards-kits/eval-adum4166.html) • high-speed evaluation setup and downstream power.
