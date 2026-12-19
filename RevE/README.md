# AFE32 · Rev E0 | Layout and acquisition review

**Simulator only. Never connect this prototype to a person.** All grounds are common. There is no patient isolation or validated fault protection. No hardware was built or measured. The CAM files are engineering previews. Hold fabrication until the layout, mechanical fit, power, protection and timing reviews below are complete.

Open afe32-bench-revE.kicad_pro in KiCad 10. Keep the six schematic files, sym-lib-table and Axle.kicad_sym together. The schematic PDF and AFE32-routing.png give a quick overview. The controller remains a separate NUCLEO-H743ZI2. FreeEEG32 remains a reference only.

## Board review

The 164 × 132 mm board carries four ADS1299s. J1 and J3 face left, J2 and J4 face right. J5 is at the top and J6 at the bottom. The routing graphic highlights clock nets in amber, omits planes and exaggerates clock width for readability. Use the PCB as the editable source of truth.

| Layer | Use |
|---|---|
| F.Cu | Components, input runs, power and signals |
| In1.Cu | Ground |
| In2.Cu | Signal routing |
| In3.Cu | Analog 5 V plane |
| In4.Cu | Ground |
| B.Cu | Signal routing |

Tracks are 0.16 mm, through vias 0.55/0.30 mm, minimum clearance 0.20 mm. Ground and analog power zones use solid connections. The 7 V and 3.3 V feeds also use 0.16 mm tracks. Check voltage drop, copper weight, startup, thermal relief, local bypass paths and uninterrupted returns at layer transitions. Inspect automatically routed stubs, overlaps on the same net, clock coupling and analog symmetry. Review the via fields for narrow plane necks. No enclosure, mounting holes, impedance specification or fab stackup is fixed. Confirm connector orientation, polarized parts, pin 1, footprints and assembly rotations. Most reference labels are hidden on silk. Use placement.csv with the board editor.

CAM-review holds six copper plots, both masks, front paste and silk, outline, job metadata and Excellon drill data. Check plotted layers in a separate CAM viewer and obtain fabricator DFM review. ERC and DRC reports include ignored checks. Neither verifies signal integrity or safety.

## Input and clock decisions

Each simulator leg runs through 2.2 kΩ to a BAV199 junction and then 1 kΩ to its ADC input. Diode pins 1 and 2 go to ground and A5V respectively. Pin 3 is the junction. One 4.7 nF C0G capacitor bridges each pair after both resistors. This limits current and provides differential RF filtering. Diode forward voltage may exceed the ADC rail margin. The supply may rise under injection and an unpowered board can backfeed. There is no specified safe overload or ESD rating for this circuit. Do not drive unpowered inputs. Establish source and fault limits, leakage versus temperature and allowable ADC injection from device limits before fixture testing.

With equal source resistance Rs per leg, fc = 1 / [2π × (6400 Ω + 2Rs) × 4.7 nF]. For Rs = 0 the corner is 5.29 kHz, with −0.34 dB at 1.5 kHz and −1.96 dB at 4 kHz. At 5 kΩ per leg the corner drops to 2.06 kHz. The four series resistors alone contribute about 0.40 µV RMS over a flat 1.5 kHz bandwidth at 300 K. This matters for small signals. Run python3 filter.py to regenerate filter.csv. The model omits the converter decimation response, tolerances, source reactance, parasitics and diode leakage. Band-limit the fixture and measure the full chain with a swept tone. The RC alone provides little rejection near Nyquist.

Y1 drives all four U7 inputs. The SN74LVC125A enables are tied low. Each output has a 33 Ω series resistor, feeding CLK1–4 with CLKSEL low. The nominal 2.048 MHz conversion clock is independent of the host SPI clocks. Probe for duty cycle, amplitude, reflections, relative skew and START setup at each converter. Tune the series values after measurement. Confirm the ASEM1 land pattern against the ASE library footprint. Clock routes include pull resistors and vias and are not length tuned.

## Bench interfaces

| Port | Assignment | Design intent |
|---|---|---|
| J1–J4 | Eight differential inputs each, local k on 2k−1 (+) and 2k (−), pins 17 and 18 ground | Simulator only. Global channel = 8 × (connector number − 1) + k |
| J5 | 3.3 V logic, common ground, separate controller supply | See host-map.csv for MB1364 / NUCLEO-H743ZI2. Confirm fitted headers, jumpers and continuity before power |
| J6 | Keyed JST XH 2.50 mm. Pin 1 +7 V regulated DC, pin 2 ground | **Rev C cable incompatible.** No reverse or overvoltage protection. Current-limited source only |
| Host output | PD1 on CN11 pin 55 to external 3.3 V UART receiver RX, plus common ground | 12 Mbaud, 8N1. Leave adapter TX and supply disconnected. J7 was removed |

Channels 1–16 represent spinal, 17–24 scalp, 25–30 muscle and 31–32 cardiac test waveforms. The allocation is provisional. No inference of neural origin follows from the channel names.

## Supply design and parts

U5 and U6 are fixed-output LT1763 SO-8 devices. Tie SHDN to input and SENSE to the local output. Each 10 nF bypass capacitor connects between BYP and OUT. Each regulator has nominal 22 µF ceramic input and output capacitance. Check effective capacitance versus DC bias, tolerance, temperature and aging, especially at 7 V. Check output stability with distributed loads and startup surge. Keep supply and bypass loops short with a continuous return plane. Provide copper around the ground pins. Validate analog noise with the final clock and digital activity.

| Rail | Typical ADC load × 4 | Estimated regulator dissipation at this load | Proposed bench load step |
|---|---:|---:|---:|
| 5 V | 28.56 mA | 57.1 mW | 5–60 mA |
| 3.3 V | 4 mA | 14.8 mW | 2–30 mA |

The 3.3 V estimate covers only the converters. Add oscillator and driver currents, including line charging, before sizing the rail. Estimates use TI §7.5 normal-mode currents and (7 − Vout) × I. They exclude regulator ground current, switching activity, pull resistors and startup. Load steps are exploratory. Verify temperatures, current, settling and overshoot under actual conditions. No worst-case thermal or noise qualification is implied.

bom.csv groups 366 placements into 19 candidate MPNs. All have footprints. The four VCAP1 capacitors are polarized KEMET D 100 µF, positive pad 1 toward VCAP1. Check leakage, ESR, startup voltage and package polarity. All default resistors are 12 kΩ ±1% to allow tolerance above 10 kΩ. Check combined parallel loading on shared controls. Stock, approved alternates and land patterns still need review before ordering. Additional equipment includes the Nucleo, debugger, mating cables, 12 Mbaud receiver, lab supply, oscilloscope, logic analyzer and isolated laboratory signal simulator.

## Bench sequence

1. Inspect bare power circuitry first. With converters absent, verify J6 polarity and rail-to-ground resistance. Test both rails unloaded and with dummy loads. Scope startup and shutdown. Investigate rail interaction and any current limiting before fitting converters.
2. With the ADCs fitted, keep controller pins high impedance until both rails are valid. Prevent clock or logic back-powering through unpowered pins. Confirm 4.75–5.25 V analog and nominal 3.3 V logic at the chips, common ground, correct clock amplitude and stable 2.048 MHz. Check all VCAP1 nodes exceed 1.1 V before the post-startup reset. The firmware waits one second after leaving power-down and cannot measure these voltages. Stop if hardware timing does not satisfy TI Figure 76.
3. Start with mode0 and observe individual CS, SPI clocks, data-ready and START. Require eight discarded frames followed by 2,048 valid frames. Check for aligned converter edges, correct bit order and four independent 27-byte records. The software polls for simultaneous low levels and cannot measure individual edge skew. Measure skew externally.
4. Use mode1 to inspect internal calibration levels. At about 1.95 Hz a 256 ms burst may miss a transition. Use a longer instrument capture to verify frequency. Mode2 is reserved for a qualified fixture driving every input within TI common-mode and differential limits. At gain 24 with 4.5 V reference the ideal differential range is ±187.5 mV. Do not treat this as the allowable common-mode range. Follow TI §10.1.1 for unused inputs.
5. Run stream0 first. Check actual baud and clock rate, all four DRDY edges, bus contention and DMA completion with a scope or logic analyzer. Record at least ten minutes (about 595 MB). Require no interior CRC, status, sequence or interval faults and no firmware stop. Compare sender count and packet span over a common interval. Repeat with the test signal and fixture. Measure channel bleed, input impedance, noise spectrum, gain, common-mode rejection, clipping, temperature and alias response before interpreting signals.

## Burst firmware and common settings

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

## Reproduction and limits

From the project directory with KiCad 10.0.8 and Python 3

    kicad-cli sch erc -o erc.rpt afe32-bench-revE.kicad_sch
    kicad-cli sch export netlist --format kicadxml -o nets.xml afe32-bench-revE.kicad_sch
    kicad-cli pcb drc --refill-zones --schematic-parity -o drc.rpt afe32-bench-revE.kicad_pcb
    python3 verify.py
    python3 parts.py
    cd firmware
    sh build.sh
    sh test.sh

Build requires Zig 0.13.0 on PATH. Tests require GCC and Python. verify.py expands the inherited Rev B wiring table, adds the input networks, four clock branches, host and power pin expectations and compares every pin to the new netlist. It does not prove analog operation. ERC defaults and ignored checks appear in erc.rpt. Firmware tests substitute a software device model for board.c, exercising acquisition logic, error handling and decoder behavior. They do not execute the peripheral driver or establish actual sampling speed.

## Primary references

- [TI ADS1299 SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • pin functions, supply currents, SPI, register map, Figures 76–77.
- [Analog Devices LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) • S8 fixed pinout, sense, bypass and stability.
- [ST UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf) • MB1364 connectors.
- [ST RM0433](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and [ST H743 definitions](https://github.com/STMicroelectronics/cmsis-device-h7/blob/master/Include/stm32h743xx.h) • startup, clocks, GPIO and SPI.

- [Nexperia BAV199](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf) • series diode pinning, reverse leakage and capacitance.
- [TI SN74LVC125A](https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf) • output enables, package and switching characteristics.
- [Abracon ASEM1 candidate listing](https://www.digikey.com/en/products/detail/abracon-llc/ASEM1-2-048MHZ-E/29263837) • check the exact ordered option and recommended pads before assembly.
- [ST H743 data sheet](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) • PD1 AF8. [ST HAL definitions](https://github.com/STMicroelectronics/stm32h7xx-hal-driver/tree/master/Inc) • UART4 clock selection and DMA request mapping.
