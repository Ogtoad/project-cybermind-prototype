# AFE48 • J2 bench design review

18 December 2026 | Read AFE48-J2-review.pdf first. In KiCad 10 open cad/AFE48-J2.kicad_pro. AFE48-J2.pdf retains the original schematic links.

**Hold fabrication pending the release checks below. Electronic phantom only. Never connect this receiver, H2 or its looms to a person or animal.** The USB controller, trigger, ADC, sensors and power share a ground. The protection added in J2 covers specific bench faults. No patient protection, isolation certification, EMC test or physical measurements exist.

## Changes and compatibility

Six ADS1299IPAG devices capture 32 cervical, eight auxiliary and eight EEG channels. Electrical identities are unchanged in channels.csv. See sockets.csv for Teensy pin mapping. J2 adds GPIO30 RUN, changes the CS bias and requires new boot code. No compatible production firmware is included. The old 18-way receiver plugs do not fit. The H2 coupon in H2/ is unchanged. The new 20-way looms are described in mechanical/assembly.md. Labels denote intended data roles during phantom testing.

Board size is 164 × 198 mm, nominal thickness 1.6 mm. F.Cu components and traces, In1 ground, In2 signal, In3 analog 5 V, In4 ground and B.Cu traces. 3.3 V is routed. Reported net lengths include all branches. Drills and the Edge.Cuts centerline govern board size. Obtain a fabricator stackup, copper weight, assembly and test quote before release. CAM-review includes 11 Gerbers, two drill files and job data. No enclosure part or external barrier is on the PCB BOM.

### Input and power

J6.1 → F1 0467.500NR → D1 SS14 anode → cathode VIN7 → U5/U6. J6.2 returns to local GND. VIN7 is the protected node and will be below the 7 V input. F1 is a sacrificial 500 mA fast fuse. D1 opposes reverse supply polarity. The fuse has a time-current curve and cannot enforce a precise 500 mA limit. Retain external current limiting. No surge, sustained overvoltage, active inrush, automatic brownout shutdown or signal-pin backfeed protection was added. Check fuse interruption rating and inrush I²t before use. Validate polarity protection on an unpopulated input coupon before testing the receiver.

At a screening 0.5 V diode drop and 0.1 V fuse plus trace drop, 7 V provides 6.4 V into the LDOs. Confirm at startup under load. U5 and U6 are fixed LT1763 SO-8 parts with SENSE tied to OUT and 10 nF BYP to OUT. Check effective 22 µF ceramic capacitance under bias. At 6.4 V and exploratory analog/digital loads of 75/50 mA, LDO losses are 105/155 mW before ground current. D1 dissipates about 63 mW at that assumed drop. Check temperatures, ripple, supply response and overshoot. The ADC-only estimate is 42.84 mA plus 6 mA on the respective rails. Y1, buffers, pulls and switching are additional loads. Inspect tantalum polarity on every VCAP1. The input BAV199 paths can inject current into A5V. Keep all phantom inputs inside amplifier limits.

### Proposed sequencing contract

1. With J6 off and all external sources disabled, confirm that controller boot and reset cannot drive high through unpowered ADC pins. Power the controller locally and configure outputs low before enabling J6. Check actual boot transients, especially GPIO13 and GPIO30. Use a disconnected test fixture first. If any pin rises early, stop and add supervised bus isolation. No hardware power-good monitor exists.
2. J2 pulls CS low on all banks and holds START, RESET_N, PWDN_N, DIN and SCLK low. GPIO30 defaults low through R8. R7 pulls OE_N high. Verify no DOUT contention during common selection under reset and power down. Scope both MISO nets and supply current. Do not clock SPI during this interval.
3. Check A5V and D3V3 at all loads. Once stable drive all selects high before releasing PWDN_N. Keep START low. Assert RUN. Q1 pulls OE_N low. Verify six stable clocks before starting the reset timer. This is asynchronous gating and may truncate the first pulse. Keep devices in reset while clocks stabilize.
4. Following TI §11, wait the longer of 2^18 valid clock cycles (128 ms nominal at 2.048 MHz) and VCAP1 readiness above 1.1 V on every device. In bench characterization measure the slowest ramp and include margin. Issue a valid reset pulse of at least two clocks and follow all command recovery delays. Read device IDs, configure independent readback with identical rate, verify registers, then start with shared hardware START. Start at 2 kS/s. Check each sample epoch before moving to 4 and 8 kS/s.
5. On fault inhibit visual feedback immediately. Stop conversion, quiesce SPI and phantom signals, assert reset and power down before dropping RUN. Return inputs low before J6 power falls. Verify no backfeed on power-down, controller reset or USB disconnect. A host crash alone does not guarantee this sequence.

### Clock and return review

Y1 now drives only U10 input 5. Its permanently enabled output 6 drives FAN, feeding six gated LVC inputs. U7 outputs 3, 6, 8, 11 serve clocks 1–4. U10 outputs 3 and 8 serve clocks 5 and 6. Output 11 is disabled. R1–R6 provide 33 Ω starting values. The front stage moves roughly 30 pF typical gate load from Y1 to U10 before trace parasitics. Check against actual driver behavior. R7 and R8 are 12 kΩ. Measure Q1 gate and drain at minimum logic high and over temperature. If OE_N fails the low-level margin choose a FET with guaranteed low-voltage drive.

copper.csv sums segments, excluding vias and planes. Resistance assumes 35 µm copper at 20 °C. si_screen.csv uses an assumed 6 ps/mm and flags a possible distributed-line concern when measured rise time is less than six times the estimated propagation time. This is a conservative screening heuristic for branched nets. It cannot predict waveform quality or actual skew. The two SPI clock networks total about 230 and 209 mm. Probe at all loads. Confirm clean crossings, DIN and DOUT timing and handover with simultaneous buses. Compare 22, 33 and 47 Ω source options on clock branches if needed. No IBIS or field-solver simulation was run.

133 additional ground stitches were placed in routing. returns.csv measures XY distance to a ground via, excluding ground header pins, for 161 selected digital transitions. Seven exceed the project's 3 mm inspection threshold. Inspect plane voids near these pads, especially CLK3 and both SCLK networks. This screen does not prove a continuous return. Measure noise and crosstalk with all inputs terminated, then one phantom channel active, with both buses, USB and motion peripherals toggled. Verify CLK/START timing at pins 37/38 and simultaneous DRDY at pin 47 on all six. Target ≤2 µs DRDY spread with no frame slips. The 62.2 µs dual DMA schedule at 15 MHz is an estimate. Require 30 minutes per rate without CRC, status, sequence or transfer faults. Record the display photodetector delay separately.

### Isolation boundary

External ISOUSB211 evaluation hardware is a candidate for high-speed bench USB separation. Its downstream USB power must be local and independent of host VBUS. Use independent floating local J6 power and avoid parallel controller VIN supplies. Review evaluation-board jumpers and downstream current capability. Check shields, charging leads, simulator, sensor returns, probes, frame, J9 and J10 for bypasses. Keep instruments local or separately isolated and preserve protective earth. No on-board galvanic barrier exists. A USB barrier alone is insufficient for human safety.

### Reproduce

Run from the package root with standard KiCad 10 libraries and Python 3. The audit reads saved reports and the KiCad 10.0.8 PCB text. Re-export CAM and placement after edits. Counts are regression checks for this exact revision.

~~~sh
kicad-cli sch erc --exit-code-violations -o erc.txt cad/AFE48-J2.kicad_sch
kicad-cli sch export netlist --format kicadxml -o nets.xml cad/AFE48-J2.kicad_sch
kicad-cli pcb drc --refill-zones --schematic-parity --exit-code-violations -o drc.rpt cad/AFE48-J2.kicad_pcb
python3 verify.py
python3 audit.py
python3 cost/estimate.py
~~~

Read the ignored categories in erc.txt and drc.rpt. Check drills, stackup, projected annular rings, paste apertures, connector mating, clock waveforms, power and external wiring separately. No batch release based on a clean CAD report alone.

### Device references

[TI ADS1299 §11 and timing tables](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • [SN74LVC125A input capacitance and enable timing](https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf) • [LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) • [Nexperia 2N7002](https://assets.nexperia.com/documents/data-sheet/2N7002.pdf) • [Teensy 4.1](https://www.pjrc.com/store/teensy41.html) • [TI external USB EVM](https://www.ti.com/tool/ISOUSB211DPEVM). Component listing links are included in cost/inputs.csv.
