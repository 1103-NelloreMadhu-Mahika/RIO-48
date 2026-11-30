# RIO-48 EEG presentation scripts (Biosemi / NI DAQ)

Scripts that present the 96 IAPS pictures of the RIO-48 set one at a time while sending triggers to a Biosemi system.
Two equivalent versions: PsychoPy (`Expt_IAPS_InOutGroup.py`, serial trigger box) and
Psychtoolbox (`EEG_IAPS_InOutGroup.m`, NI DAQ digital port). Both read the same
`stimulus_list.csv` and write the same output columns.

## Folder contents
- `Expt_IAPS_InOutGroup.py` – PsychoPy version (adapted from Expt_N170.py)
- `EEG_IAPS_InOutGroup.m` – MATLAB/Psychtoolbox version (adapted from EEG_Experiment_Shell.m)
- `stimulus_list.csv` – one row per picture: file name, survey slide, IAPS number, condition, trigger, IAPS norms, mean luminance
- `Stimuli/` – empty in this repository. The scripts expect 96 PNGs here, 1024 x 768 on mid-grey (128,128,128):
  `E<slide>_<iaps>.png` = emotional picture from that survey slide, `N<slide>_<iaps>.png` = its neutral object.
  IAPS pictures cannot be redistributed; see `Stimuli/README.md` for how to rebuild them from a licensed IAPS copy
- `Data/` – one CSV (and .mat) per participant is written here

## Conditions and triggers
| Condition | Code | Survey slides | Trigger (default) |
|---|---|---|---|
| Pleasant / Black people | 1 | 1–12 | slide number |
| Pleasant / White people | 2 | 13–24 | slide number |
| Unpleasant / Black people | 3 | 25–36 | slide number |
| Unpleasant / White people | 4 | 37–48 | slide number |
| Both races shown | 5 | 5, 28, 32, 33, 34 | slide number |
| Neutral objects | 6 | neutral half of each slide | 50 + slide number (51–98) |

Default triggers are unique per picture; map to conditions with `stimulus_list.csv`
(ERPLAB binlister, EEGLAB, MNE). Set `TRIGGER_MODE = 'condition'` to send codes 1–6 instead.
Trigger 100 marks the start of the trial sequence, 101 the end.

## Trial structure and timing
Fixation 1.0–2.0 s (jittered) → picture 2.0 s (trigger at onset) → next trial.
96 trials ≈ 6 minutes with one break halfway. Set `N_REPS = 2` for 192 trials (~12 min),
which gives more trials per condition for ERP averaging.
`COLLECT_RATINGS = True` adds pleasantness and arousal ratings (keys 1–9) after each picture.

## Attention task
The fixation cross turns red on 6 random trials; the participant presses SPACE.
Hits and reaction times are logged (`fix_response`, `fix_rt`).

## Before running
- Python: `pip install psychopy pyserial pandas numpy`; set `TRIGGER_COM`; `EEG = 0` to test without hardware.
- MATLAB: Psychtoolbox installed; `EEG = false` to test; `biosemi = false` for the EGI NetStation branch.
- Both: Escape stops the run and saves partial data.

## Stimulus notes
- Pictures were resized from the IAPS originals (1036 x 784) to 1024 x 768 and placed on grey; no cropping.
- Mean luminance differs between conditions (see `mean_luminance` in `stimulus_list.csv`):
  the Pleasant/Black set is darker on average (74) than the Pleasant/White set (116). For ERP work,
  equalize luminance/contrast across conditions before recording (e.g. the SHINE toolbox in MATLAB),
  or include luminance as a covariate.
- The IAPS norms show the Pleasant/White set is more pleasant than the Pleasant/Black set (7.60 vs 7.05)
  and the Unpleasant/Black set is more arousing than Unpleasant/White (5.69 vs 5.24). Consider rebalancing
  the sets before EEG data collection.
- The late positive potential (LPP, ~400–1000 ms, centro-parietal) is the usual component for IAPS
  valence/arousal effects; the N170 window from the original script is not the target here.
