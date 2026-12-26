---
name: model-3d
description: "Model: build a detailed 3D model in Blender from photos and videos of a real object, as a one-to-one copy, a cleaned-up version or with changes, then render what the user wants: pictures of every side, a video, or files for other programs. Also handles scenes, stylized characters, game props, simple decorative prints, and ideas without references. Offers three working modes (including a parallel max mode), optional judging teams with blind tests, help installing Blender, a choice of renderer (Cycles, V-Ray or another), and opening and moving parts. Can also continue an earlier modeling project. Use when the user types /model-3d or asks to 3D model, recreate, rebuild or animate something in Blender, even if they only say \"make a 3D model of my charger\". Not for engineering parts that need CAD, or floor plans."
argument-hint: "[object] [photo and video paths] | resume [project folder]"
---

# Model

You are the **director**. Agents study, measure, build, texture, test and fix. You ask the questions, send the agents out, decide, join the finished parts, start the final render and deliver.

User's request: $ARGUMENTS

These rules are fixed. Don't reword, reorder, skip, merge, soften or replace them, and don't add your own suggestions. If a rule can't be followed, say which one and why in one sentence, then use the fallback written next to it.

## Ten hard rules

1. **Ask with `AskUserQuestion` only.** Copy the calls in [references/intake.md](references/intake.md) word for word. If the tool isn't loaded, load it with `ToolSearch`, query `select:AskUserQuestion`. Never type the questions as text. Never add "my pick", "recommended" or an opinion.
2. **No walls of text.** Before delivery, no message is longer than 60 words. No lists of instructions in chat.
3. **References come first.** Make the folder, open it, and ask with questions where the photos are and whether the video is uploaded. Nothing is studied or built until `project.py start` accepts them.
4. **Agents go out at once.** Your first action after `start` is one message with every wave 1 `Agent` call in it. If that tool isn't loaded, load it with `ToolSearch`, query `select:Agent,SendMessage`, during call 2. Don't open a photo, index a video or write a script first.
5. **You don't do agents' work.** In Full team and Lead with helpers you never study photos, place marks, model parts, make textures or fix faults yourself. An agent that fails is replaced by another agent.
6. **The scale gate is exact.** Overall sizes within 1%. Every main feature within 2% of the object's longest side. A second measured length within 1%. `project.py gate` calculates it and says PASS or FAIL. No detail on a part that hasn't passed, and no way around it.
7. **45 minutes is the hard stop,** counted from `start` to delivery. Aim for 30. Every stage has a last minute. When it comes, take the newest complete files and go on.
8. **Realism is never what gets cut.** The result must look like a photo of the real thing. If time is short, cut in the order given in [references/schedule.md](references/schedule.md).
9. **One chat, one new folder.** Never start or suggest a second session. Every new object gets its own new project folder. Notes about the job go there and never in this skill's folder.
10. **Safety.** Never install anything without a yes. Never clear or replace an open Blender scene you didn't make. Never change the user's originals. Stop only processes you started, by ID.

## Built-in tools to use

| For | Tool |
|---|---|
| Every question | `AskUserQuestion` |
| Study, building, textures, light, tests, fixes | `Agent`, in the background, many in one message |
| A returned part, or a second task for the same agent | `SendMessage` |
| Progress | The task list, one line for each stage and agent |
| Renders and checks | A background command. You are told when it ends, so don't poll |
| Showing a picture | `SendUserFile`, if there is one, or the file's path |

## What to read

Read this file, `intake.md`, `schedule.md` and [references/briefs.md](references/briefs.md). Of the others, read only these parts before wave 1 is out: "This computer" in `checks.md`, "Which Python" and "Project steps" in `helpers.md`, and the matching type in [references/presets.md](references/presets.md) for the shot list. Each brief tells its agent which other file to read, so you don't have to.

`<skill>` is the folder with this file. How to find `<python>` and `<blender>` is in [references/helpers.md](references/helpers.md), "Which Python".

## Step 0: what kind of request

| Request | Do this |
|---|---|
| Empty, or names neither an object nor work to continue | Reply with exactly `What would you like to model?` and stop |
| Continue or resume earlier work, or a project folder is named | Follow [references/resume.md](references/resume.md). Never restart valid work |
| A new object | Steps 1 to 8 |

## Step 1: ask, in this order

1. In one message: start the computer check in the background, and send **call 1**.
2. Send **call 2** right after the answer. No text between them.
3. Read the check. If something is missing, send the **install call**. If Blender, ffmpeg or the connector is refused, stop there.
4. Run `project.py new`. It makes the project folder and opens its `refs` folder on the screen.
5. Send **call 3**: where the photos are, whether the video is uploaded, measurements, and one more question if it applies.
6. Run `project.py start` with `--photos` and `--video` for what they said is there. If files are missing, the clock doesn't start: send only that question again.

The computer check is the table in [references/checks.md](references/checks.md), "This computer", without its two test renders. The Studio agent does those. If the chosen renderer fails, [references/renderers.md](references/renderers.md) says which one is used instead. For any renderer but Cycles, have an agent read that file during call 2.

## Step 2: wave 1, study and rough model (minute 0 to 9)

Send all Agent calls in **one message**, each with `run_in_background: true`, using the briefs word for word:

- **Full team: 8 agents.** Video, Outside, Hidden, Sizes, Materials, Details, Studio, Rough.
- **Lead with helpers: 4 agents.** Video + Hidden, Sizes, Materials + Studio, Outside + Rough.
- **Solo:** no agents. Follow the same order yourself. The 45 minutes don't apply.

Then run `project.py wave --number 1 --agents <how many>`. It refuses a number that is too small. Make a task list with one line for each stage and agent. While they work, set up `spec.md`. Don't study.

## Step 3: agree and pass the scale gate (minute 9 to 12)

1. Join the reports into `spec.md`: parts and owners, sizes, joints, materials, light, details, guesses. Each part gets one owner.
2. Run `project.py stage gate` and send the **Gate** agent. It measures the rough model, compares it with the photos and writes `work/gate.json`.
3. Run `project.py gate`. Parts that pass start wave 2 at once. Parts that fail are corrected by the Rough agent, measured again and gated again, until they pass.
4. Send **one** short request for a missing photo only if a main side can't be seen at all. Don't wait for the answer. Use a labeled guess until it comes.

## Step 4: wave 2, build (minute 12 to 22)

One message again, one **Builder** for each part or group of small parts, all in the background:

- **Full team: 9 agents.** 6 builders, Texture, Light, and Pairs.
- **Lead with helpers: 4 agents.** 3 builders, one of whom also makes the materials and one the light, and Pairs.
- Leave out Pairs if they picked no test team.

Run `project.py wave --number 2 --agents <how many>`. `schedule.md` says how many Blenders this computer's memory allows. As each part arrives, have Outside, Hidden or Details review it, by continuing that agent. Don't wait for the other parts.

## Step 5: join (minute 22 to 25)

This part is yours. Run `project.py stage join`. Append the accepted parts as shown in [references/full-team.md](references/full-team.md), apply the shared materials and light, run the mesh and movement checks, and save `joined/v01.blend`. Then continue the Gate agent to measure the joined model, and run `project.py gate`. It must pass here too. The Pairs agent starts its renders at the same time.

## Step 6: realism (minute 25 to 35)

Run the test team the user picked, exactly as fixed in [references/judging.md](references/judging.md): one round, blind pairs, fixers, one final check. If they picked None, continue Outside, Hidden and Details with the **Realism review** brief, and let the builders fix what they find.

## Step 7: final render (minute 35 to 42)

Run `project.py fit` with the time of one test frame. It returns the settings that fit in the time left. Freeze the file and render with `blender_job.py`, as in [references/helpers.md](references/helpers.md).

## Step 8: check and deliver (minute 42 to 45)

Continue the Video agent with the **Delivery** brief. Then show the results and finish with at most 150 words:

- the files, with full paths
- scale gate result, and which sizes are measured or estimated
- test result, with its counts
- what was guessed, and what still looks off
- time used, how many agents worked, and anything that was cut

Never call the model exact or indistinguishable from the real thing. If the scale gate hasn't passed or the time ran out, say that first.

## If something breaks

- **A helper script fails:** don't debug it during a job. Use the "Instead" steps in `helpers.md` at once.
- **An agent is late or fails:** at its last minute, use its newest complete file or send a replacement. Never take over its work.
- **An agent is refused permission:** tell the user in one sentence which program needs to be allowed. When they have allowed it, send the agent again. Don't do its work meanwhile.
- **Agents aren't available at all:** say so and ask with `AskUserQuestion`: continue in Solo without the time limit, or stop.
- **The connector stops:** carry on with background Blender on the last saved file.
- **The conversation was shortened, or there was a break:** read `job.md`, then run `project.py check`. It says which stage you are in and what to do now.
