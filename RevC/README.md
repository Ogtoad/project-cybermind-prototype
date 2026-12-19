# AFE32 • Rev C0 • 17 December 2026

**Bench simulator only. Never attach electrodes or a person.** The inputs go straight to the converters. There is no patient isolation or validated input protection. The PC, controller and supplies share a laboratory ground.

Open afe32-bench-revC.kicad_sch in KiCad 10 with all four child sheets alongside it. AFE32.pdf includes all five sheets. This independent design expands Rev B. FreeEEG32 remains a reference only.

## Channel plan

| J / U | Global channels | Provisional signal assignment | Bus |
|---|---|---|---|
| 1 | 1–8 | Spinal 1–8 | SPI1 |
| 2 | 9–16 | Spinal 9–16 | SPI1 |
| 3 | 17–24 | Scalp 1–8 | SPI3 |
| 4 | 25–32 | Muscle 1–6, cardiac 1–2 | SPI3 |

Local channel k uses pins 2k−1 (+) and 2k (−) on its simulator header. Pins 17 and 18 are ground. Channels are electrically identical. This allocation has yet to demonstrate adequate spatial resolution for spinal recording.

## External equipment and timing

Use the NUCLEO-H743ZI2 (MB1364) as the proposed external controller. host-map.csv maps J5 to the ST Morpho headers. Review the actual board revision, fitted headers, solder bridges, alternate functions and Ethernet conflicts before making a cable. PB5 avoids the PA7 Ethernet assignment. No rail power flows through J5. J6 accepts externally regulated, current-limited +5 V analog and +3.3 V digital rails with common ground. J7 takes a single 2.048 MHz 3.3 V CMOS clock. Verify clock edges at all four loads and allow for the four parallel 10 kΩ pulls. External supplies, clock, controller, cabling and simulator are outside bom.csv.

Follow TI Figure 67 at startup. Enable each internal reference, disable bias, lead-off and shared-reference routing. Begin with internal shorts and test patterns. Apply the manufacturer's unused-input treatment. Do not use open analog inputs as a noise baseline.

At 8,000 samples/s each period lasts 125 µs. Use a common START and hardware clock. Capture all four DRDY edges before shifting, then read U1 and U3 concurrently followed by U2 and U4. Use only one active chip select per bus. With 8 MHz SPI each pair takes 2 × 216 bits / 8 MHz = 54 µs per bus. Budget 2.5 µs after each final falling edge before raising CS and 1.5 µs idle after deassertion plus 0.25 µs setup per device. This totals 62.5 µs before software, bus contention and DMA delays. Check actual timings against TI §7.6. A missed edge or late read must mark a gap and invalidate that frame.

Four 27-byte records produce 864,000 bytes/s including status. Preserve all records, add a frame counter and use buffered Ethernet transport. Confirm zero missing or duplicate frames over 28,800,000 periods in a one-hour test. Measure interchannel skew with a common simulated waveform, then characterize input-referred noise, crosstalk and clipping over the intended band with realistic source impedances. No firmware or hardware measurements are included.

## Recheck

Run from the extracted directory with KiCad CLI and Python 3.

    kicad-cli sch erc -o erc.rpt afe32-bench-revC.kicad_sch
    kicad-cli sch export netlist --format kicadxml -o nets.xml afe32-bench-revC.kicad_sch
    python3 verify.py

The checker compares the full pin set against Rev B intent plus the new bus and header assignments. It cannot catch a mistaken original design assumption. ERC uses KiCad defaults with ignored categories listed in erc.rpt. Four 100 µF VCAP1 footprints (C113, C213, C313, C413) remain open. Check effective capacitance, mechanical sensitivity, supply integrity, input filtering and protection before layout. No board, Gerbers or purchase release.

## Engineering references

- [TI ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • pin table, SPI timing, startup and §10.1.4.1.
- [ST UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf) • CN11/CN12.
- [STM32H743ZI](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) • GPIO alternate functions.
- [Mehra et al.](https://doi.org/10.1016/j.clinph.2025.2110824) • scientific context for the sampling target.
