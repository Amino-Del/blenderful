---
name: model-3d
description: "Model: build a detailed 3D model in Blender from photos and videos of a real object, as a one-to-one copy, a cleaned-up version or with changes, then render what the user wants: pictures of every side, a video, or files for other programs. Also handles scenes, stylized characters, game props, simple decorative prints, and ideas without references. Offers three working modes (including a parallel max mode), optional judging teams with blind tests, help installing Blender, a choice of renderer (Cycles, V-Ray or another), and opening and moving parts. Can also continue an earlier modeling project. Use when the user types /model-3d or asks to 3D model, recreate, rebuild or animate something in Blender, even if they only say \"make a 3D model of my charger\". Not for engineering parts that need CAD, or floor plans."
argument-hint: "[object] [photo and video paths] | resume [project folder]"
---

# Model

Turn references of a real object into a detailed Blender model, and into whatever pictures, video or files the user wants from it.

User's request: $ARGUMENTS

Blender, its MCP connection and ffmpeg do the work, with a few small helper scripts in `scripts/`. Commands in the reference files are examples: adapt them to the computer, system and shell in use, and check the result instead of assuming success. Detect paths, graphics card, memory and versions on each computer. Never copy them from an example. Parts of this skill were tested on Windows. The helper scripts and everything on macOS are untested, so say so if it matters.

## Routing

- **Continuing earlier work,** or the project folder already has files: read [references/resume.md](references/resume.md) first and go on from the first unfinished stage. Never restart valid work or ask the opening questions again.
- **New object:** follow the steps below.
- **Comparing speed or quality** with an earlier run: also read [references/benchmark.md](references/benchmark.md).

## Order of work

1. Identify the object
2. Check the computer, then ask everything in one opening message
3. Open and index the references
4. Analyze
5. Size and rough model, at the same time
6. Build parts, join, and review against the photos
7. Materials, light and the main results
8. Extras: judging, second versions, more results

[references/fast-workflow.md](references/fast-workflow.md) says what runs at the same time and what must pass before the next step. Read it after the opening message. Quality comes before speed. Don't promise a finishing time.

Skip any question the user has already answered. If they say "you choose", choose, and tell them what you chose.

Keep `job.md` in the project folder from the first answer on: what the user wants in their own words, their choices, preset, reference list, axes and units, sizes with their state, unclear items, current good version, running jobs, reviews and judge results, light and color records, stage times, next step. A fresh session should be able to continue from it alone. Read it first after any gap.

Send the user a short update at each milestone and before any long wait. If nothing is running, say so or carry on. A silent hour looks like a crash.

## Safety, always

- **Never install anything without a yes.** Say what it is, the version, size and official source. Follow [references/install.md](references/install.md), or [references/renderers.md](references/renderers.md) for V-Ray and other engines. After the yes, do the work for them, in plain words, and leave them only the clicks and passwords that must be theirs.
- **Protect the open scene.** If Blender holds anything beyond the default camera, cube and light, treat it as unsaved work, even if Blender reports no unsaved changes, because scenes made by code don't set that flag. Ask whether to save it and where. A file path you don't recognize may mean another Claude session is using Blender. Never clear or replace it without a yes. If they want it left open, stop using the connector until they have saved and closed it. The MCP can only reach that one Blender.
- **Originals are read-only.** Work on copies of photos, videos and older versions. Delete only files you made.
- **Stop only processes you started,** by their ID, never by name.

## 1. Identify the object

If the request above is empty, or names neither an object nor work to continue, reply with exactly this and stop:

> What would you like to model?

## 2. Check the computer and ask once

Work through "This computer" in [references/checks.md](references/checks.md) without changing anything: Blender, a real MCP call, ffmpeg, graphics card, disk space. Then send **one** opening message as described in [references/intake.md](references/intake.md). It holds every question: version, changes, result, setting, working style, judging, renderer, computer load and folder. It also says what photos, video and measurements to send, and asks for the yes to install what is missing.

- One-to-one copies wear and marks. **Cleaned up never means simplified:** it keeps every part and every detail and leaves out only wear, dirt and production flaws.
- The user picks the working style and the judging. Don't choose for them unless they ask you to, and don't promise that more agents are better or faster.
- There is no default video, and no default purpose. Everything can be answered with something that isn't listed.
- Files go in `3d-models/<object>/` in a local folder that isn't synced, not in OneDrive or iCloud. Say where.

If something needed is missing and they say no to installing it, or something else is broken, explain how to fix it, stop and wait. Don't start building.

**A renderer that fails is the exception.** Switch automatically to the next one that passes a test frame, following "automatic fallback" in [references/renderers.md](references/renderers.md), and tell the user what failed, what you switched to and what changes. The same goes for a failure later in the job.

## 3. Open and index the references

The opening message already asked for what the closest preset in [references/presets.md](references/presets.md) lists. For furniture, [references/furniture.md](references/furniture.md) adds to it. Ask for references for anything else the model must do, such as a button press or a light.

When files arrive, open every photo and check every video as described in [references/checks.md](references/checks.md), "Reference files". Index each video completely with `video_index.py`, look at every sheet, and give each surface a state. Collect everything damaged, weak or missing into one request, and carry on with what doesn't need it. With no references, use the "No references" preset and say the result will be a plausible version, not a copy.

Repeat the plan back in two or three sentences: version, changes, results. Ask about anything that conflicts, such as a one-to-one copy with a new color.

## 4. Analyze all references together

Look at every photo and at still frames from every video before deciding anything, because one angle often corrects another. You see video as separate frames and can't hear it, so search full-size frames around fast movement. Write `analysis.md`:

- **Do they agree?** Flag any photo that is mirrored (backwards text), rotated, or shows a different object or state. Ask which one wins. Check that lids, wheels and other moving parts stand in the same position in every photo. If not, note the position for each one.
- **Each side:** front, back, left, right, top, bottom, and inside if it opens.
- **Dimensions** in mm, each with its own state: *checked*, *estimated ±x%* or *not established*, as defined in `fast-workflow.md`. Never one accuracy figure for the whole model.
- **Materials:** color, finish, texture, how highlights behave. A photo's color includes the room light. Note any surface whose real color is known.
- **Light in each photo:** where the highlights and shadows say it comes from.
- **Text and markings:** exact wording, position, size, and whether printed, engraved or raised.
- **Motion:** pivot, axis, angle, timing, and what moves with what.
- **Not clearly shown:** everything the references miss, blur or contradict.

Show the user that last list. Ask for another photo if a gap is prominent. Otherwise state the assumption and continue. Never invent wording, serial numbers or logos.

## 5. Size and rough model

Read [references/modeling.md](references/modeling.md) to choose a method for each part, [references/blender-notes.md](references/blender-notes.md) before writing Blender code, and [references/modes.md](references/modes.md) for how to split the work. In Full team, also read [references/full-team.md](references/full-team.md).

- Work out real sizes with `size_check.py` **while** the rough model is built from the tape lengths. Keep sizes as named values, so a correction changes one number.
- Real size in meters, front facing -Y, resting on z = 0, every part in a collection named `Model`, clear object names.
- **Gate:** no detail on a part until its sizes are `checked` or `estimated`, the rough-model table in `modeling.md` passes, and the matched-view review found no serious fault.

## 6. Build parts, join and review

- Use the Blender MCP for modeling, inspection and quick views, and background Blender through `blender_job.py` for heavy or separate work. One heavy job at a time, unless a measurement on this computer allows more.
- Run the mesh check on each finished part and the movement sweep on anything that moves.
- Then edge rounding, seams and openings, small features.
- **Changes:** build only the ones agreed, and list them in `job.md` so nobody corrects them back.
- Save a numbered version after each stage. Change one thing at a time, compare with the last good version, and go back if it got worse.
- After joining, repeat the scale check and the matched-view review with someone who didn't build it. In Solo, do it yourself and say it wasn't independent.

## 7. Materials, light and the main results

Materials, text and wear come now. To match a photo's light and colors, follow [references/light-matching.md](references/light-matching.md), then do the matched comparison in [references/judging.md](references/judging.md) and fix what it finds. A cleaned-up version keeps slight unevenness in the surface and gloss, or it looks computer-made.

Make the results the user chose, as described in [references/outputs.md](references/outputs.md).

1. Use the renderer they picked. The studio and commands in this skill are for Cycles, and [references/renderers.md](references/renderers.md) says what changes for others.
2. Build the setting they picked. [references/studio.md](references/studio.md) has the plain studio, camera angles and camera paths. For a setting like their photos, use `light-matching.md`.
3. Render a quick, small version of each result and show it. Check that every promised side, detail and movement appears and nothing is cut off.
4. Time a few final-quality frames, tell the user the estimated wait, then render in the background, if the renderer's license allows it.
5. Follow the render and delivery lists in [references/checks.md](references/checks.md). "Finished" messages have been wrong before, so check the files.

## 8. Extras

Judging, a second version, more videos and exports come after the main model has passed, unless one of them is the main result. Everything the user chose still gets made. For **Both**, save the one-to-one model and clean a copy.

If they chose judging, run the team and methods they picked in [references/judging.md](references/judging.md). After any fix, look again: a change made after the last check is untested, so say so in the report. Agreed changes and removed wear are not faults.

Finish with the full paths of the `.blend` and every result, what matches the references, the state of each main size, which changes were made, which renderer was used and any switch, what was guessed or still looks off, and review and judge results with their limits. Don't call the model exact or indistinguishable from the real thing. Say what was checked.

## Scripts and code

[references/helpers.md](references/helpers.md) explains the scripts: `video_index.py`, `size_check.py`, `matched_views.py`, `blender_job.py` and `self_test.py`. Run the self-test once on each computer. If one fails, use the written steps there instead, and tell the user.

Modeling through the MCP always involves some Python. Beyond that and the helper scripts, prefer a plain command or a direct look. If a task needs another calculation or long loop:

- tell the user in one sentence what it does and why
- save it in the project's `work` folder so they can read it
- use only Blender's own Python, with no downloads, installs or network access
- never have it delete or change anything outside the project folder
