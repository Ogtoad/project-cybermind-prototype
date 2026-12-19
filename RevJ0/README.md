# AFE48 • Rev J0 architectural baseline
18 December 2026 | Supersedes Rev I for receiver planning. Rev I is preserved separately.

**Phantom only. No human connection.** The controller, bench supply and I/O share ground. The circuit has no verified patient protection or isolation. This is a schematic checkpoint. No receiver PCB, Gerbers or DMA firmware are released. H2 is the unchanged rigid Rev H phantom coupon only.

Open cad/AFE48-J0.kicad_pro in KiCad 10 or review AFE48-J0.pdf. Six ADS1299 devices share 2.048 MHz conversion timing, START, reset and power down. Target 8 kS/s per channel. Configure gain by channel. Keep all six banks at one rate and preserve the original data before host filtering. See channels.csv for physical order, sockets.csv for Teensy 4.1 pin assignments and bom.csv for receiver components. J9/J10 part selection remains open. Controller, sensors, fixture, cabling and supply are separate.

| Bank | Channels | Module | SPI | CS / DRDY GPIO |
|---|---|---|---|---|
| U1–U2 | 1–16 | J1–J2 cervical | A | 5/7, 6/8 |
| U3–U4 | 17–32 | J3–J4 cervical | B | 9/14, 10/15 |
| U8 | 33–40 | J8 auxiliary | B | 17/20 |
| U9 | 41–48 | J11 EEG | A | 28/29 |

J11 is the new detachable passive input port. Initial EEG labels in order are FC3, FCz, FC4, C3, Cz, C4, CP3 and CP4. Labels can change with the module manifest. Each array port uses odd P and even N pins 1–16. Pins 17–18 are receiver ground. Omit both ground conductors from passive modules. The H2 phantom shorts its negatives to TP33. J11 uses independent pairs with no internal shared EEG reference. Keep any external EEG phantom reference separate from H2. Do not equate reference with ground. Power off for swaps. Use internal short mode and mark unused channels invalid when the EEG harness is absent. Removing a converter requires a different acquisition profile.

Keep J9 for trigger, output marker and conditioned optical display edge. J10 supports externally powered I²C motion and force peripherals with independent ready signals. Both headers are raw 3.3 V bench logic. No electrical feedback to electrodes. Record physical display timing independently from the host command. Archive control streams separately for later comparisons of cervical-only, EEG-only and combined models.

## Verification and release gates

Run two parallel DMA queues with bank order A 1/2/6 and B 3/4/5. Latch all six DRDY edges before SPI. Publish one frame only when both queues have returned all six valid records for the same epoch. On fault inhibit feedback, log the gap and resynchronize all converters. At 15 MHz, 216 bits plus 3 µs overhead per part and 10 µs shared overhead predict 62.2 µs parallel versus 114.4 µs serial per 125 µs period. Raw six-bank traffic including status is 1,296,000 B/s. These are engineering estimates. No hardware measurements.

Before layout signoff validate concurrent DMA and pin mux, DRDY capture, SPI timing, USB throughput, five-to-six-bank power margin, common mode, gain, noise, reference management and isolation architecture. Clock buffer B3 now splits via R3/R6 and B4 via R4/R5. Check load, skew and ringing at every ADC. Revisit fanout if necessary. Key the identical headers mechanically before release. See [TI ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf).

Regenerate the XML before testing any edits. KiCad ERC and the included test cover schematic connectivity and consistency only.

~~~sh
kicad-cli sch erc --exit-code-violations -o erc.txt cad/AFE48-J0.kicad_sch
kicad-cli sch export netlist --format kicadxml -o nets.xml cad/AFE48-J0.kicad_sch
python3 verify.py
~~~
