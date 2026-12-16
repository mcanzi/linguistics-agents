# Experiments

## Experiment files

Keep the code, stimulus lists and instructions in `experiment/` so Git records the version used to collect data.
Tag the commit when data collection starts (`git tag data-collection-1`), and record
any later change to the experiment in `decisions.md`. Use a seed in the code that generates stimulus lists and handles
randomisation and counterbalancing. Large stimulus files, such as audio and video, go to the archive with the data.

## Software

| Software | Runs | Notes |
|---|---|---|
| PsychoPy | in the lab, and online through Pavlovia as PsychoJS | Builder and Python code |
| jsPsych | in the browser | JavaScript plugins, one for each kind of trial |
| PCIbex (PennController for Internet Based Experiments) | in the browser | cite Zehr & Schwarz (2018) |
| Gorilla, lab.js, OpenSesame | in the browser or the lab | |

Pin each library and plugin version. Review remote dependencies and what the browser sends to each
host. Keep a local copy of the exact versions when the licences permit.

jsPsych stores data in the browser's memory. Closing the window discards any unsaved data. One way to save
them is to send the output of `jsPsych.data.get().csv()` to a server. Every trial records
`trial_type`, `trial_index` and `time_elapsed` in milliseconds. Test saving with a pilot run before collecting data.

## Timing

Bridges et al. (2020) measured timing with dedicated hardware. For the configurations they tested,
PsychoPy, Psychtoolbox, E-Prime and Presentation had trial-to-trial response time variability of
0.5 ms or less. Check which operating systems and versions the authors tested for each package.
Stimulus onset, audiovisual synchrony and response timing are separate measurements.

In browser tests, response delays differed across browsers and operating systems. A constant delay
cancels in a within-participant difference only if it is the same in both conditions. Record the
browser and operating system and consider differences in lag before comparing absolute times.

The researchers used a button box and simple stimuli. A standard keyboard, a monitor's picture mode,
screen scaling on Windows and more demanding stimuli can add delays that the software may miss. Timing also
varied between versions of the same package.

If timing is critical, as when EEG triggers must coincide with stimuli, record the software versions and test
timing on the equipment used for the study. Use a photodiode and a microphone or similar equipment. Report the test.

## Preregistration

A preregistration is a time-stamped, read-only study plan posted before data collection or analysis. OSF Registries has
templates, among them the OSF Preregistration, AsPredicted, secondary data, EEG and ERP methods, and eye tracking.
Researchers can embargo a registration. A preregistration fixes the hypotheses, the sample size and stopping rule, the
exclusion criteria, the measures and the analysis, including the model, its random effects and the order in which they
are simplified if the model does not converge (Roettger 2019).

For each [departure](preregistration.md), record what changed, when and why in `decisions.md`. Include how
many participants had completed the study when relevant. Report each change in the paper.

For a Registered Report, a journal reviews the introduction and methods before data collection and can accept
the paper in principle regardless of the results. Laboratory Phonology, Glossa Psycholinguistics and the Journal
of Memory and Language were among the journals that offered them in 2023 (Bochynska et al. 2023), and the Center for
Open Science keeps a list at <https://cos.io/rr>.

## Participants and exclusions

- Exclusion criteria (attention checks, accuracy below a threshold, native language, technical problems) are fixed
  before the data are seen, and applied by code.
- The paper reports how many participants and trials each criterion removed.
- Platform IDs are replaced by project codes in the first script ([privacy.md](privacy.md)). Payment and
  communication stay on the platform.
- Pilot data are kept apart from the main data and are not analysed with them.

## Eye tracking

Keep the tracker's own files (EyeLink `.edf`, Tobii exports) unchanged in `data/raw/`, and convert them with the
manufacturer's tools or a documented package. Record the sampling rate, the calibration accuracy, how blinks and
track loss were handled, and how interest areas were defined. Each of these choices goes into `decisions.md`.

## EEG

Store EEG data in the Brain Imaging Data Structure (EEG-BIDS). Use its folder layout, store the recordings in a
standard format such as BrainVision or EDF, and include sidecar files that describe the recording, the channels, the
electrodes and the events. A dataset in BIDS can be checked by a validator and read by analysis tools such as
MNE-Python and EEGLAB. Preprocessing has many choices (filters, reference, artefact rejection, epochs). Fix them in
advance or record them, with the software versions.

## Sources

- de Leeuw, J. R., et al. jsPsych documentation: data and plugins.
  <https://www.jspsych.org/latest/overview/data/>
- Zehr, J., & Schwarz, F. (2018). PennController for Internet Based Experiments (IBEX).
  <https://doi.org/10.17605/OSF.IO/MD832>
- Pernet, C. R., Appelhoff, S., Gorgolewski, K. J., Flandin, G., Phillips, C., Delorme, A., & Oostenveld, R.
  (2019). EEG-BIDS, an extension to the brain imaging data structure for electroencephalography. *Scientific
  Data*, 6, 103. <https://doi.org/10.1038/s41597-019-0104-8>
- Bochynska, A., Keeble, L., Halfacre, C., Casillas, J. V., Champagne, I.-A., Chen, K., Röthlisberger, M.,
  Buchanan, E. M., & Roettger, T. B. (2023). Reproducible research practices and transparency across linguistics.
  *Glossa Psycholinguistics*, 2(1), 18. <https://doi.org/10.5070/G6011239>
- Bridges, D., Pitiot, A., MacAskill, M. R., & Peirce, J. W. (2020). The timing mega-study: Comparing a range of
  experiment generators, both lab-based and online. *PeerJ*, 8, e9414. <https://doi.org/10.7717/peerj.9414>
- Roettger, T. B. (2019). Researcher degrees of freedom in phonetic research. *Laboratory Phonology*, 10(1), 1.
  <https://doi.org/10.5334/labphon.147>
