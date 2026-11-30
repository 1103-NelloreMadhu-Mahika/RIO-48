function EEG_IAPS_InOutGroup()
%EEG_IAPS_INOUTGROUP  EEG version of the Racial In-group vs Out-group survey.
%
%   Presents the 96 IAPS pictures used in the survey (48 emotional + 48 neutral),
%   one per trial, in random order with Psychtoolbox and sends a trigger at
%   picture onset. Adapted from EEG_Experiment_Shell.m. Pictures are in
%   Stimuli/ as 1024x768 PNGs on mid-grey (E<slide>_<iaps>.png, N<slide>_<iaps>.png).
%
%   Design (stimulus_list.csv)
%     Pleasant/Black 1, Pleasant/White 2, Unpleasant/Black 3, Unpleasant/White 4,
%     both races shown 5 (slides 5,28,32,33,34), Neutral objects 6.
%
%   Triggers: one per trial at picture onset. Default = unique per picture
%   (emotional = survey slide number 1-48, neutral = 51-98); condition is
%   recovered from stimulus_list.csv. Set TRIGGER_MODE = 'condition' for 1-6.
%   100 = block start, 101 = block end.
%
%   Trial: fixation (jittered ISI) -> slide (STIM_TIME s, trigger) -> [ratings]
%   Output: Data/<ID>_<date>.csv and .mat with trial order, onsets, responses.

%% ---------------- USER SETTINGS ----------------
EEG         = false;        % false = skip trigger code when debugging
biosemi     = true;         % true = Biosemi via NI DAQ; false = EGI NetStation + USB DAQ
debugmode   = false;        % true = 1 repetition, windowed

STIM_TIME   = 2.0;          % seconds each slide is shown
ISI_RANGE   = [1.0 2.0];    % fixation-only interval, uniform jitter (s)
N_REPS      = 1;            % repetitions of the 96 pictures (1 = 96 trials)
BREAK_EVERY = 48;           % rest break every N trials (0 = none)
N_FIX_CHANGES = 6;          % trials on which the fixation turns red (press SPACE)
COLLECT_RATINGS = false;    % true = pleasantness + arousal (keys 1-9) after each slide
RATING_TIMEOUT  = 6;        % s

TRIGGER_MODE = 'slide';     % 'slide' (unique per picture) or 'condition' (1-6)
TTL_PULSE    = 0.005;       % s trigger held high
TRIG_START   = 100; TRIG_END = 101;

bgcolor  = [128 128 128];   % mid-grey, matches the picture background
fixcolor = [0 0 0]; fixred = [255 0 0];
IMG_W = 1024; IMG_H = 768;  % display size (4:3, native stimulus size)

Screen('Preference','SkipSyncTests', 1);   % set to 0 for real recording
%% ---------------- PATHS ----------------
basePath = fileparts(mfilename('fullpath'));
stimPath = fullfile(basePath,'Stimuli');
dataPath = fullfile(basePath,'Data');
if ~exist(dataPath,'dir'); mkdir(dataPath); end
key = readtable(fullfile(basePath,'stimulus_list.csv'));
nSlides = height(key);
for i = 1:nSlides
    if ~exist(fullfile(stimPath,key.filename{i}),'file')
        error('Missing stimulus file: %s', key.filename{i});
    end
end
if strcmp(TRIGGER_MODE,'condition')
    key.trigger = key.condition_code;   % otherwise the unique per-picture trigger from the file
end

%% ---------------- PARTICIPANT ----------------
answ = inputdlg({'Participant ID','Participant race (Black/White/Other)'}, 'Participant', 1, {'',''});
if isempty(answ); return; end
subjID = answ{1}; subjRace = answ{2};
stamp = datestr(now,'yyyy-mm-dd_HHMM');
outBase = fullfile(dataPath, sprintf('%s_%s', subjID, stamp));

%% ---------------- TRIAL LIST ----------------
if debugmode; N_REPS = 1; end
nTrials = nSlides * N_REPS;
idx = repmat((1:nSlides)', N_REPS, 1);
idx = idx(randperm(nTrials));
for i = 2:nTrials                      % avoid immediate repeats of a slide
    if idx(i) == idx(i-1)
        j = mod(i, nTrials) + 1;
        idx([i j]) = idx([j i]);
    end
end
trials = key(idx,:);
trials.trial = (1:nTrials)';
seen = zeros(nSlides,1); trials.rep = zeros(nTrials,1);
for i = 1:nTrials; seen(idx(i)) = seen(idx(i))+1; trials.rep(i) = seen(idx(i)); end
trials.isi = ISI_RANGE(1) + diff(ISI_RANGE) * rand(nTrials,1);
trials.fix_change = false(nTrials,1);
trials.fix_change(randperm(nTrials, N_FIX_CHANGES)) = true;
trials.onset_time   = nan(nTrials,1);
trials.fix_response = nan(nTrials,1);
trials.fix_rt       = nan(nTrials,1);
trials.pleasantness = nan(nTrials,1);
trials.arousal      = nan(nTrials,1);
trials.subjID   = repmat({subjID},   nTrials,1);
trials.subjRace = repmat({subjRace}, nTrials,1);

%% ---------------- KEYBOARD ----------------
KbName('UnifyKeyNames');
spaceKey = KbName('space'); escKey = KbName('ESCAPE');
ratingKeys   = KbName({'1!','2@','3#','4$','5%','6^','7&','8*','9('});
ratingKeypad = KbName({'1','2','3','4','5','6','7','8','9'});

%% ---------------- SCREEN ----------------
screenNumber = max(Screen('Screens'));
if debugmode
    [w, rect] = Screen('OpenWindow', screenNumber, bgcolor, [0 0 1200 900]);
else
    [w, rect] = Screen('OpenWindow', screenNumber, bgcolor);
end
xc = rect(3)/2; yc = rect(4)/2;
destrect = [xc-IMG_W/2, yc-IMG_H/2, xc+IMG_W/2, yc+IMG_H/2];
Screen('TextSize', w, 28);
HideCursor;

tex = zeros(nSlides,1);                % preload textures
for i = 1:nSlides
    pict = imread(fullfile(stimPath, key.filename{i}));
    tex(i) = Screen('MakeTexture', w, pict);
end

%% ---------------- EEG ----------------
s = []; trigDevice = [];
if EEG
    [s, trigDevice] = Initialize_EEG(biosemi);
end

%% ---------------- RUN ----------------
try
    instr = ['You will see a series of pictures.\n\n' ...
        'Keep your eyes on the + in the centre of the screen between pictures.\n' ...
        'If the + turns RED, press the SPACE bar.\n\n' ...
        'Please stay as still as possible while recording.\n\n'];
    if COLLECT_RATINGS
        instr = [instr 'After each picture, rate how pleasant and how aroused it made you feel (keys 1-9).\n\n'];
    end
    showMsg([instr 'Press SPACE to begin.'], true);

    drawFix(fixcolor); Screen('Flip', w); WaitSecs(2);
    sendTrigger(TRIG_START);
    expStart = GetSecs;

    for t = 1:nTrials
        if BREAK_EVERY > 0 && t > 1 && mod(t-1, BREAK_EVERY) == 0
            saveData();
            showMsg('Take a short break.\n\nPress SPACE when you are ready to continue.', true);
            drawFix(fixcolor); Screen('Flip', w); WaitSecs(2);
        end

        % ---- ISI with fixation (red on attention-check trials) ----
        if trials.fix_change(t); drawFix(fixred); else; drawFix(fixcolor); end
        isiStart = Screen('Flip', w);
        responded = false; trials.fix_response(t) = 0;
        KbReleaseWait;
        while GetSecs - isiStart < trials.isi(t)
            [~, secs, kc] = KbCheck;
            if kc(escKey); error('STOP:esc','Stopped by experimenter'); end
            if kc(spaceKey) && ~responded
                trials.fix_response(t) = 1;
                trials.fix_rt(t) = secs - isiStart;
                responded = true;
            end
        end

        % ---- slide onset + trigger ----
        Screen('DrawTexture', w, tex(idx(t)), [], destrect);
        onset = Screen('Flip', w);
        sendTrigger(trials.trigger(t));
        trials.onset_time(t) = onset - expStart;
        while GetSecs - onset < STIM_TIME
            [~,~,kc] = KbCheck;
            if kc(escKey); error('STOP:esc','Stopped by experimenter'); end
        end

        % ---- optional ratings ----
        if COLLECT_RATINGS
            trials.pleasantness(t) = getRating(['How PLEASANT did that picture make you feel?\n\n' ...
                '1 = very unpleasant        9 = very pleasant\n\n(press 1-9)']);
            trials.arousal(t) = getRating(['How AROUSED or activated did that picture make you feel?\n\n' ...
                '1 = very calm        9 = very excited\n\n(press 1-9)']);
        end
    end

    sendTrigger(TRIG_END);
    saveData();
    showMsg('Thank you. The recording is finished.', false);
    WaitSecs(3);
catch err
    saveData();
    cleanup();
    if strcmp(err.identifier,'STOP:esc')
        disp('Stopped by experimenter. Partial data saved.');
        return
    else
        rethrow(err);
    end
end
cleanup();
fprintf('Data saved to %s.csv\n', outBase);

%% ---------------- nested helpers ----------------
    function sendTrigger(code)
        if ~EEG; return; end
        if biosemi
            outputSingleScan(s, dec2binvec(code, 8));
            WaitSecs(TTL_PULSE);
            outputSingleScan(s, zeros(1,8));
        else
            DaqDOut(trigDevice, 0, code);
            WaitSecs(TTL_PULSE);
            DaqDOut(trigDevice, 0, 0);
        end
    end
    function drawFix(col)
        Screen('FillRect', w, bgcolor);
        Screen('DrawText', w, '+', xc-10, yc-20, col);
    end
    function showMsg(txt, waitKey)
        Screen('FillRect', w, bgcolor);
        DrawFormattedText(w, txt, 'center', 'center', [0 0 0], 60);
        Screen('Flip', w);
        if waitKey
            KbReleaseWait;
            while true
                [~,~,kc] = KbCheck;
                if kc(escKey); error('STOP:esc','Stopped by experimenter'); end
                if kc(spaceKey); break; end
            end
            KbReleaseWait;
        end
    end
    function r = getRating(txt)
        showMsg(txt, false);
        r = NaN; t0 = GetSecs; KbReleaseWait;
        while GetSecs - t0 < RATING_TIMEOUT
            [~,~,kc] = KbCheck;
            if kc(escKey); error('STOP:esc','Stopped by experimenter'); end
            k = find(kc(ratingKeys),1);   if ~isempty(k); r = k; break; end
            k = find(kc(ratingKeypad),1); if ~isempty(k); r = k; break; end
        end
        KbReleaseWait;
    end
    function saveData()
        writetable(trials, [outBase '.csv']);
        save([outBase '.mat'], 'trials', 'key', 'subjID', 'subjRace');
    end
    function cleanup()
        Screen('CloseAll'); ShowCursor;
        if EEG; Close_EEG(biosemi, s); end
    end
end

%% ---------------- EEG helpers (from EEG_Experiment_Shell.m) ----------------
function [s, trigDevice] = Initialize_EEG(biosemi)
s = []; trigDevice = [];
if biosemi
    s = daq.createSession('ni');
    addDigitalChannel(s,'Dev1','Port1/Line0:7','OutputOnly');
    outputSingleScan(s, zeros(1,8));
else
    NS_host = '169.254.180.49'; NS_port = 55513;
    d = PsychHID('Devices');
    for dev = 1:numel(d)
        if d(dev).vendorID == 2523 && d(dev).productID == 130
            trigDevice = dev; disp('Found the trigger.'); break;
        end
    end
    if isempty(trigDevice); warning('Trigger device not found.'); end
    DaqDConfigPort(trigDevice,0,0); DaqDOut(trigDevice,0,0);
    NetStation('Connect', NS_host, NS_port);
    NetStation('StartRecording');
end
end

function Close_EEG(biosemi, s)
if biosemi
    if ~isempty(s); release(s); end
else
    NetStation('StopRecording');
    NetStation('Disconnect');
end
end
