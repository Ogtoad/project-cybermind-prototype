# Rev L • Bench validation of the J2 receiver

**Status: simulation and software checks complete. Fabrication on hold. Use electronic phantoms only. Never connect this board to a person or animal.** The USB host, receiver and phantom can share ground. No physical tests, qualified isolation, physiological data or scientific inferences are included.

The baseline is [J2](../RevJ2/README.md) with six ADS1299 devices and a Teensy 4.1. [L firmware](firmware/main.cpp) retains [K's CMK1 format and recording tools](../RevK/README.md). Historical J2 Gerbers do **not** contain the L stitching changes.

## Reproduce the checks

Run from RevL in a clean checkout. Use Python 3.12 with NumPy 2.3.5, ngspice 44.2, KiCad CLI 10.0.8 with matching footprint libraries, Bash and g++ with C++17 on little-endian Linux. Keep Python assertions enabled. Generated boards, binaries and sample data stay in build/. The scripts replace generated files there. Save edits outside that folder.

```sh
python3 electrical.py
python3 board.py
python3 readiness.py
bash test.sh
python3 -B bench.py build/leak-2000.cmk --tone 1 73 100
```

For ARM builds, set T4 to an absolute path containing the [pinned PJRC toolchain](../RevK/firmware/toolchain.txt). On first use only, point T4 at a new directory and run the K bootstrap. See [K build dependencies](../RevK/README.md).

```sh
export T4="$PWD/.toolchain"
bash ../RevK/firmware/bootstrap.sh
bash test.sh
```

The build imports the K CRC, mocks and build recipe, applies L test changes in build/K and compiles firmware/main.cpp. Generated images are build/K/build/afe48-RATE-MODE.hex. Mode 0 is internal short, 1 internal test, 2 external phantom. Use L sources for new builds. The K snapshot remains unchanged.

## L1 • Input model

[electrical.py](electrical.py) checks all 96 signal legs against the J2 XML, including series order, diode pin orientation, differential capacitor and converter pin. The [ngspice decks](spice/) sweep differential and common-mode drive at 241 points from 1 Hz to 1 MHz. The complex voltage from each sweep must agree with a separate Thevenin reduction within 1e-8 V/V. This verifies implementation consistency. Actual component and cable values still need measurement.

The model uses a resistive source per leg, assumed 100 pF loom, 2.2 kΩ, assumed 4 pF combined clamp capacitance, 1 kΩ, assumed 10 pF input and a 2.2 nF differential bridge. Source pairs in ohms are 100/100, 5000/5000, 5000/10000 and 10000/10000. Perfectly balanced cases cancel common mode by construction. The unequal pair converts 10 mV peak at 50 Hz into about **1.79 µV peak** before decimation. Measure loom capacitance, leakage and imbalance on the actual assemblies. The shared H2 reference, interchannel loading, tolerances and electrode polarization are outside this model.

[Analog transfer](results/analog.csv) includes the sinc³ magnitude at each rate. NaN marks frequencies at or above Nyquist. At 500 Hz with 5 kΩ per leg the combined amplitude ratios are 0.725, 0.919 and 0.975 respectively. Use 2 kS/s for bring-up. Compare 4 and 8 kS/s with a calibrated sweep before selecting a wideband setting.

[DC clamp sweep](results/clamps.csv) uses generic diodes, 1 GΩ input and ideal sink rails. A simulated 2.5 V drive against a disabled 0 V rail routes about 0.77 mA into that rail on one leg. This flags a backfeed path. It cannot predict actual rail rise, transient survival or safe limits. Keep the phantom disabled whenever receiver rails are absent. Review an interlock before hardware release. Do not reproduce the fault sweep on the receiver.

## L2 • Noise budget

[Noise model](results/noise.csv) integrates series resistance noise at 300 K through a lumped differential RC and sinc³ response from DC through 512 kHz. The root-sum-square estimate includes TI's gain-24 input-short typical noise once. The conversion assumes a 4.5 V reference and 22.35 nV per code. No extra quantization term is added. See [TI ADS1299, pp. 12, 17, 24–25 and 40](https://www.ti.com/lit/ds/symlink/ads1299.pdf) for timing, input noise, modulator and command decoding.

| Samples/s | Board resistors | 5 kΩ per source leg | Converter | Combined |
|---:|---:|---:|---:|---:|
| 2,000 | 0.240 | 0.300 | 0.400 | 0.555 |
| 4,000 | 0.336 | 0.420 | 0.560 | 0.776 |
| 8,000 | 0.456 | 0.569 | 0.800 | 1.082 |

All noise figures are input-referred µV RMS over the respective modeled bandwidths. A fixed-band comparison requires matching the output filters. This screen omits pickup, supply and reference coupling, clamp current noise, source excess noise, drift and out-of-band folding around the modulator. Use separate internal short, terminated connector and full loom records to isolate added noise.

## L3 • PCB and timing

[board.py](board.py) generates an editable KiCad project in build/cad/ with six 0.55 mm ground vias drilled at 0.30 mm. It retains J2 filenames to keep schematic links intact. Open the [saved L candidate](candidate/AFE48-J2.kicad_pro) or recreate it in build/cad/. Both L copies have the extra stitches. One stitch serves RESET and SCLK_A. CS5 exceeded the 3 mm screen by less than a nanometre in the stored coordinates, an artifact of numeric precision.

[All 161 transitions](results/returns.csv) now have a ground via within 3 mm, down from a maximum of 3.354 mm. [KiCad DRC](results/drc.rpt) passed after zone refill and schematic parity checking. Five inherited categories remain ignored, including courtyard and footprint checks. Inspect the planes, antipads, drill registration and actual return currents. XY proximity alone cannot establish continuity.

[Clock simulations](results/clocks.csv) assume an ideal 3.3 V pulse with 1 ns edges, 17 Ω driver, lossless 50 Ω line, 6 ps/mm and 8 pF load. The baseline 33 Ω exactly matches this assumed line when combined with 17 Ω. Retain the 33 Ω footprint and test 22/33/47 Ω at the receiver pins. The model excludes driver nonlinearity, vias, loads on SPI branches and real stackup variation.

[Timing screen](results/timing.csv) uses the pinned PJRC SPI.cpp and SPI.h divider model with 720 MHz divided by three and divisor capped at 257. K's 500 kHz request therefore implies about 934 kHz. L requests a realizable 1 MHz for setup. An 8 µs byte exceeds four 2.048 MHz cycles (1.953 µs). At 15 MHz the half-cycle less 17 ns ADC delay and the two total trace-length proxies leaves about 13.6 ns on bus B before MCU setup, skew, edge distortion or loading. Confirm sampling position and actual delays at the pins. Total branched copper length is a screening proxy.

Three simultaneous DMA pairs take 43.2 µs of wire time plus select delays and assumed 10 µs overhead. At 8 kS/s the scenario leaves 56.05 µs after a 6 µs reserve. Measure MARK and DRDY with both buses active. Rev K's 228-byte framing requires 1.824 MB/s at 8 kS/s and 3.2832 GB per 30 minutes plus one terminal frame. The 256-frame queue covers at most 32 ms there.

## L4 and L5 • Synthetic injection and bench tools

[bench.py](bench.py) synthesizes 48 distinct 100 µV peak tones from 73–308 Hz, modeled analog response and sinc magnitude, a 50 Hz common-mode artifact and seeded converter-noise samples. This test uses converter noise only. The digital phase delay is omitted. [Injection](firmware/inject.cpp) runs the L firmware against mock SPI devices, including the real bank order, frame assembly, CRC, USB mock and K decoder. No biological waveform models are needed for these tests.

[Recovery](results/recovery.csv) verifies every ADC code, event count, 10 ms marker spacing, tone amplitude, phase and residual noise. Maximum absolute amplitude error was 0.040 µV peak and phase error 0.020° rounded upward across 144 cases. Leakage in this table is the synthetic noise floor at the other tags. A separate channel 1 to 48 test injects −40 dBc and checks recovery within 0.05 dB. These numbers characterize the test harness only.

The K stop path could emit a clean terminal before checking pending faults. L processes a pending conversion or waits for its deadline. Regression cases cover duplicate trigger, duplicate DRDY, partial bank, malformed ADC status, interval slip and clean stop. [Test log](results/verification.txt) covers nine native configurations, 360,000 baseline frames, 15 scenarios per build, fragmented transport and nine linked ARM images in rate-major order. Real interrupt races, cache coherency and sustained USB rates need hardware validation.

After J2 power review and authorized bench bring-up, capture with the K recorder. Use a new filename per run. Reset between sessions. For an existing recording run the following commands as applicable.

```sh
python3 -B bench.py ../recordings/short.cmk --seconds 1800
python3 -B bench.py ../recordings/drive.cmk --tone 1 73 100
```

The first checks the entire stream and minimum duration. The second requires external mode and assumes a coherent 73 Hz tone of 100 µV peak on channel 1 for the first second, with all other channels terminated. Phase is relative to the first block's cosine. Align the generator and characterize drift before interpreting gain or phase. The summary reports ISR spread and pairs each display edge to the last unmatched trigger. It cannot prove hardware sync. Exact endpoint codes cause rejection. Archive raw captures outside Git.

## L6 • Manufacturing decision

[Cost reconciliation](results/cost.csv) matches 552 placements to the J2 BOM and [historical price inputs](../RevJ2/cost/README.md). One complete kit is estimated at 13,849 SEK excluding VAT, bench instruments, fixture, qualification and yield losses. Six ADS1299s account for 5,976 SEK. Postpone 535 SEK for the housing and hardware set until fit checks. Verify the controller SKU includes the module and correct headers. Confirm connector samples, oscillator availability, capacitor bias derating, diode and fuse land patterns and assembly quotes before ordering.

| Hold point | Evidence required to proceed |
|---|---|
| Before fabrication | Review boot pin drive and unpowered rail injection. Resolve power-good or isolation needs. Review six-layer stackup, plane clearances, footprint exceptions, cable mating and DFM. Regenerate and independently compare L CAM, drills and placements. |
| Before fitting the full set of looms | Validate the power coupon, then all rails and VCAP1 timing, reset, clock startup, DOUT contention and USB loss. Stop on backfeed, unsafe rail levels or thermal anomalies. |
| Before raising rate | Start at 2 kS/s. Require 30 minutes per rate with valid terminal, no missed frames or CRC/status faults, ≤2 µs observed spread, and independent scope confirmation. Inspect noise spectra, gain, channel ordering and crosstalk at each rate. |
| Before a batch | Obtain measured acceptance limits, thermal results and a signed-off first article. Review one complete assembly and loom set before volume pricing. |

These are engineering review gates. No human-use clearance is implied.
