# AFE48 • Rev J1 routed receiver review
18 December 2026 | Six-layer prototype derived from J0.

**Phantom only. No human connection.** The controller, bench supply and I/O share ground. The circuit has no verified patient protection or isolation. PCB and CAM are for review only. No acquisition firmware is included. H2 is the unchanged rigid Rev H phantom coupon only.

Open cad/AFE48-J1.kicad_pro in KiCad 10 or review AFE48-J1.pdf. Six ADS1299 devices share 2.048 MHz conversion timing, START, reset and power down. Target 8 kS/s per channel. Configure gain by channel. Keep all six banks at one rate and preserve the original data before host filtering. See channels.csv for physical order, sockets.csv for Teensy 4.1 pin assignments and bom.csv for receiver components. IDC and J9/J10 part selection remains open. Controller, sensors, fixture, cabling and supply are separate.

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

Before layout signoff validate concurrent DMA and pin mux, DRDY capture, SPI timing, USB throughput, five-to-six-bank power margin, common mode, gain, noise, reference management and isolation architecture. Clock buffer B3 now splits via R3/R6 and B4 via R4/R5. Check load, skew and ringing at every ADC. Revisit fanout if necessary. The new shrouds polarize plugs. Label each bank to prevent swapping. See [TI ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf).

Regenerate the XML before testing any edits. KiCad ERC and the included test cover schematic connectivity and consistency only.

~~~sh
kicad-cli sch erc --exit-code-violations -o erc.txt cad/AFE48-J1.kicad_sch
kicad-cli sch export netlist --format kicadxml -o nets.xml cad/AFE48-J1.kicad_sch
python3 verify.py
~~~

## Rev J1 layout package

Start with AFE48-J1-review.pdf. This includes three design sheets, the route overlay and eight schematic pages. The original schematic PDF retains KiCad links. The six-layer board file is in cad. CAM-review contains eleven Gerber layers, job data and plated and nonplated drills. Use the center of the Edge.Cuts stroke as the nominal 164 × 198 mm outline. Board thickness target 1.6 mm. Only top components. The routing visualization omits plane fills. Distinct from the receiver, H2 is inherited rigid phantom hardware.

**Hold board orders.** Project rules include 0.20 mm minimum clearance and 0.15 mm minimum track width. Review drc.rpt for ignored checks. KiCad checks do not establish assembly fit, impedance, noise, clock integrity or isolation. Confirm the fabricator's stackup, via aspect ratio, annular rings, mask slivers, soldering of full plane connections and component sourcing. No claim of product certification.

### Mechanical and cable review

The Teensy sockets are 15.24 mm apart with USB at the north edge. J9 and J10 are nearby vertical headers. Check cable overmolds, access to the module and sensor harnesses with a physical dry fit. Choose insulating standoffs. Use outline.dxf for the perimeter, mechanical.csv for pin 1 and mounting holes, harness.csv for the six passive cables. Top view positive Y down in mechanical.csv. placement.csv uses KiCad negative Y. Connector shrouds are generic DIN-style 2 × 9 at 2.54 mm. Verify notch, orientation, cable exit, mating height and body tolerances against vendor drawings before buying. The H2 end remains an unshrouded 2 × 9 header. Index that end separately. Standard fully populated IDC ribbon assemblies would carry ground on positions 17 and 18. Omit these conductors and test continuity with power removed. Left and right ports face opposite ways. Power J6 is JST XH 2.5 mm. No reverse protection or input fuse on board.

### Isolation architecture

The receiver is a single electrically connected bench domain. Use the controller USB jack as the proposed external boundary. Host USB goes to the upstream port of a high-speed isolator. Its downstream output feeds the controller using a separate local 5 V USB source. No parallel VIN supply. Use a floating, current-limited local 7 V source on J6, pin 1 positive. Both downstream supplies and the local sensor electronics reference local ground. Controller 3V3 pins on the sockets are NC. Receiver D3V3 is independently generated. Verify I/O high impedance at startup and shutdown against possible backfeed.

Candidate for evaluation is [TI ISOUSB211DPEVM](https://www.ti.com/tool/ISOUSB211DPEVM) with [ISOUSB211](https://www.ti.com/product/ISOUSB211). Confirm downstream source selection, jumper settings, current capacity and cable connections with the EVM guide before use. No barrier or isolated power converter is on the PCB. The isolator, two local supplies and test accessories are omitted from board BOM. Verify high-speed enumeration and sustained transfers through the assembled link.

Treat J9, J10, simulator, external reference, USB shields, charger, programmer, scopes and enclosure as possible parallel paths around the barrier. Keep them within the local domain or independently isolate them. Never defeat instrument protective earth. With power disconnected inspect every link and screen for unintended continuity between domains. This only finds gross shorts. A direct host cable makes the system nonisolated. Neither arrangement is for human or animal contact.

### Power and timing

L1 front components and signals, L2 ground, L3 signals, L4 A5V, L5 ground, L6 rear signals. Keep both ground planes continuous. Inspect via antipads and return paths in the final stackup. Digital power uses routed 0.16–0.50 mm copper. copper.csv sums trace lengths and estimates series resistance by summing squares at assumed 35 µm copper and 20 °C. These totals exclude vias and plane paths and do not represent point-to-point voltage drops.

U5 and U6 are fixed [LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) SO-8 regulators. Each has 22 µF nominal input and output and 10 nF BYP to OUT. Check effective capacitance and startup. From 7 V, the six ADC-only typical estimates imply 85.68 mW U5 and 22.2 mW U6 loss before regulator ground current. For an exploratory 75 mA analog and 50 mA digital load, losses are 150 mW and 185 mW. These are test scenarios, not guaranteed maximums. Measure the clock, bias network and actual switching demand. Inspect output at U5/U6 and every ADC with all interfaces active. Confirm A5V within 4.75–5.25 V and target D3V3 within ±5% before release. Check startup inrush, clamp backfeed, rail spectral lines and temperatures.

Use [U7 data](https://www.ti.com/product/SN74LVC125A) and the ADC timing table. Nominal master period 488.28 ns. R1–R6 are 33 Ω starting values. CLK1–6 include pull resistor segments, so their 37–94 mm spread cannot establish skew. Check all six pin 37 waveforms using low-capacitance probes with START pin 38, simultaneous SPI and real harness loading. Verify logic levels, setup and hold, duty cycle, no threshold recrossings and single conversion epoch on repeated starts. Check pin 47 falling edges before reads with a proposed ≤2 µs spread screen. Probe both serial clocks, multiplexed outputs and selects at 2, 4 and 8 kS/s. SCLK_A and B have 221 and 217 mm total copper, respectively. If margin is inadequate, shorten branches, test source termination and consider six independent buffered clock outputs. Keep sampling disabled until external clock and rails are valid.

Use a phantom to verify channel identity, gain, common mode, reference noise and crosstalk. Require zero corrupt, lost or misaligned frames over 30 minutes per target rate. Verify synchronization with a common waveform and optical feedback timing before accepting closed-loop tests. No physical tests were run.

### Recheck

After the netlist and schematic steps above, run these from the package root with KiCad 10 libraries configured. Refresh the placement and CAM exports after any board edit. audit.py checks this revision's counts and assumes the KiCad 10.0.8 serialization.

~~~sh
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o drc.rpt cad/AFE48-J1.kicad_pcb
python3 audit.py
~~~
