# Experiments

## Experiment files

The experiment's code, stimulus lists and instructions live in the project, in `experiment/`, so the version that
collected the data is in Git. Tag the commit when data collection starts (`git tag data-collection-1`), and record
any later change to the experiment in `decisions.md`. Stimulus lists, randomisation and counterbalancing are made by
code with a seed, never by hand. Large stimulus files, such as audio and video, go to the archive with the data.

## Software

| Software | Runs | Notes |
|---|---|---|
| PsychoPy | in the lab, and online through Pavlovia as PsychoJS | Builder and Python code |
| jsPsych | in the browser | JavaScript plugins, one for each kind of trial |
| PCIbex (PennController for Internet Based Experiments) | in the browser | cite Zehr & Schwarz (2018) |
| Gorilla, lab.js, OpenSesame | in the browser or the lab | |

Pin each library and plugin version. In this example the script addresses specify both versions.

```html
<script src="https://unpkg.com/jspsych@8.3.0"></script>
<script src="https://unpkg.com/@jspsych/plugin-image-keyboard-response@2.2.0"></script>
```

jsPsych keeps the data in the browser's memory while the experiment runs, and they are lost when the window closes
unless the experiment saves them, for example with `jsPsych.data.get().csv()` sent to a server. Every trial records
`trial_type`, `trial_index` and `time_elapsed` in milliseconds. Test saving with a pilot run before collecting data.

## Timing

Bridges et al. (2020) measured the timing of ten packages with dedicated hardware. On Windows and Linux, PsychoPy,
Psychtoolbox, E-Prime and Presentation varied by less than a millisecond from trial to trial. macOS from 10.13 (up to
10.14.5, the version tested) added one screen refresh to every visual onset. In the browser, response times varied by
less than 10 ms within one browser and system, but their lag differed between browsers and systems, and sound was
poorly synchronised with images in every package. A constant lag cancels out when conditions are compared within
participants. Avoid comparing absolute response times across online participants.

These figures are a best case, with a button box and simple stimuli. A standard keyboard, a monitor's picture mode,
screen scaling on Windows and heavier stimuli add delays, some of which the software cannot detect, and timing changed
between versions of the same package. A study that depends on exact timing, such as an EEG study whose triggers must
match the stimuli, records the versions, tests the timing on its own setup with a photodiode and a microphone or a
similar device, and reports the test.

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
