# Continue an existing project

For work that already exists, also from an older version of this skill, such as a half-finished chair on a Mac. **Keep everything that is still valid. Never restart, and never ask the opening questions again.** All ten hard rules apply here too: agents do the work and you direct.

Resumed work stays in its own project folder. Only new objects get a new folder.

## 1. Find it and make it safe (you, 3 minutes, before the clock starts)

1. If the folder isn't clear, ask once with `AskUserQuestion`: "Which project folder should I continue?", header `Project`, with up to four of the newest folders in `3d-models` as options. The user can type another path.
2. Read `job.md` and `spec.md`. If there is no `job.md`, make one and say what is unknown.
3. Look for running work with `blender_job.py status`, the process IDs in `job.md`, and the open Blender. Leave a running render alone. Treat an open scene as unsaved work. If files changed in the last few minutes and you didn't do it, another session is working there. Ask before going on.
4. Copy `job.md`, `analysis.md` and `spec.md` to `work/before-update-<date>/`. Older files stay where they are. New work gets new version numbers.
5. If the folder is synced online, copy the whole project to `3d-models` in the home folder, compare the number and size of files, open the newest `.blend` from the copy, and continue there. The old folder stays as it is. If something is still running there, wait for it.
6. Make the folders that are missing (see [full-team.md](full-team.md)). If photos and videos are elsewhere, copy them into `refs`.
7. Which choices are missing? Ask only those, with the matching question from [intake.md](intake.md), word for word. An older project usually lacks the build team and the test team.

## 2. Take stock (4 agents in one message, 5 minutes)

Each opens the files and decides by looking, because a note that says "done" isn't enough. Each writes `analysis/resume-<topic>.md` with one line per item: **keep**, **correct** or **redo**, and why. In Solo you do this yourself.

> Look at `<topic>` in `<project>`, from earlier work. Read `<skill>/references/resume.md`, section 2. Open each file, compare it with the photos, and mark it keep, correct or redo with a reason. When in doubt between redo and correct, correct. Change nothing.

| Agent | Looks at | Keep it if | Otherwise |
|---|---|---|---|
| References | Photos, videos, video review, surfaces noted as missing | They open at full size, and every frame of each clip was compared | Index the clips now. Set "missing" back to "not found yet" and search again |
| Sizes | Tapes, marks, cameras, sizes | The photos and crops behind them are known | Reuse marks and tapes and run the sizing step. One accuracy figure for the whole object isn't carried over |
| Model | Rough model, parts, joints | They open, pass the mesh check and fit the photos | Correct the values that are off. Rebuild a part only if correcting would take longer |
| Look | Materials, textures, light, renders, reviews | Made with the version that is being kept | Check materials again after the shape is final. Render again at the end. Old test results are history and don't count for a newer version |

## 3. Start the clock at the right stage

Pick the first stage that isn't complete:

| What exists | Command |
|---|---|
| Only photos, or no usable rough model | `start --resume-at study`, and give each wave 1 agent the earlier files to build on |
| A usable rough model | `start --resume-at gate` |
| Rough model and some finished parts | `start --resume-at build` |
| All parts, not joined or not checked | `start --resume-at join` |
| A joined model that only needs realism and renders | `start --resume-at join` as well, because the joined model must pass the gate first |

The clock then begins at the last minute of the stage before, so less time is left in all: 33 minutes from `build`, for example. Earlier waves count as done. **The scale gate never does.** Send the Gate agent for the current model first and run `project.py gate`, with the same exact limits: 1% overall, 2% for main features, 1% for the second length.

Then send agents only for what failed or was marked correct or redo, all in one message. A part that passes and is marked keep isn't touched. A size that moves by less than its limit is no reason to change a good part.

An old claim in `work/locks/render` without an `owner.json` may be removed only after checking that its Blender process is gone.

## 4. Write it down

Add to `job.md`:

```text
## Continued with the fixed rules, <date>
Kept: ...        To correct: ...        To redo, and why: ...
Original folder: ...        Working folder: ...
Current good version: ...        Resumed at stage: ...
```

Tell the user in at most 60 words what is kept, what is corrected, and at which stage the work goes on. Then carry on with the step in `SKILL.md` that belongs to that stage.
