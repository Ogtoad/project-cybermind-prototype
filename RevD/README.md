# AFE32 • Rev D0 • December 17, 2026

**Bench simulator only. Never connect this board to a person.** The inputs have no external protection, antialias network or patient isolation. The debugger, computer, supplies and signal source can share conductive paths. No hardware has been built or measured. This release covers circuit design and short capture firmware. It excludes PCB routing, Gerbers and continuous streaming.

Open afe32-bench-revD.kicad_pro in KiCad 10 and keep all sheets, sym-lib-table and Axle.kicad_sym together. The schematic PDF shows the overview, supply sheet and four converter sheets. The controller and conversion clock are external. FreeEEG32 remains a reference only.

## Changes and interfaces

| Port | Assignment | Design intent |
|---|---|---|
| J1–J4 | Eight differential inputs each, local k on 2k−1 (+) and 2k (−), pins 17 and 18 ground | Simulator only. Global channel = 8 × (connector number − 1) + k |
| J5 | 3.3 V logic, common ground, separate controller supply | See host-map.csv for MB1364 / NUCLEO-H743ZI2. Confirm fitted headers, jumpers and continuity before power |
| J6 | Keyed JST XH 2.50 mm. Pin 1 +7 V regulated DC, pin 2 ground | **Rev C cable incompatible.** No reverse or overvoltage protection. Current-limited source only |
| J7 | Pin 1 external 2.048 MHz 3.3 V CMOS clock, pin 2 ground | Verify at all four packages. Do not feed 7 V to this port |

Channels 1–16 represent spinal, 17–24 scalp, 25–30 muscle and 31–32 cardiac test waveforms. The allocation is provisional. No inference of neural origin follows from the channel names.

## Supply design and parts

U5 and U6 are fixed-output LT1763 SO-8 devices. Tie SHDN to input and SENSE to the local output. Each 10 nF bypass capacitor connects between BYP and OUT. Each regulator has nominal 22 µF ceramic input and output capacitance. Check effective capacitance versus DC bias, tolerance, temperature and aging, especially at 7 V. Check output stability with distributed loads and startup surge. Keep supply and bypass loops short with a continuous return plane. Provide copper around the ground pins. Validate analog noise with the final clock and digital activity.

| Rail | Typical ADC load × 4 | Estimated regulator dissipation at this load | Proposed bench load step |
|---|---:|---:|---:|
| 5 V | 28.56 mA | 57.1 mW | 5–60 mA |
| 3.3 V | 4 mA | 14.8 mW | 2–30 mA |

Estimates use TI §7.5 normal-mode currents and (7 − Vout) × I. They exclude regulator ground current, switching activity, pull resistors and startup. Load steps are exploratory. Verify temperatures, current, settling and overshoot under actual conditions. No worst-case thermal or noise qualification is implied.

bom.csv groups 135 placements into 13 candidate MPNs. All have footprints. The four VCAP1 capacitors are polarized KEMET D 100 µF, positive pad 1 toward VCAP1. Check leakage, ESR, startup voltage and package polarity. All default resistors are 12 kΩ ±1% to allow tolerance above 10 kΩ. Check combined parallel loading on shared controls. Stock, approved alternates and land patterns still need review before ordering. Additional equipment includes the Nucleo, debugger, mating cables, clock source, lab supply, oscilloscope, logic analyzer and isolated laboratory signal simulator.

## Bench sequence

1. Inspect bare power circuitry first. With converters absent, verify J6 polarity and rail-to-ground resistance. Test both rails unloaded and with dummy loads. Scope startup and shutdown. Investigate rail interaction and any current limiting before fitting converters.
2. With the ADCs fitted, keep controller pins high impedance until both rails are valid. Prevent clock or logic back-powering through unpowered pins. Confirm 4.75–5.25 V analog and nominal 3.3 V logic at the chips, common ground, correct clock amplitude and stable 2.048 MHz. Check all VCAP1 nodes exceed 1.1 V before the post-startup reset. The firmware waits one second after leaving power-down and cannot measure these voltages. Stop if hardware timing does not satisfy TI Figure 76.
3. Start with mode0 and observe individual CS, SPI clocks, data-ready and START. Require eight discarded frames followed by 2,048 valid frames. Check for aligned converter edges, correct bit order and four independent 27-byte records. The software polls for simultaneous low levels and cannot measure individual edge skew. Measure skew externally.
4. Use mode1 to inspect internal calibration levels. At about 1.95 Hz a 256 ms burst may miss a transition. Use a longer instrument capture to verify frequency. Mode2 is reserved for a qualified fixture driving every input within TI common-mode and differential limits. At gain 24 with 4.5 V reference the ideal differential range is ±187.5 mV. Do not treat this as the allowable common-mode range. Follow TI §10.1.1 for unused inputs.
5. Before layout release, address protection, source impedance, filter design, rail sequencing, clock integrity, thermal limits and physical review. Before scientific use, characterize noise spectra, gain, clipping, channel leakage and timing against calibrated stimuli. Long-duration data integrity needs a future streaming implementation.

## Firmware and data

The firmware directory contains three Cortex-M7 ELF builds and source. These are experimental images for the STM32H743ZI on MB1364 with internal LDO, normal reset boot and a separate debugger. They have not run on a physical board. Do not overwrite another project. Use a dedicated test board and preserve its previous flash contents. Boot from reset after programming. The code assumes the HSI reset clock, 64 MHz core, PLL1Q 128 MHz, SPI mode 1 at 500 kHz for configuration and 8 MHz for data. Check those assumptions with instruments. No interrupt handlers for external devices, RTOS, DMA, Ethernet or USB stack are installed.

| Image | MUX | Purpose |
|---|---|---|
| mode0.elf | Internal short | Baseline |
| mode1.elf | Internal test | Converter test |
| mode2.elf | Normal differential | External bench simulator |

SPI1 reads U1 then U2. SPI3 concurrently reads U3 then U4. At 8 kS/s there are 125 µs per frame. Two 216-bit transfers require 54 µs wire time per bus. Code allows 3 µs before CS rises and 2 µs after each deselection. The remaining time includes setup and polling overhead. The 112.5 µs software limit leaves a nominal 12.5 µs guard. Actual completion time is unverified. A gap aborts the burst. No frame interpolation occurs.

After a complete run the CPU spins. Read the capture over SWD. The 32-byte little-endian header contains magic A32D, mode, count, result, nominal CPU Hz, nominal sample rate, packed device IDs and peak read cycles. Result at 0x2400000C is 0 for pending, 1 for success, 2 clock, 3 SPI, 4 ID, 5 register readback, 6 DRDY timeout, 7 sample interval, 8 status prefix, 9 late read. Confirm a fresh reset and completion before trusting RAM. A fault can leave stale RAM. With GDB already connected and halted, use

    x/8wx 0x24000000
    dump binary memory burst.bin 0x24000000 0x2403a020

Then run from firmware/

    python3 decode.py burst.bin > burst.csv

Each of 2,048 records contains a little-endian sequence and cycle timestamp followed by four groups of 3 status bytes and eight big-endian signed 24-bit samples. The decoder rejects partial or malformed captures. CSV contains raw ADC counts. Approximate µV = counts × 4,500,000 / (24 × 8,388,607). Use calibrated reference and gain for measurement.

## Reproduction and limits

From the project directory with KiCad 10.0.8 and Python 3

    kicad-cli sch erc -o erc.rpt afe32-bench-revD.kicad_sch
    kicad-cli sch export netlist --format kicadxml -o nets.xml afe32-bench-revD.kicad_sch
    python3 verify.py
    python3 parts.py
    cd firmware
    sh build.sh
    sh test.sh

Build requires Zig 0.13.0 on PATH. Tests require GCC and Python. verify.py expands the inherited Rev B wiring table, adds host and power pin expectations and compares every pin to the new netlist. It does not prove analog operation. ERC defaults and ignored checks appear in erc.rpt. Firmware tests substitute a software device model for board.c, exercising acquisition logic, error handling and decoder behavior. They do not execute the peripheral driver or establish actual sampling speed.

## Primary references

- [TI ADS1299 SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • pin functions, supply currents, SPI, register map, Figures 76–77.
- [Analog Devices LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) • S8 fixed pinout, sense, bypass and stability.
- [ST UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf) • MB1364 connectors.
- [ST RM0433](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and [ST H743 definitions](https://github.com/STMicroelectronics/cmsis-device-h7/blob/master/Include/stm32h743xx.h) • startup, clocks, GPIO and SPI.
