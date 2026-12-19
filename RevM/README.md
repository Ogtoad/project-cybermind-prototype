# Project Cybermind • Rev M engineering record

19 December 2026 · AFE48-M receiver + Guard-M interposer · KiCad 10.0.8

**Manufacturing review only. No fabrication release. Electronic phantoms only. Never connect either board to people or animals.** The controller, receiver, computer and external instruments can share ground. The added switches disconnect digital signals. They provide no galvanic barrier. No hardware was built or measured.

The five sections below record each problem, design change, evidence and outstanding acceptance test. Start with the [assembly drawing](mechanical/assembly.pdf), [receiver schematic](receiver/AFE48-M.pdf) and [interposer schematic](guard/Guard-M.pdf). The [first-article checklist](first_article.csv) is blank by design.

## M1 • Power sequencing and backfeed

**Problem.** The USB controller and receiver can start independently. On Rev L, firmware alone could not prevent early pin drive, reset glitches or persistent drive after receiver brownout. A powered phantom can also feed an unpowered A5V rail through the receiver clamp diodes.

**Solution.** Fit a removable [72 × 64 mm Guard-M PCB](guard/Guard-M.kicad_pro) between the controller and the [receiver](receiver/AFE48-M.kicad_pro). This preserves the L receiver traces and its six additional ground vias. U1–U6 are TMUX1574 switches. SEL is grounded. A high DISABLE opens all 22 acquisition paths including RUN, clock, data, select and ready signals. R10 biases DISABLE high. Two spare switch channels are unused. Both 3.3 V socket contacts feed the interposer only. Neither socket VIN nor 3.3 V powers the receiver.

U7, U8 and U9 monitor A5V, D3V3 and controller 3.3 V. Their open-drain resets share CLEAR_N with a 10 kΩ pull-up. U9 MR also requires ALLOW. U10 latches a new ARM edge only when clear is released. Loss of qualification asynchronously clears the latch. A returning rail alone cannot re-enable the paths. GPIO32 reads the latch state, which does not sense switch contact integrity. See the [pin list](guard/pins.csv) and [measured CAD trace lengths](checks/paths.csv).

| Controller pin | Role | Sequence |
|---|---|---|
| 0 | ALLOW, U9 MR | R8 holds low during boot. Firmware drives high after idle checks. |
| 31 | ARM, U10 CLK | Stay low for 100 ms of qualification, then issue one 10 µs pulse. |
| 32 | ACTIVE, U10 Q | Must be low before arming, high afterward and low after shutdown. |

The [M firmware](firmware/main.cpp) holds ADC controls low before qualification. It checks feedback during startup, after settling, in service and after transfers. Loss of ACTIVE stops capture and locks the session. A broken USB connection can prevent the terminal record from reaching the host. A clean terminal remains mandatory. Reset the controller before another session. Watch SPI startup, ADC reset and shared selection on a disconnected fixture. Check VCAP1 on all six converters using the [J2 power procedure](../RevJ2/README.md).

**Verification.** All nine rate/mode combinations built for Teensy 4.1. The native regression ran 360,000 baseline frames and 19 scenarios per build, including absent enable, feedback already high, midstream loss and failure to clear. The [test log](checks/firmware.txt) ends with ARM sizes in ascending sample rate, then modes 0, 1, 2. The 64-case logic model checks the ideal truth table only. Guard schematic symbols use passive pins, so the pin and net assertions supplement ERC.

**Threshold issue.** The original 105 kΩ upper resistor would give a nominal 4.658 V trip below the ADS1299 minimum of 4.75 V. R1 is now 110 kΩ over 10 kΩ. The calculated static limits use ±2% supervisor error, ±0.1% divider errors, ±25 nA sense current and a conservative 3% hysteresis screen. See [thresholds](checks/thresholds.csv).

| Rail | Nominal falling trip | Static falling range | Upper release screen |
|---|---:|---:|---:|
| A5V | 4.860 V | 4.751–4.969 V | 5.118 V |
| D3V3 and CTRL3 | 3.098 V | 3.029–3.167 V | 3.262 V |

**Open issue.** The calculated minimum margin is only 1.33 mV before divider drift, path drop, transient delay and noise. A worst-case device can refuse to arm on 5 V. CT is open for a 12–28 ms release delay under TI test conditions. Fast collapses can outrun detection. TMUX powered-off specifications at zero supply do not qualify intermediate voltages. Require measured startup at minimum rail, margin at the ADC pins during droop and no automatic restart. If either fails, use a tighter supervisor and repeat the layout review. Do not raise the supply to force startup, bridge the switches or bypass a failed latch.

**Analog boundary.** Guard J4.1 provides a logic indication through 10 kΩ with J4.2 ground. It goes high before ADC configuration finishes. It cannot drive a relay or independently guarantee a safe phantom state. Keep active sources disconnected. A separate default-off fixture must require both this permit and an independent acquisition-ready condition, open both source legs on loss of either, and demonstrate discharge and no rail injection. No active-source disconnect circuit is included. Passive terminations are the first bench load.

## M2 • Stackup, signal integrity and tolerances

**Problem.** The prior geometry lacked explicit laminate dimensions. An additional pair of socket contacts and a switched trace on each data path consumes timing margin.

**Solution.** Both board files and job files encode this symmetric six-layer proposal. Copper is 35 µm on each layer. The five dielectric gaps, top to bottom, are 0.10 / 0.18 / 0.83 / 0.18 / 0.10 mm. With six copper layers they total 1.60 mm before nominal 10 µm masks on each face. FR-4 Dk 4.15, loss tangent 0.02 and ENIG are proposed inputs for quoting.

| Layer | Receiver | Guard |
|---|---|---|
| F.Cu | Components and signals | Components and signals |
| In1.Cu | Ground | Ground |
| In2.Cu | Signals | Signals |
| In3.Cu | Analog 5 V | Controller 3.3 V |
| In4.Cu | Ground | Ground |
| B.Cu | Signals | Signals |

Use 0.16 mm minimum routed width, 0.20 mm spacing and 0.55/0.30 mm vias. The nominal annulus is 0.125 mm. The outline centreline governs size. KiCad job dimensions include the 0.05 mm outline stroke. Request supplier values for finished copper, registration, finished holes, mask webs, panel rails, fiducials, material and controlled impedance before accepting a quote.

**Verification.** The [outer-layer screen](checks/outer_microstrip.csv) applies 87/√(Dk+1.41) × ln[5.98h/(0.8w+t)] in consistent units. For 0.16 mm nominal tracks it yields 47.96 Ω. Across assumed width ±20 µm, height ±10 µm, copper ±5 µm and Dk ±0.2 it spans 38.91–57.61 Ω. These are exploratory corners. Request a solver result and coupon for 50 Ω ±10% on relevant outer traces. In2 is asymmetric and needs separate modeling. The calculation excludes mask, vias, real plane voids and connector effects.

**Firmware response.** Use 1 MHz for commands and 10 MHz for reads, down from 15 MHz. Bus B's SCLK and MISO route sums total 524.587 mm across both boards. At 6 ps/mm, 17 ns ADC delay and an additional assumed 6 ns, the [half-cycle screen](checks/spi.csv) leaves 23.85 ns before MCU setup. At 15 MHz that figure is 7.19 ns. Summed branches are a proxy. The 6 ns is an assumption. With dual DMA, 648 bits per bus take 64.8 µs at 10 MHz. Three select intervals, 10 µs estimated overhead and 6 µs reserve leave 34.45 µs at 8 kS/s. Validate at both ends of each switched path. No measured timing margin is claimed.

## M3 • Footprints and connectors

**Problem.** A logical net match can hide reversed headers, wrong post lengths or inappropriate package land patterns. J9 and J10 also occupy the interposer footprint.

**Solution.** J9 and J10 are marked DNP in receiver CAD and excluded from the fitted BOM. Their event, I²C and sensor signals do not pass through Guard-M. Do not use the M configuration for trigger, optical feedback or sensor experiments. The firmware retains CMK1 fields for compatibility and uses pulldowns on unused input GPIOs. A future accessory interface needs its own protection and timing review.

Use [assembly.csv](assembly.csv) for population and insertion face. Both boards have independent reference namespaces. **Guard J5 and J7 install from underneath**, long posts down, pin 1 north. The footprints use top-view pad numbering. Raw through-hole position data describe CAD coordinates. The underside instructions in the assembly list govern manual insertion. Guard J1 and J2 are top sockets, distinct from receiver J1 and J2.

**Verification.** [Pad audit](checks/pads.csv) checks every numbered pad against the exported schematic, along with drill locations, position, rotation, footprints and BOM membership. The 48 stack positions align with the receiver under translation by 48.98 mm in X. Host rows shift another 5.08 mm right. All six 20-way headers were checked for row order, 2.54 mm pitch, polarity, return pins and spares. See [audit results](checks/audit.txt). CAD verification cannot establish insertion force, solderability or supplier fit.

**Before procurement.** Confirm the TSSOP-16, DBV-6 and DCT-8 land patterns against vendor drawings. Trial-fit one 24-way stack and a full 20-to-16 loom. Check 1 mm finished holes against maximum post diagonals, finish compatibility, stack heights, shroud key, retention and strain relief. Check oscillator enable, tantalum polarity, SMA diode orientation, fuse footprint, JST polarity and actual lead times. A candidate MPN alone does not approve a substitute.

## M4 • Mechanical integration

**Problem.** The earlier aperture did not cover the interposer. The controller USB centre moves right and the added board changes the vertical stack.

**Solution.** See the [A3 drawing](mechanical/assembly.pdf), [editable drawing](mechanical/assembly.svg), [OpenSCAD assembly](mechanical/M.scad), [base](mechanical/base.stl) and [lid](mechanical/lid.stl). Tray dimensions are 192 × 210 × 32 mm plus a 2.5 mm lid. Component-view coordinates increase right and down. Set the receiver at (14,6), Guard at (62.98,6), and USB centre at X101.08. The 82 × 73 mm aperture starts at (58,3). Leave the north edge clear. Assumed 11 mm gaps put the module underside at Z36.2, above the rim. Use the original four Ø2.7 mm mounting holes and insulating hardware from the [J2 mechanical notes](../RevJ2/mechanical/assembly.md).

**Sense wiring.** Guard J3 pins 1–4 map in order to receiver C3.1, C3.2, C6.1 and C6.2. These are temporary sense points on regulator output capacitors. No dedicated receiver harness header exists. Review the attachment method, use strain relief and inspect for shorts. Secure the pairs separately from electrode looms. Do not use the sense wires for load current. Verify the 5 V and 3.3 V rails at each ADC independently.

**Verification.** OpenSCAD rendered both parts as simple solids. Print the 100 mm test bar at actual size before using the drawing. Dry-fit module overhang, tails, USB overmold, J3 and J4 access, standoff height, ribbon bends and lid deflection. The drawing shows envelopes. No full component collision model, shielding or ingress protection is claimed.

## M5 • Manufacturing review exports

**Problem.** Earlier CAM files predate the six ground stitches and the added board. A combined reference list could swap two boards' similarly named connectors.

**Solution.** Keep these as independent manufacturing jobs. Each contains six copper layers, two masks, front paste, front legend and profile, plus a Gerber job and two Excellon files. Guard's NPTH file is intentionally empty. SMD placement files use absolute KiCad coordinates in mm, with Y negative down. The human assembly list uses positive Y down. Raw bom.csv and all_positions.csv include omitted positions. Quote from fit_bom.csv and check the assembly actions.

| Job | Review files | SMD | Fitted THT | Vias |
|---|---|---:|---:|---:|
| Receiver | [CAM](receiver/CAM-review/) · [Fitted BOM](receiver/fit_bom.csv) · [Pick and place](receiver/pick_place.csv) | 541 | 9 | 1,087 |
| Guard | [CAM](guard/CAM-review/) · [Fitted BOM](guard/fit_bom.csv) · [Pick and place](guard/pick_place.csv) | 32 | 6 | 108 |

**Verification.** Both [receiver ERC](checks/receiver.erc) and [Guard ERC](checks/guard.erc) report zero messages. Both [receiver DRC](checks/receiver.drc) and [Guard DRC](checks/guard.drc) report zero violations, unconnected pads or footprint errors with the recorded exclusions. Inspect ignored categories, including missing courtyards and footprint filters. The audit compares drill coordinates and diameters to the boards, checks stackups and Gerber presence and termination. A fabricator still needs to independently review copper plots, paste, annular rings, assembly orientation and the approved stack. The Rev L price excludes Guard-M and the inhibit fixture. Obtain a fresh two-board quote.

## Reproduction and references

Use a disposable checkout. KiCad CLI 10.0.8 and matching standard libraries, KiCad Python bindings, Linux x86-64, Python 3, Bash and g++ are required. The checked-in projects are authoritative. The generator and router are development tools that overwrite work and generate new UUIDs. Routine validation uses the saved boards.

```sh
cd RevM
bash export.sh
/usr/bin/python3 audit.py
python3 limits.py
python3 drawing.py
inkscape mechanical/assembly.svg -o mechanical/assembly.pdf
bash test.sh
```

For Teensy firmware builds, export T4 as an absolute directory using the [Rev K bootstrap](../RevK/firmware/bootstrap.sh) and [hashes](../RevK/firmware/toolchain.txt), then repeat test.sh. Generated build/K/build images target M despite the inherited directory name. Use only the [M recorder](firmware/record.py) with pyserial 3.5. It sends ARMM and recognizes guard fault 12. Older ARMK tools cannot arm this image. Start with 2000-0 after review. Use [Rev L bench.py](../RevL/bench.py) for offline CMK1 checks. The older parser reports a generic number for fault 12. Keep recordings outside the repository.

- [TI ADS1299](https://www.ti.com/lit/ds/symlink/ads1299.pdf) operating conditions and serial timing, [TPS3808](https://www.ti.com/lit/ds/symlink/tps3808.pdf) sections 6–7, [TMUX1574](https://www.ti.com/lit/ds/symlink/tmux1574.pdf) sections 8.3–8.4 and [SN74LVC1G74](https://www.ti.com/lit/ds/symlink/sn74lvc1g74.pdf) pinout and clear function.
- [PJRC Teensy 4.1](https://www.pjrc.com/store/teensy41.html), [Samtec TSW-124-07-G-S](https://www.samtec.com/products/tsw-124-07-g-s), [Sullins socket](https://www.digikey.se/en/products/detail/sullins-connector-solutions/PPTC241LFBN-RC/810162), [3M receiver header](https://www.digikey.com/en/products/detail/3m/N2520-6002-RB/755179) and [110 kΩ divider resistor](https://www.lcsc.com/product-detail/C326736.html).
