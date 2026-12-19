# AFE32 • Converter choice at 8 kS/s per channel

**Keep the ADS1299 for the first receiver. Evaluate the ADS131M08 separately if component cost is decisive.** Use the same H1 source on both evaluation paths after adapting common mode. All four candidates sample eight channels simultaneously at 24 bits. Four converters cover 32 channels. None of the three alternatives is approved as a direct replacement on the existing board.

| Part | Mode and gain | Typical input noise, µV RMS | Published or calculated −3 dB Hz | SEK per IC | SEK for 32 channels |
|---|---|---:|---:|---:|---:|
| ADS1299IPAG | Normal, 24 | 0.80 | 2,096 | 996.02 | 3,984.08 |
| ADS1298IPAG | High resolution, 12 | 1.80 | 2,096 | 551.86 | 2,207.44 |
| ADS131M08IPBSR | OSR 512, 32 | 1.69 | ~2,096, ideal sinc³ | 106.80 | 427.20 |
| AD7779ACPZ | High resolution, 8 | 1.72 | 2,521.99 | 206.45* | 825.80* |

These are data-sheet test conditions. Input-referred noise covers different filter responses and reference settings. It is not a measured comparison on the fixtures. Peak-to-peak figures, nominal bit count and different output rates cannot substitute for RMS at the selected rate. For the ADS131M08 the −3 dB estimate uses 0.262 times the data rate. Price snapshots accessed 17 December 2026 use four times the one-piece displayed SEK price, with no assembly, support circuitry, VAT allowance or spares. *AD7779 price is an indirect related-product listing, so treat it as provisional. Prices may change.

## Decision criteria

- **ADS1299.** The 5 V analog supply, 4.5 V reference and gain 24 give an ideal differential range of ±187.5 mV. Input common mode is separately constrained. The Rev G PCB, wire protocol, gain conversion and test modes already match this device. Establish actual noise and clipping first.
- **ADS1298.** TI Table 1 uses a 3 V analog rail and 2.4 V reference. Gain 12 gives ±200 mV nominal differential headroom. It has similar bandwidth but 2.25 times the listed RMS noise. At 5 V with 4 V reference Table 3 gives 2.0 µV RMS at gain 12. Recheck pinout, decoupling, power, reference and mode bits before designing an alternative.
- **ADS131M08.** Saves about 3,557 SEK in converters per 32 channels before redesign. At gains 32, 64 and 128, the quoted 8 kS/s noise stays at 1.69 µV RMS. Gain 32 preserves the most headroom among those three, about ±37.5 mV for 1.2 V reference. Test DC offsets and input loading. High-gain allowed absolute input voltage ends at AVDD minus 1.8 V. A 3.3 V analog supply therefore cannot accept the Rev G 2.5 V common mode. Redesign the bias, clamps, clock, startup, data words, status/CRC and sample conversion. Do not directly attach the H1 2.5 V configuration. Distribute a compatible 8.192 MHz clock to the four devices.
- **AD7779.** The selectable output rate and different digital filter make this interesting for synchronization. Compare only after filtering to a common bandwidth. New analog rails and common mode, reference, clock, PCB footprint, synchronization and transport are needed. Do not assume compatibility with the Rev G fixture levels.

With independent white noise and equal signal transfer, matching an average at 0.80 µV RMS would require approximately 4.46 times as many trials at 1.69 µV RMS. This ratio alone cannot predict acquisition quality in the presence of correlated interference, motion, nonlinear electrode effects or different filter bandwidths.

## Evaluation before changing the board

Use an eight-channel evaluation setup and record shorted-input, loaded-source and common-mode traces. Check clipping with the intended simulated offsets, measure the gain curve, then integrate input-referred noise over the same 30–1,500 Hz band and report 50 Hz harmonics separately. Compare cross-channel leakage with one driven pair. Check clock skew and sample loss on multiple synchronized devices before a 32-channel redesign. Recalculate savings after adding drivers, references, protection, isolation and engineering time.

## Sources

| Manufacturer | Noise specification | Price snapshot |
|---|---|---|
| TI | [ADS1299 Table 4](https://www.ti.com/lit/ds/symlink/ads1299.pdf) | [DigiKey SE](https://www.digikey.se/sv/products/detail/texas-instruments/ADS1299IPAG/3675170) |
| TI | [ADS1298 Tables 1 and 3](https://www.ti.com/lit/ds/symlink/ads1298.pdf) | [DigiKey SE](https://www.digikey.se/en/products/detail/texas-instruments/ADS1298IPAG/2360825) |
| TI | [ADS131M08 Table 7-1 and electrical characteristics](https://www.ti.com/lit/ds/symlink/ads131m08.pdf) | [DigiKey SE](https://www.digikey.se/en/products/detail/texas-instruments/ADS131M08IPBSR/11502633) |
| Analog Devices | [AD7779 Table 10](https://www.analog.com/media/en/technical-documentation/data-sheets/ad7779.pdf) | [DigiKey SE related products](https://www.digikey.se/en/products/detail/analog-devices-inc/EVAL-SDP-CH1Z/3771040) |
