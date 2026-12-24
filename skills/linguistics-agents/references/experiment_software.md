# Experiment software and timing

A delay between a screen update and the appearance of the stimulus can add to the
recorded [response time](response_times.md) (Bridges et al., 2020, p. 24).
For [EEG](eeg.md#recording-and-synchronisation), even 10 ms of variation in trigger
timing relative to the stimulus can affect brief ERP components (Bridges et al., 2020, p. 4).

## Software

Check that the host supports the experiment builder ([Sauter et al., 2020, §2.2](experiments.md#sources)).
Check whether you can export the script for sharing (Sauter et al., 2020, §2.4).
Record [software versions](software_versions.md) ([Sandve et al., 2013, rule 1](reproducibility.md#sources)).
See [experiment files](experiments.md#experiment-files) and [online studies](experiments.md#online-studies).

| Software | Documentation |
|---|---|
| PsychoPy | [Running an experiment online with PsychoJS and Pavlovia](https://www.psychopy.org/online/) |
| PCIbex | [PennController for IBEX and how to cite the software](https://doc.pcibex.net/) |
| jsPsych | [Data collection and storage](https://www.jspsych.org/latest/overview/data/) |

Closing the browser window clears data held only in memory
([jsPsych, Data storage](https://www.jspsych.org/latest/overview/data/)).
[`jsPsych.data.get().csv()`](https://www.jspsych.org/latest/reference/jspsych-data/)
returns the data as CSV text. Saving that text on a server requires a separate step
([jsPsych, Saving data permanently](https://www.jspsych.org/latest/overview/data/)).

## Timing

A constant delay cancels when you subtract two response times with the same delay
(Bridges et al., 2020, p. 2). Variation in delay across trials can obscure small
differences between conditions (Anwyl-Irvine et al., 2021, p. 1411).

Bridges et al. (2020, pp. 7–8) used a mechanical actuator to press a button 100 ms
after a white square appeared. On their Windows 10 system the standard deviation of
response times across trials was 0.35 ms for PsychoPy and Presentation, 0.42 ms for
Psychtoolbox and 0.53 ms for E-Prime (Bridges et al., 2020, Table 2).
The mean delay for those four programs ranged from 9.27 to 12.05 ms
(Bridges et al., 2020, Table 2).

Anwyl-Irvine et al. (2021, pp. 1413–1416) tested four online platforms with desktop
and laptop keyboards. Mean delays by platform ranged from 71.33 to 87.40 ms
(Anwyl-Irvine et al., 2021, Table 2). The studies also differed in software versions
(Anwyl-Irvine et al., 2021, p. 1423).

The first team disclosed ties to PsychoPy and Pavlovia (Bridges et al., 2020,
Competing interests). Three authors of the second paper worked for the company
that runs Gorilla (Anwyl-Irvine et al., 2021, p. 1424).

## Checking the equipment

- Test timing with the study stimuli, hardware and operating system (Bridges et al., 2020, p. 21).
  A monitor can delay an image without the software detecting it (Bridges et al., 2020, p. 24).
- To check audiovisual synchrony, connect a photodiode and microphone to an oscilloscope
  (Bridges et al., 2020, p. 26). To measure delay relative to a trigger, record the
  trigger pulse too (Bridges et al., 2020, p. 26).
- For a stimulus meant to last one frame, a frame less means no display and a frame
  more doubles the duration (Anwyl-Irvine et al., 2021, p. 1424).
- When timing is critical online, compare conditions within participants where possible
  (Anwyl-Irvine et al., 2021, p. 1423). Restricting participation to one browser
  may reduce variability (Anwyl-Irvine et al., 2021, p. 1423).

## Sources

- Anwyl-Irvine, A., Dalmaijer, E. S., Hodges, N., & Evershed, J. K. (2021). Realistic precision and accuracy of online
  experiment platforms, web browsers, and devices. Behavior Research Methods, 53(4), 1407–1425.
  [doi:10.3758/s13428-020-01501-5](https://doi.org/10.3758/s13428-020-01501-5).
- Bridges, D., Pitiot, A., MacAskill, M. R., & Peirce, J. W. (2020). The timing mega-study: Comparing a range of
  experiment generators, both lab-based and online. PeerJ, 8, e9414. <https://doi.org/10.7717/peerj.9414>
- [Sauter et al. (2020)](experiments.md#sources) on choosing software for online studies.

## Technical references

- Zehr, J., & Schwarz, F. (2018). PennController for Internet Based Experiments (IBEX).
  <https://doi.org/10.17605/OSF.IO/MD832>
