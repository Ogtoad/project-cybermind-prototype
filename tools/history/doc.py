s=open('RevD/README.md').read()
s=s[s.index('## Changes'):].replace('## Changes and interfaces','## Bench interfaces').replace('Rev D','Rev E').replace('revD','revE')
s=s[:s.index('| J7')]+'''| Host output | PD1 on CN11 pin 55 to external 3.3 V UART receiver RX, plus common ground | 12 Mbaud, 8N1. Leave adapter TX and supply disconnected. J7 was removed |
'''+s[s.index('\nChannels'):]
s=s.replace('Estimated regulator','Estimated regulator').replace('Estimates use','The 3.3 V estimate covers only the converters. Add oscillator and driver currents, including line charging, before sizing the rail. Estimates use').replace('135 placements into 13','366 placements into 20').replace('clock source,','12 Mbaud receiver,')
s=s[:s.index('5. Before layout')]+'''5. Run stream0 first. Check actual baud and clock rate, all four DRDY edges, bus contention and DMA completion with a scope or logic analyzer. Record at least ten minutes (about 595 MB). Require no interior CRC, status, sequence or interval faults and no firmware stop. Compare sender count and packet span over a common interval. Repeat with the test signal and fixture. Measure channel bleed, input impedance, noise spectrum, gain, common-mode rejection, clipping, temperature and alias response before interpreting signals.

'''+s[s.index('## Firmware'):]
s=s.replace('three Cortex-M7','six Cortex-M7').replace('No interrupt handlers for external devices, RTOS, DMA, Ethernet or USB stack are installed.','Only the stream builds enable UART DMA. Caches and interrupts stay off.').replace('## Firmware and data','## Burst firmware and common settings').replace('After a complete run','In burst mode, after a complete run')
s=s.replace('    python3 verify.py','    kicad-cli pcb drc --refill-zones --schematic-parity -o drc.rpt afe32-bench-revE.kicad_pcb\n    python3 verify.py').replace('adds host and power','adds the input networks, four clock branches, host and power')
s=s.replace('## Reproduction',open('live.md').read()+'\n## Reproduction')
open('RevE/README.md','w').write(open('front.md').read()+'\n'+s+'''
- [Nexperia BAV199](https://assets.nexperia.com/documents/data-sheet/BAV199.pdf) • series diode pinning, reverse leakage and capacitance.
- [TI SN74LVC125A](https://www.ti.com/lit/ds/symlink/sn74lvc125a.pdf) • output enables, package and switching characteristics.
- [Abracon ASEM1 candidate listing](https://www.digikey.com/en/products/detail/abracon-llc/ASEM1-2-048MHZ-E/29263837) • check the exact ordered option and recommended pads before assembly.
- [ST H743 data sheet](https://www.st.com/resource/en/datasheet/stm32h743zi.pdf) • PD1 AF8. [ST HAL definitions](https://github.com/STMicroelectronics/stm32h7xx-hal-driver/tree/master/Inc) • UART4 clock selection and DMA request mapping.
''')
