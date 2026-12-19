# AFE32 • Can a neck array decode imagined movement?

Research decision • 18 December 2026

**Proceed with an offline test.** The intended device should detect a voluntary command from cervical skin potentials during kinesthetic motor imagery (KMI), without external stimulation or overt movement. The stronger scientific claim is that the information comes from the spinal cord. Evaluate those two claims separately. Motor imagery means internally feeling a movement. Attempting to execute it is a separate condition.

## Evidence and limits

- [Gabrieli et al., PLOS Biology, 2025](https://doi.org/10.1371/journal.pbio.3003116) identified a traveling sensory response after peripheral stimulation. This validates surface recording of an incoming, time-locked volley. It gives no amplitude estimate for an imagined outgoing command.
- [Benachour, Syrov and Lebedev, 2026](https://doi.org/10.3389/fncir.2026.1809125) found selective facilitation during right-hand imagery. In experiment 2 the trans-spinal stimulation comparison reached significance for the right finger extensor (p = .02), with two other muscle comparisons at .07 and .16. A change in the response to an imposed pulse may occur without a detectable spontaneous surface waveform. [Yahagi, Shimura and Kasai, 1996](https://pubmed.ncbi.nlm.nih.gov/8873203/) found no spinal change using a wrist flexor H-reflex probe. Different probes and muscles limit direct comparison.
- [Gracia et al., Scientific Data, 2026](https://doi.org/10.1038/s41597-026-07592-7) recorded walking imagery, both stationary and moving, in 14 people across three configurations. Figure 1 documents placement. Experiments 2 and 3 used an 8 × 4 C4-referenced array at 10 mm spacing, 1 mm electrodes and 2 kHz sampling. These match Rev H2 in site geometry only. Experiment 2 has 10 sessions with a lumbar grid. Experiment 3 has five with an additional linear array sampling near the spine and muscles. The paper validates data quality. The extra array is a mixed signal, so a correlation comparison cannot exclude subtle muscle contributions to a decoder.
- [LEGEND](https://pubmed.ncbi.nlm.nih.gov/42348934/) reports 80.50% on a binary EEG imagery benchmark. That score does not estimate cervical-only performance.

## First analysis

[Zenodo recordings](https://zenodo.org/records/19065545) • Published protocol reviewed. Data download was blocked here. No new classifier results.

1. Audit record lengths, timestamps, channel order, reference, subject IDs across configurations and any missing samples. Select experiments 2 and 3, stationary trials 14, 16, 18, 20 and 22 only. At most 75 stationary blocks across 15 sessions. Keep repeated people together.
2. Use equal-duration segments well inside each condition. For example, take rest at 2–5 and 25–28 seconds, imagery at 10–13 and 17–20 seconds. Check against actual cue times. Preserve early and late rest scores separately. Avoid filters spanning transitions. Never give the decoder file names, trial position or time.
3. Fit a small regularized linear model on log band powers and compare with shrinkage covariance features. Benchmark cervical channels alone, motion alone, the additional array alone, and combined models. Check ECG contamination, spatial common mode and sensitivity to excluding high muscle activity windows. Check if cervical features improve held-out prediction beyond nuisance signals.
4. Hold out entire people for generalization and whole trials for within-session calibration. Fit normalization, spatial filters and tuning inside training folds. Report per-person balanced accuracy, participant-level uncertainty and confusion matrices. Chance is 50% for the binary screen. Windows from one block are correlated. Five blocks per session make individual results exploratory.
5. The middle of every block is imagery. A clock alone predicts the label perfectly. Even a held-out participant result can reflect time-dependent drift, anticipation, posture or attention. Compare early versus late rest and inspect performance at shifted boundaries. No offline control fully resolves this design. A positive result justifies a randomized replication. A null result applies to this gait task and montage.

## Decisive follow-up

With an approved human research setup and appropriate isolated recording equipment, compare imagined left-hand opening, imagined right-hand opening and intentional idle. Randomize timing and task order. Counterbalance cue identities, use an identical go signal and include cue-only trials and a nonmotor mental task. Collect separate synchronized scalp EEG, bilateral forearm and neck EMG, ECG and motion as controls. Monitor jaw and eye movements. Keep controls out of the deployed decoder. Freeze the model before a new day with the array reapplied.

Primary endpoint is left versus right on unseen trials with prespecified muscle and movement exclusions. Use trial-level label permutations within randomized runs, repeat the full fitting pipeline, and report uncertainty by participant. Also report three-class balanced accuracy (chance 1/3), missed commands, idle false activations per minute and time to decision in continuous self-paced use. Evaluate EEG and EMG independently and quantify incremental information from the neck. Require reproducibility across days and cue mappings. Source attribution still needs independent physiological evidence, such as a spatial map consistent with a spinal source under alternative references and explicit competing muscle and scalp source models.

Rev H remains phantom-only. The prototype has no verified human isolation. Keep all 32 sites available for the cervical grid when planning auxiliary instrumentation.
