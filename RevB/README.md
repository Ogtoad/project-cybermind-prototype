# AFE8 — ADS1299 bench acquisition core
Revision B0 • 17 December 2026 • Axle brain–spine–muscle research

**Scope: electrical draft for a controlled laboratory simulator only. Never connect this board to a person.** It does not have a patient interface, isolation barrier or validated safety features. Human measurements should use appropriately rated research equipment under a reviewed protocol.

This revision advances the previous 32-channel concept (Rev A0) to a pin-level KiCad circuit for a single eight-channel ADC, with a plan to replicate it after analog testing.

## Files
- `afe8-bench-revB.kicad_sch`: editable electrical schematic with native KiCad symbols, actual wires and nets.
- `afe8-bench-revB.svg`, `schematic-preview.png`: rendered schematic.
- `draft-bom.csv`: component-by-component candidate list with footprints where selected; exact passive manufacturer part numbers and C13 footprint are pending.
- `afe8-bench-revB.xml`: KiCad-exported XML netlist.
- `erc.rpt`: electrical rule check. Zero errors and zero warnings with installed standard KiCad libraries and default enabled checks.
- `intended-pin-nets.csv`, `verify_netlist.py`, `netlist-check.txt`: independent check of exported connectivity against intended assignments. This does not independently validate component choices or electrical performance.

Open in KiCad Schematic Editor. Tested with KiCad 10.0.8. The schematic is a standalone native file and contains cached standard symbols. There is intentionally no board file or Gerber release yet.

## Circuit decisions
- U1: TI ADS1299IPAG, 64-pin TQFP, eight differential channels with simultaneous 24-bit conversion. Package body 10×10 mm; verify TI land-pattern and mechanical drawings before placement.
- Unipolar 5 V analog and 3.3 V logic supplies, with common ground, from externally regulated, current-limited laboratory sources. No regulator, battery charger, USB or mains circuitry on this core.
- All six analog supply pins and both digital supply pins have intended local bypass capacitors (C1–C10); layout must honor the charge-pump AVDD pin 59/AVSS pin 58 and AVDD1/AVSS1 placement.
- Use internal 4.5 V reference; VREFN is grounded. C11 has nominal 22 µF with at least 10 µF effective capacitance under operating bias; C12 adds high-frequency bypass. C13–C17 support the VCAP pins; choose suitable capacitance, ESR and voltage ratings from the datasheet/reference circuit. C13 footprint is deliberately unresolved.
- CLKSEL pulled low; the host supplies a 2.048 MHz conversion clock. SPI, START, RESET_N, PWDN_N, CS_N and DRDY_N are available at J2. The logic default resistors are preliminary; review the controller power-up state, output loading and sequencing. The four GPIOs are terminated through 10 kΩ resistors. DAISY_IN and RESV1 are grounded.
- SRB1/SRB2, bias pins and reserved/NC pins are not connected in this bench-only design. Disable bias amplifier, shared-reference routing and lead-off excitation in firmware; do not activate them.
- J1 is a generic laboratory simulator connector with eight differential input pairs and ground; **not an electrode connector**. Direct inputs assume a controlled source operating within the ADC input voltage, common-mode and differential-range specifications. Input protection, source impedance, anti-aliasing and EMC networks are intentionally not finalized. Do not connect any real electrodes, uncontrolled external voltages or mains-related test setups.
- Use the ADC's internal test and shorted-input configurations first. When external testing begins, use a qualified laboratory fixture with known common-mode voltage, differential amplitude and source impedance. Unused analog inputs require the datasheet's unused-input treatment (power down channel and tie to AVDD); don't interpret open connectors as a valid recording configuration.

## Provisional quantities
1 × ADS1299IPAG; 12 × 10 kΩ resistors; 17 × capacitors (11 × 1uF, 4 × 100nF, 1 × 22uF, 1 × 100uF); 3 × headers. External test fixture, power, clock and controller are separate equipment and not included in the board BOM.

## Capture design
At a nominal rate of 8,000 samples/s, each device returns 24 status bits and 8×24 data bits, i.e. 216 bits or 27 bytes per conversion. Per-device data payload including status = 216 kB/s (1.728 Mbit/s); the 32-channel, four-device aggregate is 864 kB/s (6.912 Mbit/s), before framing. Select a controller with appropriate 3.3 V SPI and DMA, shared clock/START and sample counters; check the ADS1299 timing constraints and SPI bandwidth against its datasheet. Avoid software-only synchronization of module conversion time.
Host sequencing and register initialization must follow TI Figure 67: stable power and clock, PWDN and RESET sequencing including VCAP1 startup, then register configuration and known test-mode capture. Verify DRDY timing and decoding, channel order, sign extension and saturation flags. This revision does not contain implemented firmware.

## Release gates
1. Compare actual performance of the TI evaluation kit at 4/8/16 kS/s. Benchmark measured noise against the research amplifier at equivalent bandwidth and source impedance. Design may change to a lower-noise AFE if necessary.
2. Select exact capacitor/passive MPNs by effective capacitance/voltage, package and leakage; confirm power-up, input common mode, source protection and host electrical interface. Review C13 capacitor type/land pattern and ADC footprint. Obtain qualified design review before fabricating.
3. Build and verify a laboratory-only PCB with appropriate stackup, local decoupling, short analog routes, return paths, and no exposed body-connection interface; run DRC and independently inspect Gerber/drill alignment before manufacturing.
4. Test initial PCB using simulated inputs only: internal short/test mode, current consumption and supply stability, noise spectral density, channel leakage/crosstalk, common-mode rejection and long-duration frame completeness.
5. For scale-up, use four matched modules and verify shared conversion timing, sample transport and common clock topology. A separate human-use design requires review and independent electrical safety assessment under applicable standards; the bench board must never be repurposed as a patient interface.

## References
- TI ADS1299 datasheet SBAS499C: https://www.ti.com/lit/ds/symlink/ads1299.pdf — pin tables, pages 6–7; §9.3.1.3.1 input common mode; §10.1.1 unused inputs; Figure 67 power-up; Figure 77 unipolar supplies. 
- TI part: https://www.ti.com/product/ADS1299/part-details/ADS1299IPAG
- TI evaluation kit user guide: https://www.ti.com/lit/ug/slau443b/slau443b.pdf — laboratory-only use, reference circuit and BOM.
- BioSemi comparator: https://www.biosemi.com/activetwo_full_specs.htm
- SC10X/U: https://doi.org/10.1016/j.clinph.2025.2110824
- Nierula et al. spinal recording methods/data/code: https://doi.org/10.1371/journal.pbio.3002828
- IEC 60601-1 overview: https://webstore.iec.ch/en/publication/67497

No equipment has been purchased, no performance measurements made, and no PCB or Gerber files have been produced. KiCad ERC only checks schematic rules; it cannot establish physical functionality or human-use safety.
