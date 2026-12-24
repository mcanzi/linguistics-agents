# Experiments

If a trial is the observation, give it one row ([Wickham, 2014, §2.3](tidy_tables.md#sources)).
Example columns are participant, item, list, condition, trial order, response and response time.

Separate guides cover [software and timing](experiment_software.md),
[response times and accuracy](response_times.md), [ratings](ratings.md), the [reliability](reliability.md)
of individual scores, [reading](reading_studies.md) and [visual world studies](visual_world.md).

## Experiment files

A [Git commit](git.md) records the staged versions of files
([Blischak et al., 2016, Figure 1](git.md#sources)).
For example, a project could keep code, stimulus lists and instructions in `experiment/`
and tag the commit used for data collection with `git tag data-collection-1`.
In this skill, changes go in [decisions.md](project.md#decisionsmd).

Record the seed for random steps such as shuffling stimulus lists
([Sandve et al., 2013, rule 6](reproducibility.md#sources)).

## Number of items

Consider the power gained and the cost of adding [participants or items](power.md#participants-and-items)
(Westfall et al., 2014, “Increasing the sample sizes of participants versus stimuli”).
When generalising the result, ask which populations could have yielded these participants and items
by random sampling (Westfall et al., 2014, “Concluding remarks”).

## Counterbalancing

For a [reading study](reading_studies.md) with two versions of each sentence, assign one version
to each list and show each participant one list (Schotter & Dillon, 2025, p. 9).
Balance the conditions within lists and the numbers of participants across lists
(Schotter & Dillon, 2025, p. 9).
For example, list 1 could contain sentence 1 in condition A and sentence 2 in B, with the assignments
reversed on list 2.

See also [visual world displays](visual_world.md#design).

## Online studies

- Check whether the [experiment software](experiment_software.md), host and recruitment
  service work together (Sauter et al., 2020, §2 and Figure 1).
- Write instructions that participants can follow without an experimenter
  (Sauter et al., 2020, §4).
- Check understanding with a practice run (Sauter et al., 2020, §4).
- Keep sessions short (Sauter et al., 2020, Figure 2B).
- For judgements without a correct answer, consider adding attention checks
  (Sauter et al., 2020, p. 7).
- Check whether the platform prevents repeat participation (Sauter et al., 2020, p. 6).
- Analyse and report dropout rates by condition (Sauter et al., 2020, §3 and Figure 2D).

See [participant information](participants.md#information-about-participants)
and [contact through Prolific](privacy.md#recruitment-platforms).

## Participants and exclusions

For a confirmatory experiment, specify the inclusion criteria before collecting data
([Roettger, 2019, §5.3](phonetics.md#sources)).
In a reading experiment, report the trials lost at each step
([Schotter & Dillon, 2025, Appendix](reading_measures.md#sources)).
If an exclusion rule is debatable, compare results with and without the observations
in question ([Steegen et al., 2016, pp. 703 and 709](analysis_choices.md#sources)).

## Physiological recordings

Report [missing data](missing_data.md#reporting) for each kind of recording.
Suppose 80 of 100 trials have usable gaze data and 90 have usable EEG.
Between 70 and 80 trials can have both. If 15 trials lack gaze alone, five lack EEG alone
and five lack both, 75 trials have both.

- [Eye tracking](eye_tracking.md) covers validation, data loss and regions.
- [Pupillometry](pupillometry.md) covers lighting, trial events and time courses.
- [EEG and ERP](eeg.md) covers synchronisation, artefacts and EEG-BIDS.

## Sources

- [Schotter & Dillon (2025)](reading_measures.md#sources) on counterbalancing.
- [Westfall et al. (2014)](power.md#sources) on the number of items and participants.
- [Roettger (2019)](phonetics.md#sources) on exclusions decided after seeing the data.
- Sauter, M., Draschkow, D., & Mack, W. (2020). Building, hosting and recruiting: A brief introduction to running
  behavioral experiments online. Brain Sciences, 10(4), 251.
  [doi:10.3390/brainsci10040251](https://doi.org/10.3390/brainsci10040251).
