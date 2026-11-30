# RIO-48 data dictionary

Three files. `participant` (P01 to P44) links `participants.csv` to `ratings_long.csv`; `image` (1 to 48) links `images.csv` to `ratings_long.csv`. All 44 respondents are present; use `included == 1` to reproduce the paper's N = 38, or apply your own screening with the indices in `participants.csv`.

Scales: concern 1 (not at all concerned) to 7 (extremely concerned); pleasantness 1 (very unpleasant) to 9 (very pleasant); arousal 1 (calm/sleepy) to 9 (stimulated/excited); mental state is one of four categories. Blank cells are items the respondent skipped.

## images.csv (48 rows, one per slide)

| Column | Description |
|---|---|
| `image` | Image number 1 to 48. 1 to 12 pleasant/Black, 13 to 24 pleasant/White, 25 to 36 unpleasant/Black, 37 to 48 unpleasant/White. |
| `position` | Order in which the slide was shown in the survey (1 to 48). The order was the same for every respondent. |
| `valence` | `Pleasant` or `Unpleasant` (the emotional picture's category). |
| `picture_race` | `Black` or `White`, the race of the people in the emotional picture. |
| `mixed_race` | 1 if the picture shows both a Black and a White person (images 5, 28, 32, 33, 34); these are left out of race-specific analyses. |
| `iaps_emotional` | IAPS number of the emotional picture (Lang, Bradley and Cuthbert, 2008). |
| `emotional_description` | Short IAPS-style description of the emotional picture. |
| `iaps_valence_mean`, `iaps_arousal_mean` | IAPS normative valence and arousal (1 to 9) for the emotional picture. |
| `iaps_neutral` | IAPS number of the neutral object shown on the same slide. |
| `neutral_description` | Short description of the neutral object. |
| `iaps_neutral_valence_mean`, `iaps_neutral_arousal_mean` | IAPS norms for the neutral object. |
| `luminance_emotional`, `luminance_neutral` | Mean pixel luminance (0 to 255) of each picture as prepared for EEG (1024 x 768 on mid-gray 128). |
| `n_raters` | Number of included respondents whose ratings enter the observed means (38). |
| `pleasantness_mean`, `pleasantness_sd` | Observed pleasantness of the slide, mean and SD over included respondents. |
| `arousal_mean`, `arousal_sd` | Observed arousal, mean and SD. |
| `concern_mean`, `concern_sd` | Observed concern, mean and SD. |
| `mental_state_mode`, `mental_state_mode_pct` | Most frequent mental-state category and the percentage of included respondents who chose it. |
| `matched_subset` | 1 if the image is in the norm-matched subset (7 Black and 8 White pleasant, 7 Black and 10 White unpleasant; 32 images). |
| `eeg_trigger_emotional` | Trigger code sent at picture onset in the EEG scripts: the image number. |
| `eeg_trigger_neutral` | Trigger code for the neutral object: 50 + image number. |
| `eeg_file_emotional`, `eeg_file_neutral` | File names the EEG scripts expect in `eeg/Stimuli/` (`E<image>_<iaps>.png`, `N<image>_<iaps>.png`). The pictures themselves are not distributed. |

## participants.csv (44 rows, one per respondent)

| Column | Description |
|---|---|
| `participant` | P01 to P44, in order of survey start time. |
| `included` | 1 = used in the paper (N = 38); 0 = excluded by the screening. |
| `exclusion_reason` | Text reason for `included == 0`, blank otherwise. |
| `recruitment` | `Prolific` (34, paid, with race quotas) or `direct link` (10). |
| `age` | Age in years. |
| `gender` | `Female` or `Male` (the only values chosen). |
| `race_white`, `race_hispanic`, `race_black`, `race_native`, `race_asian` | 1 for each category the respondent selected (multiple selection allowed). |
| `race_primary` | The single category used for the Black/White analyses. |
| `education` | Highest education level, as worded in the survey. |
| `political_orientation` | Self-placement from `Very Liberal` to `Very Conservative`, as worded in the survey. |
| `political_1to7` | The same, coded 1 (very liberal) to 7 (very conservative). |
| `meim_1` to `meim_6` | Six Multigroup Ethnic Identity Measure items, 1 (strongly disagree) to 5 (strongly agree). |
| `meim_mean` | Mean of the six MEIM items. Cronbach's alpha = .94 in the included sample. |
| `iri_1` to `iri_14` | Fourteen Interpersonal Reactivity Index items (empathic concern and perspective taking subscales), 1 (does not describe me well) to 5 (describes me very well). Stored as answered. Items 2, 3, 7, 8 and 9 are reverse-keyed; reverse them (6 - x) before scoring. |
| `iri_empathic_concern` | Mean of items 1, 3, 5, 7, 9, 10, 12 after reversal. Alpha = .76. |
| `iri_perspective_taking` | Mean of items 2, 4, 6, 8, 11, 13, 14 after reversal. Alpha = .72. |
| `mood_pre_pleasantness`, `mood_pre_arousal` | Mood check before the slides, 1 to 9. |
| `mood_post_pleasantness`, `mood_post_arousal` | Mood check after the slides, 1 to 9. |
| `duration_min` | Minutes from survey start to finish. |
| `attention_checks_failed` | 0 to 3. Three instructed-response items ("please select Strongly agree", etc.) placed after slides 15, 31 and 47. |
| `longstring_pleasantness`, `longstring_arousal` | Longest run of identical consecutive answers on that scale, in presentation order (max 48). |
| `irv_pleasantness`, `irv_arousal` | Intra-individual response variability: SD of the respondent's 48 ratings on that scale. |
| `profile_correlation` | Pearson correlation between the respondent's 48 pleasantness ratings and the mean of all other respondents on the same images (leave-one-out). |
| `extreme_response_pct` | Percentage of pleasantness ratings at 1 or 9. |
| `missing_rating_items` | Number of blank slide items out of 192 (48 slides x 4 questions). |
| `recaptcha_score` | Qualtrics reCAPTCHA v3 score, 0 (likely bot) to 1 (likely human). Blank for the 10 direct-link respondents, whose survey version did not record it. |

Screening rule used in the paper. Tier 1 (excluded): two or more failed attention checks, an SD below 0.5 on any rating scale, or 10 or more blank items. Tier 2 (flagged): profile correlation below .30 or reCAPTCHA below 0.5. Tier 3 (noted): a run of 24 or more identical answers or completion under 8 minutes. P39 was excluded under Tier 2 for a flat profile (r = .04) with near-constant responses.

## ratings_long.csv (2,112 rows, one per respondent x slide)

| Column | Description |
|---|---|
| `participant` | P01 to P44. |
| `image` | 1 to 48, joins to `images.csv`. |
| `position` | Presentation order of that slide (same for everyone). |
| `concern` | 1 to 7. |
| `mental_state` | One of `Balanced/Normal`, `Heightened Arousal/Anxiety`, `Flow (Deep Engagement)`, `Apathy/Detachment`. |
| `pleasantness` | 1 to 9. |
| `arousal` | 1 to 9. |

## What is not released

Names, e-mail addresses, Prolific IDs, IP addresses, geolocation, free-text comments, and the IAPS pictures. The pictures are available to researchers from the Center for the Study of Emotion and Attention, University of Florida; `iaps_emotional` and `iaps_neutral` identify every one used.
