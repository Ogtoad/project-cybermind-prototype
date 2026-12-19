# AFE40 • Rev I0 | 32 + 8 acquisition and feedback

18 December 2026 • Architecture and schematic review • Phantom only

**Do not attach to anyone.** The USB controller, lab source, auxiliary I/O and receiver share ground. There is no patient isolation or validated patient protection. This design provides visual feedback on a host. No electrical feedback to electrodes. Hold fabrication until the Rev J reviews below.

Open cad/AFE40-I.kicad_pro in KiCad 10 or read AFE40-I.pdf. The PDF is the receiver schematic. H2 contains the unchanged Rev H rigid phantom coupon, the only PCB included. Do not send the 32-channel Rev G board to fabrication for this design. No receiver layout, Gerbers, sensor conditioning circuits or new embedded firmware are included.

![Architecture](loop.svg)

## Interface contract

The five banks use ADS1299IPAG in standard multiple-readback mode with independent selects. All 40 channels convert together. Readout order is independent of sample time. The former bank 3 EEG and bank 4 auxiliary labels are retired. U5 and U6 regulate the rails, U7 distributes the clock and U8 is ADC number five. Use sockets.csv in place of the old harness GPIO table. Controller module, USB cable, bench supply, harness, motion and force devices and optical detector are external to bom.csv. J9/J10 part numbers remain open.

| Bank | Port | Channels | SPI | CS / DRDY Teensy pins |
|---|---|---|---|---|
| U1 | J1 | 1–8 | A | 5 / 7 |
| U2 | J2 | 9–16 | A | 6 / 8 |
| U3 | J3 | 17–24 | B | 9 / 14 |
| U4 | J4 | 25–32 | B | 10 / 15 |
| U8 | J8 | 33–40 | B | 17 / 20 |

### Interchangeable passive modules

Receiver J1–4 and J8 are the same 2 × 9 2.54 mm pattern. Local k = 1…8 uses pin 2k−1 for P and 2k for N. Pins 17 and 18 are receiver ground. Use a straight-through pin-numbered harness with positions 17/18 omitted at both ends. Never bridge these to REF. H2 connects all N pins to the single TP33 reference. Never drive these pins with independent outputs while H2 is present. For a differential phantom substitute independent pairs. J8 always uses separate pairs. Define all simulator input common modes within the PGA range. Reference is a signal conductor.

H2 maps column c and row r to 8(c−1)+r, in PCB top-view millimeters per channels.csv. Grid pitch 10 mm, pads 4 mm. Retain the physical origin and record orientation, fixture serial, lead order, reference mode and a hash of the manifest per run. A narrower or staggered module can change coordinates without firmware changes. Supply a new map and validate it with a walking one-channel phantom pattern. No automatic module detection. The inherited headers are unkeyed. Before powering, check continuity, pin 1, polarity and bank identity. Require a polarized harness or mechanically indexed carrier in Rev J. Swap only with USB, lab power and simulator off.

Proposed J8 roles in order are left/right target EMG, left/right antagonist EMG, left/right neck EMG, ECG and terminated noise witness. These are simulator labels. Keep control channels separate from eventual cervical features. The inherited input circuit has 2.2 kΩ series resistance, BAV199 clamp junction, another 1 kΩ per leg and 2.2 nF differential. Recheck source-dependent rolloff, leakage, clipping and gain on both signal classes. No claim of physiological sensitivity.

### Event and sensor headers

| Header | Pins | Contract |
|---|---|---|
| J9 | 1 in, 3 out, 5 in | External trigger → GPIO21, marker ← GPIO22, optical display edge → GPIO23 |
| J9 | 2,4,6 | Bench return |
| J10 | 1,2 | SDA18, SCL19 with one external pull-up pair to controller 3.3 V |
| J10 | 4,5 | IMU interrupt → GPIO24, force converter ready → GPIO25 |
| J10 | 3,6 | Bench return |

Raw 3.3 V logic only. Neither header supplies power. Use external compatible, conditioned signals, defined idle levels and common bench ground. No direct photodiode, load cell, 5 V or RS-232 connection. Verify reset states, series protection, GPIO mux, pull-ups, I²C address compatibility, loading and power sequencing before layout. Sensor boards need their own power and measurement electronics. Target 400 kHz I²C, 200 Hz IMU and 500 Hz force as starting budgets. At 12 and 4 data bytes per sample respectively plus three address/register bytes per transaction, 58,500 clock pulses/s before gaps and retries. Service outside ADC capture. Record sensor sequence, event time and calibrated conversion delay. These streams are asynchronous.

## Acquisition and feedback contract for Rev K

1. Keep outputs high impedance against unpowered rails. Verify power, external clock and TI startup/reset conditions. Hold START low, issue SDATAC to each part separately at 500 kHz mode 1. Read IDs, program identical rate, external clock selection via CLKSEL pull-downs, independent readback, internal references and per-bank gain. Disable bias drive, SRB and lead-off. Verify registers and log their image. Arm RDATAC individually before common START. Observe command delays and discard unsettled conversions per TI.
2. Use one monotonic extended hardware timer with target resolution ≤1 µs. Latch five falling DRDY edges before emitting any SCLK. Monitor skew relative to U1 and consecutive periods. Start a new epoch only with exactly one edge per bank. Design targets are ≤2 µs observed edge spread and no duplicate or missing events. Verify timer capture feasibility and ISR jitter against external probes. If software timestamps cannot resolve skew, add a hardware latch before layout release.
3. Read U1,U3,U2,U4,U8 sequentially, mode 1 with DIN zero, one select at a time. Store in U1,U2,U3,U4,U8 order. Preserve three status bytes followed by eight signed 24-bit big-endian samples per device. Check status high nibble 0xC. Keep USB and I²C outside critical acquisition. A 16-frame block at 8 kS/s is 2 ms and 2160 bytes before metadata. Use a bounded ring with high-water counters.
4. Block metadata must carry protocol version, epoch, sequence, first sample index, rate, count, configuration hash, timestamps and per-frame validity/skew plus CRC. Archive raw frames and all trigger edges, even during rejected trials. On timeout, duplicate, corrupt status, overrun or stale host stream, inhibit feedback, mark the gap, stop and resynchronize all five banks. Never silently pair samples across epochs.
5. For bench feedback, inject a known change on one phantom channel. Have the host toggle a visible patch on a threshold crossing. Capture a conditioned detector edge at J9.5 and compare with the source trigger on J9.1 on the same timebase. First calibrate J9.3 to J9.1 with the external driver disconnected. Log event ID, acquisition index, host decision, render request and measured optical onset separately. GPIO markers alone cannot measure screen delay. Keep labels and timing metadata out of the decoder. Freeze feedback mapping per block and log its version for replay.

## Timing, power and release checks

The [TI ADS1299 data sheet](https://www.ti.com/lit/ds/symlink/ads1299.pdf) §§7.6–7.7 and multiple-device section govern this design. At 2.048 MHz the minimum four-clock CS hold is 1.953125 µs. Allow 2.25 µs hold, 0.25 µs setup and 0.5 µs handover per device, plus a shared 10 µs allowance for edge collection and overhead. Each CS remains high beyond two master periods between frames. Five × 216 bits at 15 MHz take 72 µs. Total modeled occupancy is 97 of 125 µs. The 28 µs remainder must cover jitter and the ADC update exclusion interval. At 10 MHz the modeled schedule fails by 8 µs. Start at 2 kS/s. Check actual divider and timing at packages. No throughput guarantee.

Raw ADC bytes including status total 1.08 MB/s at 8 kS/s or 3.888 GB/h before transport overhead. Validate continuous USB, host storage and bounded feedback under load. A 50 ms infrastructure target excludes classifier window length. Measure both infrastructure and full source-to-display delay with median, p95, p99 and max over at least 1,000 transitions.

Using the inherited normal-mode estimates, five ADCs alone draw 35.7 mA on 5 V and 5 mA on 3.3 V. From 7 V the corresponding regulator heat is 71.4 and 18.5 mW. Add driver, oscillator, pull and transient loads. Repeat startup, thermal and noise analysis. Controller powered separately by USB. No hot plug. U7 output B4 now drives R4 and R5 through distinct 33 Ω branches. Place both at the source. Scope all five clocks and START for setup, skew, overshoot and double crossings. If fanout fails, change to a dedicated matched clock distributor before routing release.

| Bench verification | Proposed decision rule |
|---|---|
| Equal-edge fixture across banks | Verify phase and no full-frame slips with identical waveforms. Check skew at the ADC pins independently of firmware. |
| One bank active, others terminated | Quantify leakage into every channel and the common reference. Repeat with IMU, force and USB active. |
| 30 min each at 2, 4 and 8 kS/s | Zero status, sequence, CRC, edge or buffer faults. At 8 kS/s expect 14,400,000 frames. Scope SPI B contention and pin 13 LED loading. |
| Disconnect a simulated ready source or stall transport | Feedback becomes neutral, fault is archived and restart creates a new epoch. |
| Swap H2 for differential fixture | Verify all 40 signs and channel IDs. Reject missing or mirrored manifest. |

These are proposed tests. No physical measurements have been taken. Bench review remains separate from any future human safety qualification.

## Reproduce the checks

Use KiCad 10 with standard symbol and footprint libraries configured. From this directory run

~~~sh
kicad-cli sch erc --exit-code-violations -o erc.txt cad/AFE40-I.kicad_sch
kicad-cli sch export netlist --format kicadxml -o nets.xml cad/AFE40-I.kicad_sch
python3 verify.py
~~~

The script checks BOM references and footprints, net continuity through both series resistors on each leg, pin assignments and the timing arithmetic. It regenerates channels.csv and timing.csv. It cannot certify analog performance, component ratings, PCB layout, firmware or clinical safety. See also the [Teensy 4.1 pin card](https://www.pjrc.com/store/teensy41.html).
