# FreeEEG32 vs. spinal electrophysiology instrumentation
Axle brain–spine–muscle project • 17 December 2026 • architecture decision note

## Decision
Retain the 32-channel target and pause the ADS1299 PCB layout until the FreeEEG32 design has been evaluated as a second AFE candidate. The existing Rev B0 schematic is a bench-only single-ADC draft, not a tested or human-rated recorder. FreeEEG32 is an open, already manufactured 32-channel platform with valuable acquisition firmware and layout references; its stock acquisition output does not match the high-frequency spinal studies.

## Comparison

| Property | FreeEEG32 beta | Axle Rev B0 / proposed 32-channel | Published spinal research |
|---|---|---|---|
| AFE | Four AD7771BCPZ (production BOM); separate reference and controller | Four ADS1299IPAG planned, one eight-channel electrical draft | Mehra et al. used BioSemi ActiveTwo and active electrodes; Nierula et al. used synchronized multichannel spinal recording |
| Channel count | 32 simultaneous differential inputs | 32 proposed, 16 ESG + 8 EEG + 6 EMG + 2 ECG | Mehra: 64 ESG plus 5 ECG and 8 EXG channels; Nierula: 39 ESG positions plus peripheral and scalp recordings |
| ADC sample capability | AD7771 supports up to 128 kS/s (chip capability, not demonstrated board throughput) | ADS1299 supports up to 16 kS/s (chip capability) | Mehra: nominal 8 kHz; Nierula: 10 kHz |
| Documented system recording rate | 512 samples/s/ch with standard firmware | 8 kS/s/ch target, not tested | 8–10 kHz in cited studies |
| Typical chip noise at 8 kS/s | 0.91 µV RMS (gain 8, sinc5, 1,906 Hz −3 dB bandwidth, 2.5 V external reference; high-resolution mode) | 0.80 µV RMS (gain 24, 2,096 Hz −3 dB bandwidth, internal 4.5 V reference) | BioSemi ActiveTwo manufacturer: 1.4 µV RMS at 8192 samples/s under specified source impedance and full 1600 Hz bandwidth |
| Nominal max PGA gain | 8× | 24× | Not directly comparable across instruments |
| Chip input current | ±4 nA differential as specified by Analog Devices | 300 pA input bias as specified by TI | Active electrodes, controlled offset and electrode contact; system spec depends on electrode interface |
| Controller | STM32H743ZIT6U, SAI/DMA acquisition code available | Not selected | Dedicated vendor acquisition system |
| Mechanical/PCB | 70×70 mm, four layers, 1.6 mm FR4; source, production Gerbers and BOM available | Pin-level draft only; no PCB | SC10X/U textile patch defines standardized positions, 64 active contacts used |
| Status | Last shipment announced Jan 2024; original manufacturer ceased manufacturing | Untested bench draft | Published laboratory results, not evidence that either custom AFE reproduces them |

The ADC noise values are typical data-sheet measurements at different gain and bandwidth, and are not directly interchangeable with the noise of a complete acquisition system. Neither chip has been tested by Axle for this project. The project authors claimed 0.2 µV RMS on shorted inputs at 512 SPS for FreeEEG32 alpha1.5; this should not be compared to 8 kHz broadband numbers without matching bandwidth and conditions.

## Actual source review
Fetched and inspected the FreeEEG32 beta root legacy KiCad schematic, ADC, MCU, reference, clock, isolated power and USB isolation sheets, BOM, license header, and the separate STM32 firmware's main.c. The production BOM identifies four AD7771BCPZ ADCs, STM32H743ZIT6U, ADR4525BRZ 2.5 V reference, CB3LV-3I-8M1920 oscillator, LP5907 regulators, ADuM3160 USB isolator, ADuM1402 and ISO7341 digital isolators, SN6505B transformer driver, and microSD connector. The legacy ADC1.sch symbol has an AD7779 label while the BOM specifies AD7771; check pin compatibility, exact revision and netlist before copying anything. The boot/configuration and signal-output firmware must be reviewed and measured at the desired rate; the presence of SAI/DMA and four receive DMA handles does not prove 8 kHz × 32 sustained acquisition. A 512 Hz IIR sample rate appears in main.c.

Original source is published under GNU AGPL v3. Review scope and obligations before distributing derived CAD or code; do not copy source into a proprietary product assuming the license has no conditions. We have inspected the sources and have not copied them into the Axle schematic.

## Signal requirements derived from papers
Mehra et al. recorded at 8 kHz with 0–1600 Hz acquisition bandwidth; they analyzed fast evoked signals using 10–1500 Hz filtering. Nierula et al. reported cervical spectral responses extending to approximately 320 Hz and lumbar responses to about 250 Hz, with dense cervical/lumbar grids and simultaneous other modalities. Standard 512 SPS has a Nyquist limit of 256 Hz: unsuitable for reproducing the full cervical band and the Mehra broadband protocol. Temporal sample spacing: 512 SPS = 1.953125 ms; 8 kS/s = 0.125 ms; 10 kS/s = 0.1 ms. The high rate is a design/replication target, not a proof that every voluntary-movement experiment needs 8–10 kHz.

The 16-spinal-channel pilot does not reproduce either published high-density montage. Validate the reduced montage for an initial specific research question, and consider expanding to 64 ESG channels if spatial separation is inadequate.

## Engineering next step
1. Compare both AFEs at matched 8 kS/s rate and analysis bandwidth, identical simulated differential source impedance, common mode, offset, and gain/headroom appropriate to test cases. Test input-referred PSD, RMS noise, interchannel crosstalk, common-mode rejection, gain, saturation, sample alignment and artifact rejection. Include realistic offsets and larger synthetic EMG/ECG.
2. FreeEEG32's shared reference, STM32H7 and DMA, multilayer routing, isolated digital interface and SD storage are useful design precedents. Its complete firmware throughput and interface isolation need separate validation; USB Full Speed (12 Mbit/s line rate) is not a guaranteed sustained payload of 6–9 Mbit/s or more.
3. At 8 kHz, 32×24-bit raw samples require 768 kB/s (6.144 Mbit/s), before framing. ADS1299 adds one 24-bit status word per eight channels; that is 864 kB/s (6.912 Mbit/s) before transport. AD7771 framing depends on configuration; budget additional overhead rather than assuming raw throughput.
4. Choose the AFE after quantitative evidence, then finalize the 32-channel schematic/PCB. For bench validation, use a simulator only; no custom board or assessment here establishes safe body connection. Human recording requires suitably rated equipment and qualified biomedical safety and research review.

## Primary references
- FreeEEG32 beta source and production docs: https://github.com/neuroidss/FreeEEG32-beta
- Root schematic: https://github.com/neuroidss/FreeEEG32-beta/blob/master/AssemblyFiles/KiCAD/FreeEEG32-beta.sch
- ADC sheet: https://github.com/neuroidss/FreeEEG32-beta/blob/master/AssemblyFiles/KiCAD/ADC1.sch
- Production BOM: https://github.com/neuroidss/FreeEEG32-beta/blob/master/AssemblyFiles/bom/components%20FreeEEG32%20beta.csv
- Firmware: https://github.com/neuroidss/FreeEEG32-beta-Firmware-STM32H743ZI-STM32CubeIDE-1.5.1 (Src/main.c inspected)
- Creator website and alpha1.5 measurement: https://neuroidss.com/FreeEEG32
- Stock sampling and ADC capability: https://www.crowdsupply.com/neuroidss/freeeeg32
- Production wind-down: https://www.crowdsupply.com/neuroidss/freeeeg32/updates/final-shipment-and-project-wind-down
- Analog Devices AD7771: https://www.analog.com/media/en/technical-documentation/data-sheets/AD7771.pdf (Table 25, high-resolution noise)
- TI ADS1299: https://www.ti.com/lit/ds/symlink/ads1299.pdf (Table 4, PGA gain 24)
- BioSemi ActiveTwo: https://www.biosemi.com/activetwo_full_specs.htm
- Mehra et al.: https://doi.org/10.1016/j.clinph.2025.2110824 (especially section 3.4)
- Nierula et al.: https://doi.org/10.1371/journal.pbio.3002828 (especially Results: Characterizing spinal SEPs)
