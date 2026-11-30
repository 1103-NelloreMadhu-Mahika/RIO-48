# RIO-48: A Norm-Matched Racial In-Group and Out-Group Picture Set with Behavioral Baselines for EEG and Machine Learning

Soliana Fikru, Mahika Nellore Madhu, Joanna Lopez, and Frederick C. Harris, Jr.
University of Nevada, Reno

Accepted at the 24th International Conference on Information Technology: New Generations (ITNG 2027), Las Vegas, April 11 to 13, 2027. Proceedings published by Springer.

Project page: https://YOUR-GITHUB-USER.github.io/RIO-48/

## What this is

RIO-48 is a 2 (race of the people shown: Black, White) by 2 (valence: pleasant, unpleasant) set of 48 slides built from the International Affective Picture System (IAPS). Each slide pairs one emotional picture with one neutral object. The repository releases:

- the slide set as a table (IAPS numbers, norms, luminance, mixed-race flags, EEG trigger codes, and a norm-matched subset), not the pictures themselves;
- behavioral ratings of every slide (concern, mental state, pleasantness, arousal) from 44 online respondents, with trait measures (MEIM, IRI) and nine data-quality indices per respondent;
- a script that reproduces every number in the paper from the released files;
- PsychoPy and Psychtoolbox scripts for the follow-up EEG study.

Main result: ratings reproduce the IAPS norms (r = .97) and cluster by valence, not race. The apparent in-group effects in the full set disappear on a norm-matched subset, which traces them to the White pleasant pictures being more pleasant in the norms than the Black pleasant pictures. Empathic concern and ethnic identity predict concern for anyone in distress. Picture features and traits explain at most 16% of the variance in concern; 69% is specific to one participant viewing one picture.

## Repository layout

```
index.html, style.css      project page (GitHub Pages serves index.html at the repo root)
assets/                    paper PDF, poster PDF and preview, pipeline figure
data/
  images.csv               48 rows, one per slide
  participants.csv         44 rows, one per respondent
  ratings_long.csv         2,112 rows, one per respondent x slide
  DATA_DICTIONARY.md       every column explained
analysis/
  reproduce.py             rebuilds the paper's numbers from data/ and checks them
  requirements.txt
eeg/
  Expt_IAPS_InOutGroup.py  PsychoPy version (Biosemi serial trigger)
  EEG_IAPS_InOutGroup.m    MATLAB/Psychtoolbox version (NI DAQ)
  stimulus_list.csv        one row per picture: file name, IAPS number, condition, trigger, norms, luminance
  README.md                trial structure, triggers, setup
  Stimuli/                 empty; see Stimuli/README.md
CITATION.cff, LICENSE (CC BY 4.0, data and text), LICENSE-CODE (MIT, code)
```

## Quick start

```bash
git clone https://github.com/YOUR-GITHUB-USER/RIO-48.git
cd RIO-48/analysis
pip install -r requirements.txt
python reproduce.py
```

`reproduce.py` prints 157 quantities (sample composition, validity statistics, stimulus audit, matched subset, mixed ANOVA, effect sizes, trait correlations, variance decomposition, prediction baselines, power) next to the values in the paper and exits non-zero if any differ.

Loading the data in Python:

```python
import pandas as pd
images = pd.read_csv("data/images.csv").set_index("image")
participants = pd.read_csv("data/participants.csv").set_index("participant")
ratings = pd.read_csv("data/ratings_long.csv")
included = participants.index[participants.included == 1]
ratings = ratings[ratings.participant.isin(included)]          # the paper's N = 38
```

## The pictures

IAPS pictures are licensed to researchers by the Center for the Study of Emotion and Attention, University of Florida, and may not be redistributed. `data/images.csv` and `eeg/stimulus_list.csv` give the IAPS number of every emotional and neutral picture, so the set can be rebuilt from a licensed copy. Do not commit pictures to this repository; `.gitignore` blocks image files in `eeg/Stimuli/`.

## Ethics and privacy

The study was approved by the University of Nevada, Reno Institutional Review Board (protocol 2487688-1). Only de-identified responses are released; no names, e-mail addresses, Prolific IDs, IP addresses, locations, or free-text comments are included.

## Citing

```bibtex
@inproceedings{fikru2027rio48,
  title     = {{RIO-48}: A Norm-Matched Racial In-Group and Out-Group Picture Set
               with Behavioral Baselines for {EEG} and Machine Learning},
  author    = {Fikru, Soliana and Nellore Madhu, Mahika and Lopez, Joanna and Harris, Jr., Frederick C.},
  booktitle = {Proceedings of the 24th International Conference on Information Technology:
               New Generations (ITNG 2027)},
  publisher = {Springer},
  address   = {Las Vegas, NV, USA},
  year      = {2027},
  note      = {To appear}
}
```

Please also cite the IAPS: P. J. Lang, M. M. Bradley, and B. N. Cuthbert, "International Affective Picture System (IAPS): Affective ratings of pictures and instruction manual," Technical Report A-8, University of Florida, Gainesville, FL, 2008.

## Publishing the page with GitHub Pages

1. Create a repository named `RIO-48` (or any name) and push these files to the `main` branch.
2. In the repository, open Settings, then Pages. Under "Build and deployment" choose "Deploy from a branch", branch `main`, folder `/ (root)`, and save.
3. After a minute the page is live at `https://<user>.github.io/RIO-48/`. Replace `YOUR-GITHUB-USER` in `index.html`, `README.md` and `CITATION.cff` with your GitHub user name, and `YOUR-EMAIL` in `index.html` with a contact address.
4. When the proceedings appear, replace `assets/RIO48_paper.pdf` with the camera-ready PDF (if the publisher allows) and add the DOI to the citation block and `CITATION.cff`.

## Acknowledgments

This work was supported in part by the NSF (OIA-2148788) and the Computing Research Association (CRA), and by the National Institute of General Medical Sciences of the National Institutes of Health under grant number P30 GM145646. Any opinions, findings, and conclusions or recommendations expressed in this material are those of the authors and do not necessarily reflect the views of the funding organizations.

## License

Data, documentation, figures and the web page: [CC BY 4.0](LICENSE). Code in `analysis/` and `eeg/`: [MIT](LICENSE-CODE). IAPS pictures are not included and remain under their own license.
