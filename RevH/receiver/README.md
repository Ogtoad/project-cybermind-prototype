# AFE32 · Rev G0 | Engineering review, 17 December 2026

**Bench simulator only. Never connect this board to a person.** The inputs share power rails and ground. No patient protection, verified fault limits or isolation qualification exists. Hold fabrication for electrical and mechanical review. No hardware measurements or factory quotes were obtained.

Open afe32-bench-revG.kicad_pro in KiCad 10. Keep the six schematic files and local symbol library together. The schematic PDF, routing overlay, frequency response figure and interactive cost calculator provide quick reviews. Run scripts from this directory unless specified otherwise.

## Decision

Build one populated prototype after layout review. Prioritize a calibrated differential simulator sweep and common-mode leakage measurement before purchasing a batch. Keep 32 simultaneous channels, the common 2.048 MHz conversion clock and the nominal 8 kS/s rate. The major changes are the source impedance range, revised passive network and integrated controller sockets.

## Interface and scientific scope

The [human multichannel ESG study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11527246/) reports “We aimed at keeping impedances at all electrodes below 10 kOhm.” It used 39 ESG electrodes, a separate spinal reference and 10 kS/s acquisition. A 10 kΩ resistor is only a stress case for a contact with complex, frequency-dependent impedance. Rev G cannot reproduce the complete montage. Electrode count is distinct from differential channel count.

Each of J1–J4 has eight simulator inputs. Local channel k uses 2k−1 for positive and 2k for negative. Pins 17 and 18 are circuit ground. Global channel is 8 × (connector number − 1) + k. The default test allocation is 16 spinal, eight EEG, six EMG and two ECG waveforms. All 32 inputs can instead be assigned to simulated spinal signals. Each pair is independent. There is no shared reference bus, driven ground or active electrode supply. Do not equate spatial or temporal correlations with proof of spinal origin.

Each leg now uses a 2.2 kΩ outer resistor, BAV199 clamp junction to the rails and 1 kΩ inner resistor. A 2.2 nF C0G capacitor bridges the pair. The previous values were 1 kΩ, 1 kΩ and 10 nF. The larger outer resistor reduces available clamp current at a given resistor voltage. A diode can still exceed the ADC input limit or lift the supply. Do not drive an unpowered input. The reduced capacitance sacrifices RF attenuation. Verify the input spectrum, cable loading, alias folding and rail behavior before use.

| Resistance per leg | Rev F at 1.5 kHz | Rev G | G with ideal source buffers |
|---|---:|---:|---:|
| 5 kΩ | −5.90 dB | −2.00 dB | −1.60 dB |
| 10 kΩ | −9.39 dB | −2.66 dB | −1.60 dB |

interface.py models the RC pole at 1 / [2π × (6400 Ω + 2Rs) × 2.2 nF] with a sinc³ decimator at 1.024 MHz modulation frequency. See response.csv. At 10 kΩ per leg the approximate network noise in 0–1.5 kHz increases from 0.218 to 0.362 µV RMS. The latter rises to 0.736 µV RMS including ideal thermal source noise. The model omits ADC noise, low-frequency excess noise, current noise, drift, aliasing and nonlinearity. Do not add TI’s typical full-band 0.80 µV RMS figure directly to a narrower-band result.

The optional active case uses ideal unity-gain buffers ahead of both legs with 5.5 nV/√Hz white noise per buffer, based on the [OPA4192](https://www.ti.com/product/OPA4192) 1 kHz specification. This predicts 0.815 µV RMS including the same 10 kΩ sources. Buffering preserves bandwidth but adds noise. Sixty-four followers would need 16 quad packages, about 64 mA typical additional quiescent load and roughly 922 SEK in ICs at the [10-piece tier](https://www.digikey.se/en/products/detail/texas-instruments/OPA4192IPWR/6572245). No buffers are fitted or counted in the BOM. Prototype one simulator pair first if cable mismatch dominates. Check headroom, input bias, stability, offset, startup and supply noise before expanding.

## Fixture test

With the simulator disconnected from people, use a calibrated low-level differential fixture at a valid ADC common mode. Verify the reference, PGA headroom and fault limits first. Keep inputs within TI operating limits and use defined terminations. Sweep 50, 500, 1000 and 1500 Hz with matched 50 Ω, 1 kΩ, 5 kΩ and 10 kΩ source resistance on each leg. Measure the actual open-circuit differential peak and frequency with an independent reference. Preserve raw runs and log the fixture, sample clock and gain. Compare to response.csv. Investigate deviations over 0.5 dB as an engineering screening threshold.

For a separate common-mode test, imbalance.csv models a 10 mV RMS tone with equal shunt capacitance at the two cable ends. At 50 Hz, 5 kΩ versus 10 kΩ and 100 pF per leg, the model predicts 1.57 µV RMS of differential pickup before other noise. Repeat matched, mismatched and swapped leg cases. Check rejected tone amplitude with a spectrum analyzer or calibrated capture. This is one mechanism of conversion, not the ADC CMRR specification.

For a verified 500 Hz differential simulator tone of 1000 µV peak, use usb2.hex and run from the project directory.

    python3 firmware/record_usb.py /dev/ttyACM0 tone.bin --seconds 10 --mode 2
    python3 measure.py tone.bin 500 1000 --rate 8000 > tone.csv

measure.py validates the whole F322 file and fits up to the first 20 s to a sinusoid plus DC. It assumes nominal 4.5 V reference and gain 24. Substitute measured sample rate and tone frequency to avoid drift bias. Phase is relative to file start. Residual RMS includes harmonics and interference. Only interpret gain for driven channels. test_measure.py exercises synthetic data, CRC rejection and timestamp wrap.

## Integrated electronics

J5 and J7 are two 24-position sockets at 15.24 mm spacing on the AFE board. Viewed from above with USB at the top, J5 is left and J7 right. Pin 1 of both sockets faces the USB edge. Orient the module using the [PJRC pinout card](https://www.pjrc.com/teensy/card11a_rev4_web.pdf) and sockets.csv. Verify alignment before power. The sockets are unkeyed. Rev F's J5 harness is incompatible. Analog board power comes only through J6, pin 1 regulated +7 V, pin 2 ground. VIN and both module 3.3 V socket contacts are deliberately unconnected. The USB-powered controller shares downstream ground and 3.3 V logic with the AFE.

Moving the controller onto the board eliminates the SPI harness. The CPU and USB PHY remain on the replaceable Teensy module. Full integration of the MCU and USB barrier would require a new high-speed layout, separate isolated power design and verified spacing and return paths. Keeping the USB barrier external allows independent verification of the analog board. Check pickup with the module installed, USB active and inactive, and a terminated input fixture. Verify physical clearance at USB, microSD, underside headers, socket tails and Y1 before ordering. The KiCad sockets do not model the full module envelope.

The 164 × 132 mm board uses front signal, ground, inner signal, analog 5 V, ground and rear signal layers. Four 2.7 mm NPTH mounting holes sit 4 mm from the edges. Routing is automated. Signal tracks are 0.16 mm, through vias 0.55/0.30 mm, minimum clearance 0.20 mm. There are 19 added return vias near clock transitions. Review stubs, supply necks, solid plane connections, return currents, clock skew and decoupling with the chosen stackup. Confirm the oscillator land pattern and connector fits. Inspect CAM-review with a separate viewer. No manufacturer DFM check has been performed. The routing image omits planes and exaggerates clock width.

## Manufacturing budget

Open AFE32-RevG-costs.html locally for editable unit rates, freight, assembly and PCB charges. prices.csv contains the 19 BOM lines plus the controller and isolator, including links for price snapshots. budget.csv is the default calculation. The interactive display rounds to whole SEK. Use cost.py to regenerate after editing prices.csv. Each quantity is a separate lot.

| Populated | PCB parts per lot | Bare board allowance | Assembly | Controllers | Freight | Lot with one shared isolator | Each with own isolator |
|---:|---:|---:|---:|---:|---:|---:|---:|
| 1 | 4,781 | 1,450 | 660 | 357 | 350 | 8,356 | 8,356 |
| 5 | 20,377 | 1,450 | 828 | 1,784 | 350 | 25,548 | 5,716 |
| 10 | 38,511 | 2,100 | 1,038 | 3,568 | 350 | 46,326 | 5,315 |

Figures exclude VAT. The isolator allowance is 758.60 SEK per station. One shared isolator assumes sequential use. The single prototype budgets five bare boards, four left unpopulated. The bare-board and freight allowances are planning inputs. Assembly uses [standard service rates](https://jlcpcb.com/help/article/pcb-assembly-price), 16 feeder types, 1,058 SMT and 122 manual joints and an assumed 10 SEK/USD. Combining retail parts with assembly rates is an approximation. Requote the whole lot with an assembler, including attrition, sourcing, setup and test. Some DigiKey snapshots flagged BAV199,215 and GRM32ER71E226KE15L for backorder. Resolve availability before ordering. The four ADS1299IPAGs alone cost about 3,984 SEK at single-piece pricing.

Excluded items include simulator, power supplies, cables, input harnesses, electrodes, test time, engineering, enclosure, import costs, spares and compliance. See external.csv. Request independent quotes for one, five and ten populated boards, six-layer 164 × 132 mm, top-side SMT and seven through-hole connectors, with proposed stackup, DFM, bare-board electrical test and separated sourcing charges. No files have been submitted to fabricators.

## Supply design and parts

U5 and U6 are fixed-output LT1763 SO-8 devices. Tie SHDN to input and SENSE to the local output. Each 10 nF bypass capacitor connects between BYP and OUT. Each regulator has nominal 22 µF ceramic input and output capacitance. Check effective capacitance versus DC bias, tolerance, temperature and aging, especially at 7 V. Check output stability with distributed loads and startup surge. Keep supply and bypass loops short with a continuous return plane. Provide copper around the ground pins. Validate analog noise with the final clock and digital activity.

| Rail | Typical ADC load × 4 | Estimated regulator dissipation at this load | Proposed bench load step |
|---|---:|---:|---:|
| 5 V | 28.56 mA | 57.1 mW | 5–60 mA |
| 3.3 V | 4 mA | 14.8 mW | 2–30 mA |

The 3.3 V estimate covers only the converters. Add oscillator and driver currents, including line charging, before sizing the rail. Estimates use TI §7.5 normal-mode currents and (7 − Vout) × I. They exclude regulator ground current, switching activity, pull resistors and startup. Load steps are exploratory. Verify temperatures, current, settling and overshoot under actual conditions. No worst-case thermal or noise qualification is implied.

bom.csv groups 367 placements into 19 candidate MPNs. All have footprints. The four VCAP1 capacitors are polarized KEMET D 100 µF, positive pad 1 toward VCAP1. Check leakage, ESR, startup voltage and package polarity. All digital pull resistors are 12 kΩ ±1% to allow tolerance above 10 kΩ. Check combined parallel loading on shared controls. Stock, approved alternates and land patterns still need review before ordering. See external.csv for the primary USB setup.

## Controller and isolation

Connect the computer to the upstream port of an EVAL-ADuM4166EBZ. Connect its downstream port to the Teensy device USB connector. The isolator needs a separately powered downstream side. Follow the evaluation board manual for power, current capability, clock and jumper settings. Confirm downstream VBUS under load before attaching the controller. Do not also feed Teensy VIN while VUSB and VIN are linked. The AFE uses its own current-limited 7 V supply. Power and measurement equipment, cable shields, grounded supplies and a second debugger can bypass the intended boundary. Review every return path, including the simulator, with power off. Never remove protective earth. Use independently powered downstream equipment. No isolation test or compliance assessment has been performed.

The Teensy board handles high-speed USB natively. No USB differential traces run across the AFE board. Verify pin 13 clock loading from the onboard LED. The firmware requests SPI mode 1 at 500 kHz for configuration and 15 MHz for reads. It polls four DRDY inputs and reads U1, U3, U2 and U4 sequentially, storing them in numerical order. Shared START and the common conversion clock establish the intended timing. At the requested rate, 864 bits take 57.6 µs plus four 3 µs holds, software overhead and SPI gaps. The actual divider and timing need measurement. A 125 µs frame has 75,000 core cycles at 600 MHz. The read and CRC cutoff is 67,500 cycles. Queue submission occurs afterwards.

| Image | Input | First test |
|---|---|---|
| usb0.hex | Internal short | Measure ADC baseline with all channels active |
| usb1.hex | Internal test | Check polarity, amplitude, frequency and alignment |
| usb2.hex | Differential simulator | Sweep calibrated signals and source impedance |

Use a standard non-locked Teensy 4.1 reserved for testing. Back up existing work before programming. Load the selected HEX with Teensy Loader. Reset for each run. The firmware waits for the host to open CDC with DTR asserted. Verify 480 Mbit/s enumeration with the host USB tree. A non-high-speed link stops acquisition. Close serial monitors before capture.

From firmware/ after resetting into usb0.hex on a Linux host, substitute the actual device path.

    python3 -m pip install -r requirements.txt
    python3 record_usb.py /dev/ttyACM0 run.bin --seconds 60 --mode 0
    python3 receive.py run.bin
    python3 receive.py --csv run.bin > run.csv

The recorder takes a whole number of nominal frames and validates the file after closing the port. It preserves partial files on failure. The CDC line setting of 115200 does not limit USB throughput. Each 124-byte packet holds ASCII F320, F321 or F322, then little-endian uint32 sequence and 600 MHz detection timestamp, then four 27-byte ADC records with three status bytes and eight big-endian signed 24-bit values each, then little-endian CRC-32 over the first 120 bytes. One second requires 992,000 bytes. Ticks wrap every 7.16 seconds. Use unsigned differences. Sequence wraps after about 6.21 days. CSV omits status bytes. Preserve raw files.

The FIFO holds 128 packets, nominally 16 ms. It attempts two writes per acquisition to recover from short stalls. USB library calls and SPI reads may still block. A sequence gap, bad status, CRC error or timing excursion invalidates a continuous run. The firmware lowers START on detected faults. Pin 16 pulses the result code repeatedly with a long pause between groups. Codes 4–9 denote ID, register, DRDY, interval, status and deadline failures. Code 10 means USB startup failed. Code 11 covers disconnect, write error or full queue, including the expected DTR drop after recording. There is no guaranteed drain on stop. A blocked driver can prevent fault reporting.

## Release tests

1. Inspect bare power circuitry first. With converters absent, verify J6 polarity and rail-to-ground resistance. Test both rails unloaded and with dummy loads. Scope startup and shutdown. Investigate rail interaction and any current limiting before fitting converters.
2. With the ADCs fitted, keep controller pins high impedance until both rails are valid. Prevent clock or logic back-powering through unpowered pins. Confirm 4.75–5.25 V analog and nominal 3.3 V logic at the chips, common ground, correct clock amplitude and stable 2.048 MHz. Check all VCAP1 nodes exceed 1.1 V before the post-startup reset. The firmware waits one second after leaving power-down and cannot measure these voltages. Stop if hardware timing does not satisfy TI Figure 76.
3. Check all four clocks, START setup, data-ready skew and SPI timing at the packages. Probe CS handover and the shared MISO lines. Reject clipping or ringing beyond device limits. Verify the reference, gain and common-mode range before any simulator input.
4. Record usb0 and usb1 with logic traces. Require 4,800,000 consecutive frames and 595,200,000 bytes over a nominal ten-minute test for each mode. Verify actual elapsed time externally. Repeat with usb2 only after fixture review. Compare internal short with a balanced external short at valid common mode. Check noise spectra, gain, phase, channel bleed and alias rejection. Exercise stalls and power cycling. No physical test results are included.

The USB images and firmware are carried forward from Rev F. The GPIO assignments are unchanged. The STM32 files are historical regression artifacts with no direct Rev G socket support. Use only the Teensy USB images on this assembly. The full mock suite was rerun for Rev G. No target execution was performed.

Analysis scripts need Python 3, NumPy and Matplotlib. The USB logger also needs pyserial. Run python3 interface.py, python3 test_measure.py and python3 cost.py to regenerate results. The following commands include optional rebuilds of the archived binaries.

## Reproduction and limits

From the project directory with KiCad 10.0.8 and Python 3

    kicad-cli sch erc -o erc.rpt afe32-bench-revG.kicad_sch
    kicad-cli sch export netlist --format kicadxml -o nets.xml afe32-bench-revG.kicad_sch
    kicad-cli pcb drc --refill-zones --schematic-parity -o drc.rpt afe32-bench-revG.kicad_pcb
    python3 verify.py
    python3 parts.py
    cd firmware
    sh build.sh
    T4=/path/to/teensy-packages bash build-usb.sh
    sh test.sh
    cd ..
    python3 audit.py

The STM32 build requires Zig 0.13.0 on PATH. For USB use Linux x86-64, PJRC 1.61.0 and its GCC 11.3.1 package. firmware/toolchain.txt records both archive URLs and SHA-256 digests. Verify and extract both archives under T4 so it contains avr and tools. The SPI source and notices are under third-party. Tests require GCC, G++ and Python. test_usb.cpp compiles the USB application against mock GPIO, SPI, timing and CDC implementations. It covers 100,000 packets per mode and tests stalls, rollover, overflow, link speed and sequence integrity. Tests do not time the real core or check physical enumeration. verify.py expands the inherited Rev B wiring table, adds the input networks, four clock branches, host and power pin expectations and compares every pin to the new netlist. It does not prove analog operation. ERC defaults and ignored checks appear in erc.rpt. Firmware tests substitute a software device model for board.c, exercising acquisition logic, error handling and decoder behavior. They do not execute the peripheral driver or establish actual sampling speed.

## Primary references

- [TI ADS1299 SBAS499C](https://www.ti.com/lit/ds/symlink/ads1299.pdf) • pin functions, supply currents, SPI, register map, Figures 76–77.
- [Analog Devices LT1763](https://www.analog.com/media/en/technical-documentation/data-sheets/1763fh.pdf) • S8 fixed pinout, sense, bypass and stability.
- [ST UM2407](https://www.st.com/resource/en/user_manual/um2407-stm32h7-nucleo144-boards-mb1364-stmicroelectronics.pdf) • MB1364 connectors.
- [ST RM0433](https://www.st.com/resource/en/reference_manual/rm0433-stm32h742-stm32h743753-and-stm32h750-value-line-advanced-armbased-32bit-mcus-stmicroelectronics.pdf) and [ST H743 definitions](https://github.com/STMicroelectronics/cmsis-device-h7/blob/master/Include/stm32h743xx.h) • startup, clocks, GPIO and SPI.

- [Nexperia BAV199](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf) • series diode pinning, reverse leakage and capacitance.
- [TI SN74LVC125A](https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf) • output enables, package and switching characteristics.
- [Abracon ASEM1 candidate listing](https://www.digikey.com/en/products/detail/abracon-llc/ASEM1-2-048MHZ-E/29263837) • check the exact ordered option and recommended pads before assembly.
- [ST H743 data sheet](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) • PD1 AF8. [ST HAL definitions](https://github.com/STMicroelectronics/stm32h7xx-hal-driver/tree/master/Inc) • UART4 clock selection and DMA request mapping.

- [PJRC Teensy 4.1](https://www.pjrc.com/store/teensy41.html) • USB speed, power and pinout.
- [Analog Devices EVAL-ADuM4166](https://www.analog.com/en/resources/evaluation-hardware-and-software/evaluation-boards-kits/eval-adum4166.html) • high-speed evaluation setup and downstream power.
