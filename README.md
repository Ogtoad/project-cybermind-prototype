# Project Cybermind Prototype

Can a cervical surface array distinguish intended limb movements before measurable muscle contraction? The experiment needs separate controls for motor imagery, near-threshold effort, attention, motion, and subtle EMG. Successful classification alone would leave the neural source unresolved.

**Electronic phantom only. Never connect this prototype to a person or animal.** The USB host, power and signal circuits share ground. Fabrication remains on hold. No isolation qualification, physical validation, human recordings or trained classifier are included.

## Current baseline • 19 December 2026

[Rev M engineering record](RevM/README.md) documents five hardware problems, changes and acceptance tests. It includes a [receiver](RevM/receiver/AFE48-M.kicad_pro), [digital interposer](RevM/guard/Guard-M.kicad_pro), [assembly drawing](RevM/mechanical/assembly.pdf) and [M firmware](RevM/firmware/). Both boards are on hold for review. The M stack requires its own recorder and leaves the optional event headers disconnected.

[Rev L](RevL/README.md) adds the earlier firmware, a six-via PCB candidate, ngspice models, synthetic injection and bench checks. Generate the L board separately. J2 manufacturing plots remain historical.

[J2 design review](RevJ2/AFE48-J2-review.pdf) and [J2 release checks](RevJ2/README.md) cover the receiver. [Rev K](RevK/README.md) adds Teensy 4.1 firmware, a binary recorder, replay and fault tests for that board. Start with the simulator below. Nominal rates are build settings. Hardware throughput and noise remain unmeasured.

```sh
cd RevK
bash tests/run.sh
python3 host/cybermind.py simulate demo.cmk --frames 2000
python3 host/cybermind.py replay demo.cmk --csv demo.csv
```

## Design files

| Area | Resources |
|---|---|
| Scientific background | [Motor imagery assessment](research/AFE32-motor-imagery-research.md) · [Research sources](research/neural-connectivity-research-sources.md) · [FreeEEG32 comparison](research/freeeeg32-esg-comparison.md) |
| Receiver | [KiCad 10 project](RevJ2/cad/AFE48-J2.kicad_pro) · [schematic](RevJ2/AFE48-J2.pdf) · [parts](RevJ2/bom.csv) · [cost assumptions and model](RevJ2/cost/README.md) |
| Connectivity | [48 channels](RevJ2/channels.csv) · [controller](RevJ2/sockets.csv) · [enclosure and cables](RevJ2/mechanical/assembly.md) |
| Verification | [Firmware results](RevK/verification.txt) · [CAD checks](RevJ2/verification.txt) · [ground returns](RevJ2/returns.csv) |
| Bench fixtures | [Rev H simulator, array and analysis](RevH/) · [J2 harness](RevJ2/harness.csv) |

## History

[Rev A](RevA/) · [B](RevB/) · [C](RevC/) · [D](RevD/) · [E](RevE/) · [F](RevF/) · [G](RevG/) · [H](RevH/) · [I](RevI/) · [J0](RevJ0/) · [J1](RevJ1/) · [J2](RevJ2/) · [K](RevK/) · [L](RevL/) · [M](RevM/)

These are recovered design snapshots in one import. Older wiring, firmware, cost estimates and manufacturing plots apply only to their own revisions. Use the J2 harness drawings for the present board. Archived [generation scripts](tools/history/) preserve design decisions and may depend on temporary files, specific tool versions and working directories. Some overwrite designs. Run only on disposable copies. Historical Rev E text fragments are in research/front.md and research/live.md.

See [NOTICE.md](NOTICE.md) for provenance. Use `sha256sum -c SHA256SUMS` at the repository root on an unmodified Linux checkout.
