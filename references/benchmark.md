# Testing the workflow

Use this when the user wants to know whether the skill got better or faster. Compare quality first. A faster run that fails a quality check hasn't won anything.

## Two separate tests

- **Continue an existing project.** Shows whether valid work survives the move to the new rules. Its total time says nothing about a fresh run.
- **A fresh item.** Something not modeled before, with new photos, in a new folder and a new session. It shows the whole way from the first question to the result.

For a fair comparison with an older version, use the same photos, choices, mode, computer and load for both, and don't let the second run see the files of the first.

## Before

Write in `job.md`: skill version or date, Claude Code version, model and effort, Blender version, system, graphics card, mode and load. Run the self-test and keep its result.

Ask the user to measure one extra length, besides the two tapes, and to keep the number to themselves until the end. It is the only real test of the sizes.

## Quality, in this order

1. The held-back length: difference in percent, and whether it lies inside the range that was reported.
2. States: any size called `checked` that turned out more than 1% off is a serious fault.
3. Matched views: the largest outline difference in each photo, in pixels and in millimeters.
4. Parts: count, missing, invented, on the wrong side.
5. Surfaces called `missing` that a person can find in the video.
6. The mesh check, the movement check, and whether the delivered file opens.
7. Look: the matched comparison or a blind test, if chosen.

## Then speed

- Time from the user's last answer to the checked rough model, to the finished model, and to the final files. Leave out the time spent waiting for the user, and write it down separately.
- For each stage: start, end, and what it waited for.
- Breaks: how many, how much work was repeated, and whether the user had to step in.
- Usage, if it is shown.

## Report

A small table with both runs, then what failed. One run is one example. Say on which computer it was, and don't turn it into a promise. The aim of 30 to 45 minutes for a chair-sized object is a goal that nobody has reached or measured with this version.
