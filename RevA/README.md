# Axle — Brain–spine–muscle acquisition system
Rev A0 • engineering concept • 17 December 2026

## Goal
Acquire synchronized EEG, surface electrospinography (ESG), EMG from multiple muscle groups, and ECG reference signals; investigate source separation, coherence, conduction delays, and bidirectional sensorimotor connectivity. Surface recording observes mixtures of volume-conducted potentials; it cannot identify individual fibers directly or establish causality from correlation alone.

This package starts the electronics CAD work. It contains an editable KiCad system-level diagram, rendered preview, procurement candidates, performance budgets and a PCB release plan. It is not a pin-level circuit, approved human-connected device, or manufacturing release.

## Two parallel development paths

**Research:** reproduce established recording geometry and use a research acquisition system rated for the intended human-connected application, with vendor-compatible electrodes and institutional safety and ethics review. BioSemi ActiveTwo is the comparator used in the SC10X/U work; request a configuration quote with compatible interfaces for synchronized ESG, EEG, differential EMG and ECG. Confirm permitted use, channel allocation, isolation and electrode compatibility in writing. Do not mix independent body-connected instruments without a safety assessment.

**Custom electronics:** first evaluate an eight-channel AFE with a signal simulator and dummy impedance. The Texas Instruments ADS1299 evaluation module is explicitly limited to laboratory evaluation; it must never be attached to a person. A custom acquisition board is likewise a bench-only prototype until independently reviewed and validated for the intended application. No stimulation or intentional current injection into a person in this scope.

## Provisional system requirements

| Requirement | Pilot target (not validated) | Scale-up |
|---|---|---|
| ESG | 16 cervical signals | 64, using SC10X/U-compatible electrode geometry |
| EEG | 8 scalp signals | 32 |
| EMG | 6 differential muscle channels | 16 |
| ECG | 2 differential artifact-reference channels | 4 or vendor-supported richer ECG montage |
| Total | 32 acquired signals plus reference/bias as applicable | 116 acquired signals |
| Converter | 24-bit simultaneous sampling | Same or demonstrably equivalent |
| Sample rate | 8 kS/s per channel nominal; characterize 4/8/16 kS/s | 8 kS/s or higher if justified |
| Analysis band | Compare 10–1500 Hz ESG with narrower bands | Preserve raw data before digital filtering |
| Timing | One physical timebase; target measured intermodule timing error <10 µs | Same; calibrate filter delays |
| Storage | Raw integer samples + scale/offset + signal type, units, montage/coordinates, counter, trigger events | Versioned acquisition format; export BIDS where appropriate |

The 16+8+6+2 allocation is an engineering assumption, not a published montage or proof that 16 ESG channels suffice. An EMG or ECG differential channel uses an electrode pair (some acquisition systems derive differentials from referenced recordings instead). The pilot ECG montage is less extensive than the published SC10X/U reference montage and must be validated for artifact removal.

## Analog front-end candidate
TI ADS1299IPAG offers eight individually sampled 24-bit delta-sigma converters, programmable gains, SPI and scalable multiple-device architectures. It supports 250–16,000 samples/s. Its data-rate-dependent noise and dynamic range are decisive; the headline 1 µV peak-to-peak value applies to a 70 Hz bandwidth, not the intended high-bandwidth spinal experiment. A 24-bit word does not mean 24 effective noise-free bits. At 8 kS/s the datasheet gives nominal −3 dB bandwidth about 2.096 kHz. Compare actual PSD and RMS noise with the BioSemi specification of 1.4 µV RMS at 8192 samples/s under its specified low electrode-impedance conditions and full bandwidth. These figures are not directly comparable until bandwidth, source impedance and test conditions are matched.

The ADS1299EEGFE-PDK manual has a complete reference circuit and BOM. The kit's published host software targets older Windows versions; confirm a working evaluation host or documented interface before buying. The kit is not a human-connected solution. No driven bias or lead-off injection is needed for the initial bench design.

Custom PCB blocks to design after AFE selection:
- Input connectors, differential/referential input configurations; provision for protection and impedance matching after requirements review.
- Four eight-channel acquisition groups, with common conversion timing, low-noise reference and local decoupling; assess simultaneous channel alignment.
- Separate clock/reset, low-noise analog and logic power, and logic interface. Exact components/values remain open.
- MCU or FPGA capture with DMA; a common monotonic sample counter, event markers, buffer-overrun detection and integrity checks.
- Physical barriers and interfaces, enclosure, connector keying and safety requirements to be assessed with a biomedical/electrical engineer. Battery power alone does not demonstrate electrical safety.

### Throughput
At 8,000 samples/s and three bytes per channel:
- 32 × 8,000 × 3 = 768,000 bytes/s = 6.144 Mbit/s = 2.765 GB/hour raw.
- 116 × 8,000 × 3 = 2,784,000 bytes/s = 22.272 Mbit/s = 10.022 GB/hour raw.
These are decimal units and exclude headers/status/events. With the ADS1299's 24-bit status word per eight-channel device, a four-device frame has 108 bytes; 8 kHz gives 864,000 bytes/s (6.912 Mbit/s) before transport overhead. Budget headroom and verify continuous streaming without dropped frames.

## Mechanical/measuring interface
Study Mehra et al. Figure 6 for the 76-position textile patch; they recorded 64 ESG channels in their demonstration. Start with a reduced cervical layout informed by both SC10X/U and the Nierula grid, but finalize placement and electrode material with a neurophysiology collaborator. For the first mechanical trial use a torso/neck mannequin only; commercial active electrodes and holders must match the eventual recorder. Build a repeatable indexing template using anatomical landmarks, document x/y positions, patch size, electrode spacing, reference, orientation and electrode impedance. Record ECG and adjacent muscle signals as artifact controls rather than treating all spine electrodes as isolated neural sources.

## Bench verification before spinning a PCB
1. Download Nierula's public datasets and reproduce baseline preprocessing and event-related averages. Establish realistic amplitudes and bandwidth before buying hardware.
2. Connect only calibrated simulated sources to the evaluation system. Compare shorted-input and representative source-impedance PSD, RMS noise, offset headroom, baseline drift, 50 Hz rejection, interchannel crosstalk and bandwidth at 4/8/16 kS/s.
3. Inject known small test signals superposed with larger synthetic ECG/EMG-like artifacts in the simulator. Quantify recovery versus ground truth. Check for saturation and time offset.
4. Verify simultaneous capture, transport, frame integrity and clock drift (including a long-duration recording). Publish test scripts and measurement logs.
5. Freeze component choices only if the measurements support useful ESG signal recovery. Set numerical acceptance limits from measured published responses, rather than inventing a performance guarantee.

## CAD and fabrication deliverables
The enclosed `neuro-acquisition-concept.kicad_sch` is a native editable KiCad block diagram. It uses graphical blocks and intentionally contains no electrical nets, symbols with device pins, or footprints. Verified through a successful KiCad 10.0.8 schematic SVG export and visual inspection.

Future bench-board release:
- Create pin-level KiCad schematic pages for inputs, AFE groups, power/reference, clock/reset, digital capture and connectors; review the manufacturer reference design under its terms.
- Assign exact part numbers and footprints; verify against datasheets; run electrical rule check (ERC) and peer review.
- Define board outline, stackup, impedance, grounding/return paths and constraints. Route PCB; run design-rule check (DRC) and independently inspect layout and manufacturing dimensions.
- Export Gerber layer files (.gbr), drill files (.drl), Gerber job file, BOM, placement/centroid CSV, assembly drawing and board source (.kicad_pcb). Open Gerbers in the viewer, compare layer alignment and holes, then assemble and verify on the bench.
- A human-use revision is a separate release requiring appropriate qualified engineering review, risk analysis, electrical safety testing (IEC 60601-1 and applicable collateral/particular standards), regulatory/ethics determination and verification before any body contact. No clinical or safety certification is claimed here.

Do not order the final semiconductor quantities, design an unreviewed patient connection, or fabricate a board based on the concept diagram. The procurement list distinguishes initial test equipment from deferred selections.

## References
- Mehra et al., SC10X/U (2025): https://doi.org/10.1016/j.clinph.2025.2110824 — physical patch, electrode layout and acquisition methodology. Full text: https://opus.bibliothek.uni-augsburg.de/opus4/frontdoor/deliver/index/docId/123252/file/123252.pdf
- Steele et al., simultaneous EEG/ESG/EMG (2024): https://doi.org/10.1088/1741-2552/ad1782
- Nierula et al., non-invasive multichannel spinal recording (2024): https://doi.org/10.1371/journal.pbio.3002828
  - Data: https://openneuro.org/datasets/ds004388 ; https://openneuro.org/datasets/ds004389 ; https://openneuro.org/datasets/ds005307
  - Code: https://github.com/eippertlab/spinal_sep1 ; https://github.com/eippertlab/spinal_sep2 ; https://github.com/eippertlab/spinal-lep1
- Gabrieli et al., Electrical Spinal Imaging (2025): https://doi.org/10.1371/journal.pbio.3003116
- TI ADS1299: https://www.ti.com/product/ADS1299 ; https://www.ti.com/lit/ds/symlink/ads1299.pdf
- TI evaluation kit: https://www.ti.com/tool/ADS1299EEGFE-PDK ; user guide (including restrictions, circuit and BOM): https://www.ti.com/lit/ug/slau443b/slau443b.pdf
- BioSemi ActiveTwo specs: https://www.biosemi.com/activetwo_full_specs.htm (compare exact hardware revision and channel count at selected sample rate with vendor)
- IEC 60601-1: https://webstore.iec.ch/en/publication/67497
- KiCad fabrication: https://docs.kicad.org/9.0/en/pcbnew/pcbnew.html

Prices, exact source availability, procurement and schedule have not been verified. This is a starting design; no components have been ordered.
