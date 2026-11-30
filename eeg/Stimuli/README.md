# Stimuli (not distributed)

This folder is intentionally empty. The EEG scripts expect 96 PNG files here,
named as listed in `../stimulus_list.csv` (`E<image>_<iaps>.png` for the
emotional picture of each slide, `N<image>_<iaps>.png` for its neutral object),
each 1024 x 768 on a mid-gray (128, 128, 128) background.

IAPS pictures are licensed to researchers by the Center for the Study of
Emotion and Attention (University of Florida) and may not be redistributed.
To rebuild the set: obtain IAPS, take the pictures whose numbers appear in the
`iaps` column of `stimulus_list.csv`, resize each from 1036 x 784 to 1024 x 768
without cropping, and save it under the `filename` given in that row.
`.gitignore` excludes image files in this folder so they are not committed.
