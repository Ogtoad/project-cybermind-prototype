# AFE32 • Rev H0 | 17 December 2026

**Bench fixtures only. No human or animal connection.** These designs have no validated protective isolation, fault protection or contact materials. No prototype was built or calibrated. The fixture and array are alternative signal sources. Never connect them together at the receiver. The Gerber and drill sets are for engineering review.

## Package

- receiver/ is the preserved Rev G receiver and its test firmware. Keep its original board revision and follow its power and USB checks first. Its budget excludes H1 and H2.
- fixture/ contains H1, a 78 × 92 mm two-layer attenuator and eight impedance pairs. array/ contains H2, an 84 × 106 mm two-layer field sampling board. Open the corresponding .kicad_pro in KiCad 10. Each contains schematic, PDF, PCB, BOM, placement data and CAM-review. Footprint and clearance checks do not qualify analog performance. Review the plots, pin orientation, phantom access, cable fit, grounding, assembly tolerances, mask, stackup and mechanical support with the fabricator. There are no mounting holes. The empty NPTH files are intentional.
- analysis/ contains the waveform generator, small-signal model, geometry analysis, example synthetic recording and predicted output tables. AFE32-RevH-ADC.md gives the converter decision.
- For scripts, run from this directory using Python 3, NumPy and Matplotlib. The receiver recorder also needs pyserial. No special hardware is required for the synthetic examples.

## H1 • Source and attenuation

H1 requires an external synchronized differential waveform source and low-impedance common-mode supply. It has no onboard DAC or oscillator. One board drives the same waveform into eight different loads. Test one receiver bank at a time, or duplicate the fixture four times and check source loading. Terminate idle inputs correctly. The simulator file repeats eight channels four times for software verification only.

| Connector | Pin assignment |
|---|---|
| H1 J1 | 1 DRV_P, 2 DRV_N, 3 buffered VCM, 4 fixture GND |
| H1 J2 | Direct numbered 2×9 cable to one receiver input J1–J4. Pins 2k−1 and 2k are P and N of channel k. Pins 17 and 18 are ground |
| H2 J1–J4 | One straight cable per corresponding receiver input. Pins 17 and 18 are deliberately open on H2 |

Use dedicated floating bench equipment with a defined downstream ground. Verify connector pin 1, ground paths and power sequencing before energizing. Follow receiver/README.md. Never use an analog input as the ground return. Never lift protective earth. Do not drive an unpowered receiver. J1 is a signal input, not a power port. Keep DRV_P and DRV_N centered on the same verified 2.5 V VCM, opposite phase. Confirm both DC levels and actual differential amplitude at J1 under load. A grounded, single-ended source set to zero offset is unsuitable. The VCM plane is separate from ground. With the fixture unloaded each source output sees about 1.26 kΩ. A generator's 50 Ω source resistance or matched-load display can materially change the applied voltage.

Each leg has two cascaded 10 kΩ series / 100 Ω shunt sections returning to VCM. The second loads the first. For an ideal stiff source, the differential open-circuit transfer is 1 / [(1 + 100)² + 100] = 1/10301. The Thevenin resistance of a leg is 100 Ω in parallel with [10 kΩ + (10 kΩ parallel 100 Ω)], about 99.02 Ω. The resistor-only 0.1% corner calculation gives 96.70 to 97.46 µV/V. The nominal table is not a calibration certificate.

| Unloaded target, differential peak | Differential peak at J1 | Each leg peak around VCM |
|---:|---:|---:|
| 1 µV | 10.301 mV | 5.1505 mV |
| 10 µV | 103.01 mV | 51.505 mV |
| 100 µV | 1.0301 V | 515.05 mV |

Use the upper level first to check gain. Verify the source's minimum amplitude, offset accuracy, channel tracking, distortion and noise. The absolute DAC offset and the two legs' common-mode agreement matter. Capacitive feedthrough around a 10,301:1 divider can defeat the nominal ratio. Compare cable routing and shielding at each frequency.

## H1 • Impedance profiles

Each entry is added to the 99.02 Ω per leg. Parallel RC profiles approximate a dispersive contact. They are illustrative test cases. They omit electrochemical DC offsets, motion, skin nonlinearities, distributed tissue paths and constant-phase effects.

| Local channel | P | N |
|---|---|---|
| 1 | Link | Link |
| 2 | 1 kΩ | 1 kΩ |
| 3 | 4.99 kΩ | 4.99 kΩ |
| 4 | 10 kΩ | 10 kΩ |
| 5 | 4.99 kΩ | 10 kΩ |
| 6 | 1 kΩ + (9.09 kΩ ∥ 100 nF) | Same |
| 7 | 1 kΩ + (9.09 kΩ ∥ 10 nF) | Same |
| 8 | Same as 6 | Same as 7 |

RC corners are approximately 175 Hz and 1,751 Hz. For each leg the modeled impedance is 99.02 + Rs + Rp/(1+j2πfRpC) Ω. transfer.csv includes the Rev G series resistance, differential capacitor and ADS1299 digital magnitude. Phase excludes common digital delay. At 500 Hz the simulated channel 1 response to a 10 µV unloaded tone is about 9.80 µV peak. An impedance imbalance alone does not model common-mode pickup. Include cable-to-ground loading and instrument input admittance when evaluating rejection.

## Bench calibration and regression

1. Measure actual resistor ratios and RC impedance with power removed and an appropriate calibrated instrument. Log effective shunt loading, source output impedances and uncertainty. Use calibration.csv for measured results. Keep analytically predicted and observed data separate.
2. With the powered receiver checked and source disabled, establish valid VCM and confirm ground continuity. Check J1 differential drive under load with a suitable instrument. Measure J2 with a calibrated low-noise differential preamplifier or lock-in and independently characterize its input loading. A receiver cannot certify its own calibrator. Record both unloaded and loaded transfer.
3. Sweep 10, 50, 100, 500, 1000 and 1500 Hz. Check channel polarity, residual noise, source-off pickup, clipping, amplitude and phase. Repeat with a deliberately mismatched pair. Do not claim sub-microvolt accuracy from a nominal ratio or a synthetic test. Investigate systematic differences before proceeding to lower amplitudes.
4. Generate the 96 ksample/s cyclic CSV below. Columns are time in seconds and absolute P and N volts. Configure the generator's format explicitly, with no duplicate DC offset, no auto-normalization and no automatic 50 Ω doubling. Verify its output before attachment. The binary file is for testing the decoder. It has no random noise, lead artifacts or measured hardware samples.

    python3 analysis/simulator.py --prefix trial --hz 500 --uv 10
    python3 analysis/simulator.py --capture trial-synthetic.bin --hz 500 --uv 10 --bank 1

Use the Rev G simulator mode usb2.hex only after primary bench checks. For example, a 10-second run on bank 1 uses the commands below. Set the actual port. Use the measured rate and tone frequency for precision fitting. The generator accepts integer Hz. Clock mismatch biases long fits.

    python3 receiver/firmware/record_usb.py /dev/ttyACM0 bench.bin --seconds 10 --mode 2
    python3 analysis/simulator.py --capture bench.bin --hz 500 --uv 10 --bank 1 --rate 8000 > measured.csv

The fit compares the measured response against the nominal unloaded target and predicted attenuation. Phase errors are relative to channel 1 of the chosen bank. The inherited reader validates the complete recording, expects sequence zero and uses the first 20 seconds for fitting. The default 4.5 V reference and gain 24 must be independently verified.

## H2 • High-density spinal field array concept

The front face has 32 exposed 4 mm round PCB pads at 10 mm square pitch. The center span is 30 × 70 mm. TP33 at (42, 97) mm is the shared reference. It is neither protective earth nor digital ground. Use a suitably biased, current-limited laboratory field phantom with individually indexed contacts and a dry interface. Avoid liquid contact, exposed metal bridging and connector contamination. No reference driver, bias generator, shield or skin-contact electrode material is included. This rigid test coupon cannot be used as a wearable electrode array.

Viewed from the front with H2 at the top, columns run left to right J1, J2, J3, J4. Channels increase downward, eight per column. Match socket labels rather than physical proximity. All negative leads connect to TP33 on H2. Never attach these outputs to independently driven H1 negatives. Ensure a controlled common-mode path via the phantom fixture. A common reference's impedance and noise affect every channel. Verify its loading and test channel leakage by exciting a single site on a dedicated phantom with all other sites held at defined potentials. Full mapping consumes all 32 channels. The previous mixed EEG/ESG/EMG/ECG allocation cannot run simultaneously.

The [human multichannel ESG study](https://pmc.ncbi.nlm.nih.gov/articles/PMC11527246/) used 39 spinal electrodes, a distinct reference and 10 kS/s acquisition. [Electrical Spinal Imaging](https://pmc.ncbi.nlm.nih.gov/articles/pmid/41296810/) describes seven columns with 7.5 mm transverse spacing and 30 mm longitudinal spacing. [SC10-X/U](https://www.biorxiv.org/content/10.1101/2024.10.23.619533v1) uses proportional landmarks. The regular square grid is our engineering choice for testing indexing and spatial sampling. It does not reproduce those systems or establish 10 mm physiological resolution. A conformable research interface would require a separately developed contact system, impedance and motion characterization, reference and isolation design and independent safety review.

    python3 analysis/field.py --prefix demo
    python3 analysis/field.py --capture phantom.bin --hz 500 --prefix observed

The first command generates an arbitrary mathematical field. The second expects a single-frequency F322 phantom recording. The two maps show single-site tone peaks and complex adjacent-row differences before taking magnitude. A uniform reference cancels in ideal subtraction. Gain and phase mismatch limit rejection. No localization, conduction velocity or neural source inference follows from these maps.

## Reproduction and limits

Run python3 analysis/network.py to compare pin assignments against exported XML and solve all eight channels at 11 frequencies. The analytic and nodal calculations share ideal component assumptions. A zero-ohm jumper is represented by 0.1 mΩ in the nodal model. The geometric plots use the routed segment and pad exports and omit pours. Recreate them with python3 analysis/preview.py. Use KiCad for actual copper. Verify the ERC and DRC reports including ignored checks. Independently review assembled polarity, low-level thermal EMFs, noise floor, parasitic coupling and CAM before any order. The receiver directory's prior manufacturing budget does not include these additional fixtures or instrumentation.
