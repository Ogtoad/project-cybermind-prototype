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
