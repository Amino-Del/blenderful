# Continue an existing project

Read this when the user wants to go on with earlier work, or when the project folder already has files. It also moves a project that was started with an older version of this skill to the current rules. The aim is to keep everything that is still valid and repeat only what isn't. **Don't restart, and don't ask the opening questions again.**

## 1. Find it, and change nothing yet

- Ask for the project folder only if you can't find it from the user's words, this session or `3d-models`.
- Read `job.md`, then `analysis.md`, `spec.md`, handoff notes and reviews, if they exist. If there is no `job.md`, piece the story together from the files and dates, and say so.
- Look for work still running: `blender_job.py status`, process IDs in `job.md`, and an open Blender. A running render is left alone. An open scene may hold unsaved work, so follow "Protect the open scene" in `SKILL.md`.
- Another Claude session may be working in the folder. If files changed in the last few minutes and you didn't do it, stop and ask.

## 2. Make it safe

- Copy `job.md`, `analysis.md` and `spec.md` to `work/before-update-<date>/`. Leave every older file where it is. New work gets new numbers.
- Check whether the folder is synced (see "Where files go" in [intake.md](intake.md)). If it is, offer to **copy** it to a local folder. Wait until nothing is running, copy, compare the number and size of files, open the newest `.blend` from the copy, and go on there. Note both places in `job.md`. The old folder stays as it is.
- Moving can break links from a `.blend` to its pictures. Check for missing files after opening the copy.
- Run the self-test in [helpers.md](helpers.md) if this computer hasn't passed it yet.

## 3. Decide what is still valid

Open and look. A note that says "done" isn't enough. Give each item one of three marks and the reason.

| Item | Keep it if | Otherwise |
|---|---|---|
| Choices and answers | They are written down | Ask only for what is missing and matters now |
| Photos and videos | They open at full size | Ask once for the damaged ones |
| Video review | A complete index of the same clip exists | Make the index now. It is quick, and older reviews used a few evenly spaced frames that can miss short looks |
| "Missing" surfaces | They pass the four conditions in [fast-workflow.md](fast-workflow.md) | Set them back to `not found yet` and search again before asking the user |
| Sizes | Each has a state under the new rules | Reuse the marks and tape lengths, run the sizing step, and give each a state. Don't carry over one accuracy figure for the whole object |
| Cameras | The marks, photos and crops behind them are known | Solve again from the same photos |
| Rough model | It agrees with the new sizes and the matched views | Correct the values that are off. Don't build it again |
| Finished parts | They open, pass the mesh check, and fit the new sizes | Return only the parts a changed size touches. Scale or edit before you rebuild |
| Materials and light | The shape and cameras they were matched with still hold | Check them again after the shape is final |
| Renders | Made from the version you are keeping, and complete | Render again at the end |
| Reviews and judging | They name the exact version you are keeping | Keep them as history. They don't count for a newer version |
| Unfinished job | Its input hasn't changed | Start it again as a new job. Finished frames are used if model and settings are the same |

A size that moves by less than its own range is no reason to change a good part.

If the sizing step can't run because there are too few marks, photos or tapes, keep the model, call the sizes `estimated` or `not established`, and add what is missing to the one request. Work on what doesn't depend on it.

Older projects may have claims in `work/locks/render` without an `owner.json`. Remove one only after checking that its Blender process is gone.

## 4. Write it down and tell the user

Add to `job.md`:

```text
## Moved to the fast workflow, <date>
Kept: ...            Checked again: ...            To redo, and why: ...
Original folder: ... Working folder: ...
Current good version: ...
Next step: ...
```

Then tell the user in a few lines what was kept, what is checked again and why, and what happens next. Ask only about real conflicts, together in one message.

## 5. Go on

Start at the first stage in [fast-workflow.md](fast-workflow.md) that isn't complete. For a project with a finished rough model that is usually the sizing gate and the matched-view review, and then only the parts that fail. Furniture also needs [furniture.md](furniture.md).

Times before the move and after it aren't comparable with a fresh run. Note them separately.
