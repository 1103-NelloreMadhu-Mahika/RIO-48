"""
Expt_IAPS_InOutGroup.py
=======================
EEG version of the "Racial In-group vs Out-group bias" survey (IRB 2487688-1).

Presents the 96 IAPS pictures used in the survey (48 emotional + 48 neutral),
one picture per trial, in random order, sending a trigger to the Biosemi system
at picture onset. Adapted from Expt_N170.py (PsychoPy + pyserial trigger box).
Pictures are in Stimuli/ as 1024x768 PNGs on a mid-grey background
(E<slide>_<iaps>.png = emotional, N<slide>_<iaps>.png = neutral).

Design (from stimulus_list.csv)
-------------------------------
    Pleasant   / Black people   condition_code 1   (survey slides 1-12)
    Pleasant   / White people   condition_code 2   (slides 13-24)
    Unpleasant / Black people   condition_code 3   (slides 25-36)
    Unpleasant / White people   condition_code 4   (slides 37-48)
    Both races shown            condition_code 5   (slides 5, 28, 32, 33, 34)
    Neutral objects             condition_code 6   (the 48 neutral pictures)

Triggers
--------
One trigger per trial, sent at picture onset. By default the trigger value is
unique per picture: emotional = survey slide number (1-48), neutral = 50 + slide
number (51-98), so the condition can be recovered from stimulus_list.csv (ERPLAB
binlister, EEGLAB, MNE, etc.). Set TRIGGER_MODE = 'condition' to send the
condition code (1-6) instead.

Trial structure
---------------
    fixation (ISI, jittered)  ->  slide (STIM_TIME s, trigger at onset)
    ->  optional self-report (pleasantness, arousal; keys 1-9)  ->  next trial

Every trial is logged to Data/<SubjectID>_<date>.csv with onset time, slide,
condition, trigger value and any ratings.

Requirements: psychopy, pyserial, numpy, pandas.
"""

# =====================
# IMPORT MODULES
# =====================
import os
from datetime import datetime
import numpy as np
import pandas as pd
from psychopy import core, gui, visual, event, monitors

# %% USER SETTINGS -------------------------------------------------------------
SMALL_MONITOR = 1          # 0 = full screen, 1 = windowed (debugging)
MONITOR_NAME = 'testMonitor'   # e.g. 'DisplayPlusPlus' if calibrated

# Timing
STIM_TIME = 2.0            # seconds each slide stays on screen (LPP studies: 1-6 s)
ISI_JITTER = np.linspace(1.0, 2.0, 5)   # fixation-only interval, randomly chosen per trial
N_REPS = 1                 # repetitions of the 96 pictures (1 rep = 96 trials, ~6 min at 2 s + 1.5 s)
BREAK_EVERY = 48           # offer a rest break every N trials (0 = no breaks)

# Attention task: fixation cross occasionally turns red; participant presses SPACE
N_FIX_CHANGES = 6
FIX_COLOR_BASE = (-1, -1, -1)   # black fixation cross on the grey background
FIX_COLOR_CHANGE = (1, -1, -1)

# Self-report after each slide (mirrors the survey's SAM pleasantness + arousal items)
COLLECT_RATINGS = False    # True = ask pleasantness & arousal (keys 1-9) after every slide
RATING_TIMEOUT = 6.0       # seconds allowed per rating

# Image display size (pixels). Stimuli are 1024 x 768 (4:3); keep that aspect ratio.
IMG_SIZE = (1024, 768)
BG_COLOR = (0, 0, 0)      # PsychoPy -1..1 scale: 0 = mid grey (128,128,128), matches the picture background

# EEG triggering
EEG = 1                    # 0 = off (no serial port needed), 1 = on
TRIGGER_MODE = 'slide'     # 'slide' = unique per picture (1-48 emotional, 51-98 neutral); 'condition' = code 1-6
TRIGGER_COM = 'COM3'       # check with: python -m serial.tools.list_ports
TRIGGER_PULSE = 0.005      # seconds the trigger line is held high before reset
BLOCK_START_TRIGGER = 100  # sent once at the start of the trial sequence
BLOCK_END_TRIGGER = 101    # sent once at the end

# %% TRIGGER PORT ------------------------------------------------------------
ser = None
if EEG:
    import serial
    ser = serial.Serial(TRIGGER_COM, baudrate=115200, bytesize=8, stopbits=1,
                        parity=serial.PARITY_NONE)


def send_trigger(code):
    """Send one trigger byte to the Biosemi trigger box, then reset to 0."""
    if not EEG or ser is None:
        return
    code = int(code)
    if not 1 <= code <= 255:
        raise ValueError('Trigger code must be 1-255, got %s' % code)
    ser.write(bytes([code]))
    core.wait(TRIGGER_PULSE)
    ser.write(bytes([0]))


# %% PATHS ---------------------------------------------------------------------
BASE_PATH = os.path.dirname(os.path.abspath(__file__))
STIM_PATH = os.path.join(BASE_PATH, 'Stimuli')
DATA_PATH = os.path.join(BASE_PATH, 'Data')
KEY_FILE = os.path.join(BASE_PATH, 'stimulus_list.csv')
os.makedirs(DATA_PATH, exist_ok=True)
if not os.path.isdir(STIM_PATH):
    raise Exception('Could not find the Stimuli folder: %s' % STIM_PATH)
if not os.path.isfile(KEY_FILE):
    raise Exception('Could not find stimulus_list.csv: %s' % KEY_FILE)

# %% PARTICIPANT INFO ----------------------------------------------------------
subj = {'SubjectID': '', 'ParticipantRace': ['Black', 'White', 'Other'],
        'Experiment': 'IAPS_InOutGroup'}
dlg = gui.DlgFromDict(dictionary=subj, order=['SubjectID', 'ParticipantRace', 'Experiment'])
if not dlg.OK:
    core.quit()
now = datetime.now()
out_file = '%s_%s.csv' % (subj['SubjectID'], now.strftime('%Y-%m-%d_%H%M'))
out_path = os.path.join(DATA_PATH, out_file)

# %% BUILD TRIAL LIST ----------------------------------------------------------
key = pd.read_csv(KEY_FILE)
missing = [f for f in key['filename'] if not os.path.isfile(os.path.join(STIM_PATH, f))]
if missing:
    raise Exception('Missing stimulus files: %s' % missing)

if TRIGGER_MODE == 'condition':
    key['trigger'] = key['condition_code']   # otherwise use the unique per-picture trigger in the file

trials = pd.concat([key] * N_REPS, ignore_index=True)
trials['rep'] = np.repeat(np.arange(1, N_REPS + 1), len(key))
trials = trials.sample(frac=1).reset_index(drop=True)      # randomise order
# Avoid the same picture twice in a row across the rep boundary
for i in range(1, len(trials)):
    if trials.loc[i, 'filename'] == trials.loc[i - 1, 'filename']:
        j = (i + 1) % len(trials)
        trials.iloc[[i, j]] = trials.iloc[[j, i]].values
trials['trial'] = np.arange(1, len(trials) + 1)
trials['isi'] = ISI_JITTER[np.random.randint(len(ISI_JITTER), size=len(trials))]
trials['fix_change'] = False
trials.loc[np.random.choice(len(trials), N_FIX_CHANGES, replace=False), 'fix_change'] = True
for c in ['onset_time', 'fix_response', 'fix_rt', 'pleasantness', 'arousal']:
    trials[c] = np.nan

# %% PSYCHOPY SETUP ------------------------------------------------------------
mon = monitors.Monitor(MONITOR_NAME)
if SMALL_MONITOR:
    win = visual.Window(monitor=mon, size=(1200, 900), color=BG_COLOR, units='pix')
else:
    win = visual.Window(monitor=mon, fullscr=True, color=BG_COLOR, units='pix')

fixation = visual.TextStim(win, text='+', color=FIX_COLOR_BASE, height=40)
img = visual.ImageStim(win, size=IMG_SIZE)
msg = visual.TextStim(win, text='', color=(-1, -1, -1), height=28, wrapWidth=900)

RATING_TXT = {
    'pleasantness': 'How PLEASANT did that picture make you feel?\n\n'
                    '1 = very unpleasant        9 = very pleasant\n\n(press 1-9)',
    'arousal': 'How AROUSED or activated did that picture make you feel?\n\n'
               '1 = very calm        9 = very excited\n\n(press 1-9)',
}
RATING_KEYS = [str(k) for k in range(1, 10)] + ['num_%d' % k for k in range(1, 10)]


def show_message(text, keys=('space',), wait=True):
    msg.text = text
    msg.draw()
    win.flip()
    if wait:
        event.waitKeys(keyList=list(keys) + ['escape'])


def get_rating(which):
    msg.text = RATING_TXT[which]
    msg.draw()
    win.flip()
    keys = event.waitKeys(maxWait=RATING_TIMEOUT, keyList=RATING_KEYS + ['escape'])
    if keys is None:
        return np.nan
    k = keys[0]
    if k == 'escape':
        raise KeyboardInterrupt
    return int(k[-1])


def save():
    trials.to_csv(out_path, index=False)


# %% RUN EXPERIMENT ------------------------------------------------------------
clock = core.Clock()
try:
    instr = ('You will see a series of pictures.\n\n'
             'Keep your eyes on the + in the centre of the screen between pictures.\n'
             'If the + turns RED, press the SPACE bar.\n\n'
             'Please stay as still as possible while recording.\n\n'
             'Press SPACE to begin.')
    if COLLECT_RATINGS:
        instr += '\n\nAfter each picture you will rate how pleasant and how aroused it made you feel (keys 1-9).'
    show_message(instr)

    fixation.color = FIX_COLOR_BASE
    fixation.draw()
    win.flip()
    core.wait(2)
    send_trigger(BLOCK_START_TRIGGER)
    clock.reset()

    for t in range(len(trials)):
        row = trials.loc[t]

        # Rest break
        if BREAK_EVERY and t > 0 and t % BREAK_EVERY == 0:
            save()
            show_message('Take a short break.\n\nPress SPACE when you are ready to continue.')
            fixation.draw()
            win.flip()
            core.wait(2)

        # ISI: fixation only (red on attention-check trials)
        fixation.color = FIX_COLOR_CHANGE if row['fix_change'] else FIX_COLOR_BASE
        fixation.draw()
        win.flip()
        event.clearEvents()
        isi_clock = core.Clock()
        responded = False
        while isi_clock.getTime() < row['isi']:
            keys = event.getKeys(keyList=['space', 'escape'], timeStamped=isi_clock)
            for k, rt in keys:
                if k == 'escape':
                    raise KeyboardInterrupt
                if k == 'space' and not responded:
                    trials.loc[t, 'fix_response'] = 1
                    trials.loc[t, 'fix_rt'] = rt
                    responded = True
        if not responded:
            trials.loc[t, 'fix_response'] = 0

        # Slide onset + trigger
        img.image = os.path.join(STIM_PATH, row['filename'])
        img.draw()
        win.callOnFlip(send_trigger, row['trigger'])
        onset = win.flip()
        trials.loc[t, 'onset_time'] = clock.getTime()
        core.wait(STIM_TIME)

        # Optional ratings
        if COLLECT_RATINGS:
            trials.loc[t, 'pleasantness'] = get_rating('pleasantness')
            trials.loc[t, 'arousal'] = get_rating('arousal')

        if event.getKeys(keyList=['escape']):
            raise KeyboardInterrupt

    send_trigger(BLOCK_END_TRIGGER)
    save()
    show_message('Thank you. The recording is finished.', wait=False)
    core.wait(3)

except KeyboardInterrupt:
    print('Experiment stopped by experimenter (Escape). Partial data saved.')
    save()
except Exception:
    save()
    raise
finally:
    win.close()
    if EEG and ser is not None:
        ser.close()
    print('Data saved to', out_path)
    core.quit()
