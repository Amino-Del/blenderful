---
name: model-3d
description: "Model: build a detailed 3D model in Blender from photos and videos of a real object, as a one-to-one copy, a cleaned-up version or with changes, then render what the user wants: pictures of every side, a video, or files for other programs. Also handles scenes, stylized characters, game props, simple decorative prints, and ideas without references. Offers three working modes (including a parallel max mode), optional judging teams with blind tests, help installing Blender, a choice of renderer (Cycles, V-Ray or another), and opening and moving parts. Use when the user types /model-3d or asks to 3D model, recreate, rebuild or animate something in Blender, even if they only say \"make a 3D model of my charger\". Not for engineering parts that need CAD, or floor plans."
argument-hint: "[object] [photo and video paths]"
---

# Model

Turn references of a real object into a detailed Blender model, and into whatever pictures, video or files the user wants from it.

User's request: $ARGUMENTS

This skill contains instructions only, no program files. Blender, its MCP connection and ffmpeg do the work. The commands in the reference files are examples: adapt them to the computer, system and shell in use, and check the result instead of assuming success. Detect paths, graphics card, memory and versions on each computer. Never copy them from an example. Parts of this skill were tested on Windows. Nothing was on macOS, so say so if the user is on a Mac.

## Order of work

1. Identify the object
2. Ask what they want
3. Choose mode, judging, renderer and computer load
4. Check the computer, and install what's missing if allowed
5. Get references and details
6. Analyze
7. Build
8. Judge and refine
9. Render and deliver

Don't build anything before the checks in steps 4 and 5 pass. Skip any question the user has already answered. If they say "you choose", choose, and tell them what you chose.

From step 3 on, keep `job.md` in the project folder: what the user wants in their own words, their choices, preset, reference list, axes and units, dimensions with confidence, unclear items, current good version, running jobs with their process IDs, judge results, light and color records, next step. A fresh session should be able to continue from it alone. Read it first after any gap.

Send the user a short update at each milestone and before any long wait. If nothing is running, say so or carry on. A silent hour looks like a crash.

## 1. Identify the object

If the request above is empty or names no object, reply with exactly this and stop:

> What would you like to model?

## 2. Ask what they want

Don't assume a purpose, a style or a video. Ask these in one `AskUserQuestion` call, or as plain text if that tool is unavailable. It adds a free-text choice to every question, so treat the options as examples. Adapt them to the object and leave out what doesn't fit.

**"Which version do you want?"** (header `Version`)

| Option | Description to show |
|---|---|
| One-to-one | Copies the real object as your photos show it, including wear, marks and small flaws. |
| Cleaned up | The same shape, parts, markings and level of detail, made to look its best: no scratches, dirt or molding flaws. |
| Both | One-to-one first, then a cleaned-up copy. Takes longer. |

Cleaned up never means simplified. It keeps every part and every detail.

**"Do you want anything changed from the real one?"** (header `Changes`)

| Option | Description to show |
|---|---|
| No changes | Keep the design as it is. |
| Minor changes | For example a color, some text, a finish or one small feature. |
| Bigger changes | Different parts, proportions or function. A sketch helps. |

**"What would you like to end up with?"** (header `Result`, more than one allowed)

| Option | Description to show |
|---|---|
| Pictures of every side | Still pictures from all around, plus any close-ups you want. |
| Video going around it | One steady turn around the model. |
| Video with details | Close-ups, or parts opening and moving. |
| File for elsewhere | For a game, website, AR, 3D printing or more editing. |

Mention that the Blender file is always included, and that they can describe something else.

**"What should it look like around the model?"** (header `Setting`, skip it if they only want a file)

| Option | Description to show |
|---|---|
| Plain white | Clean studio look. |
| Other plain background | Dark, colored or transparent. |
| Like your photos | Similar light and surroundings. |
| You choose | I'll pick what suits the object. |

## 3. Choose mode, judging, renderer and load

Ask these in one `AskUserQuestion` call, or as plain text. The user picks the mode and the judging, so don't choose for them unless they ask you to.

**"How should I work on this?"** (header `Mode`)

| Option | Description to show |
|---|---|
| Full team (max) | Several subagents build separate parts at the same time, and other agents review each part and the joined model. Highest usage. Aims to be faster and better on objects with several parts, though neither is guaranteed. |
| Lead with helpers | One model plans and builds, using subagents only where useful, such as research, splitting work or fixes. Medium usage. |
| Solo | One model does everything, no subagents. Lowest usage. Slower on complex objects. |

**"Do you want blind tests or other independent judging?"** (header `Judging`)

| Option | Description to show |
|---|---|
| Yes, with blind tests | Agents see real photos and renders mixed together and say which is which, without being told. Others fix what gives the model away. Needs real photos. |
| Yes, but not blind | Agents look at the model openly, on its own or beside your photos, and others fix what they find. |
| No, self-review only | No extra agents. I compare renders with your references myself, and in Full team the review agents do too. Weaker, because we know which image is the render. |

**"Which renderer should make the final pictures?"** (header `Renderer`, skip it if they only want a file)

| Option | Description to show |
|---|---|
| Blender Cycles | Built in, free, realistic. The only one this skill has been tested with. |
| V-Ray | Separate program from Chaos. Needs an account, a license and setup at the screen. Not tested here. |
| Blender Eevee | Built in and quick, less exact light and reflections. Not tested here. |
| You choose | I'll pick what suits the result. |

Mention that they can type any other engine, such as Octane or Redshift. For anything but Cycles, read [references/renderers.md](references/renderers.md) now, because the license can decide what is possible. V-Ray's free edition, for example, can't render in the background. Say that if their choice doesn't work on this computer, you will switch to the next renderer that does and tell them.

**"How much of your computer may I use?"** (header `Load`)

| Option | Description to show |
|---|---|
| Gentle | Lower priority and memory use, so you can keep working. Slower. |
| Full speed | Fastest renders. The computer may feel slow meanwhile. |

More subagents give more separate looks at the object, which may catch more. Don't promise a better or faster result: it hasn't been measured, and in earlier projects some fixes made things worse. If the user picks Solo with judging, mention in one line that the judging team will be the only subagents, then carry on without waiting.

**If they want judging,** ask the short setup questions in [references/judging.md](references/judging.md), "How to judge". It is one more call, starting with the team size: Max (about nine agents), Medium (about five) or Small (about two). Any size works with any mode. Don't ask it otherwise.

Files go in `3d-models/<object>/` in the current project. Say so before asking. If the session folder is temporary, ask one short separate question first: `3d-models/<object>` in their Documents folder, or the temporary one? Create the folder and `job.md` once that is settled.

## 4. Check the computer, and install what's missing

Work through "This computer" in [references/checks.md](references/checks.md): Blender, a real MCP call, ffmpeg, graphics card and disk space. Finish the whole list so the user gets one complete report. Do this before asking for photos and videos, so nobody gathers files for a computer that can't do the job.

**If Blender, ffmpeg, the connector or the chosen renderer is missing, offer to install it.** Say what it is, the version, the size and the official source, then wait for a yes. Follow [references/install.md](references/install.md), which has the steps for Windows and macOS and says when Python is needed, or [references/renderers.md](references/renderers.md) for V-Ray and other engines. Never install anything without that yes, and let the user answer administrator prompts and license questions. After the yes, do the work for them, in plain words, and leave them only the clicks and passwords that must be theirs. If they say no, or something else is broken, explain how to fix it, stop and wait. Don't start building.

**A renderer that fails is the exception.** Switch automatically to the next one that passes a test frame, following "automatic fallback" in [references/renderers.md](references/renderers.md), and tell the user what failed, what you switched to and what changes. The same goes for a failure later in the job.

**Protect the open scene.** If Blender holds anything beyond the default camera, cube and light, treat it as unsaved work, even if Blender reports no unsaved changes, because scenes made by code don't set that flag. Ask whether to save it and where. A file path you don't recognize may mean another Claude session is using Blender. Never clear or replace it without a yes. If they want it left open, stop and ask them to save and close it when ready, because the MCP can only reach that one Blender.

## 5. Get references and details

Read [references/presets.md](references/presets.md), pick the closest preset or combine two, and ask for what it lists. The two most common:

- **Simple object, like a charger:** a video showing a 360-degree view of all sides.
- **Object that opens, like a case:** still photos and video of all sides, including a 360-degree view as it opens and closes.

Ask for references for anything else the user wants the model to do, such as a button press or a light (photos of it on and off, and a clip if it blinks or fades). In the same message, ask only what applies from this list, and accept "you choose" for any of it:

- What must it get right? Is there anything else you have in mind?
- What exactly should change, if they want changes?
- The questions for their chosen result, from [references/outputs.md](references/outputs.md).
- One or two real measurements, such as height and width? A second one lets me check the first. Otherwise I build at a plausible real size and mark it as estimated.
- For areas the references hide: more photos, a labeled guess, or left plain? Otherwise a labeled guess.

For one-to-one or "like your photos", also ask for a sheet of plain white paper in one photo, under the same light as the object. It gives a known white for matching colors.

Ask for file paths or a folder, then stop and wait. When they arrive, open every photo and video as described in [references/checks.md](references/checks.md), "Reference files", and ask again for any that are damaged. With no references, use the "No references" preset and say the result will be a plausible version, not a copy.

When everything has arrived, repeat the plan back in two or three sentences: version, changes, results. Ask about anything that conflicts, such as a one-to-one copy with a new color.

## 6. Analyze all references together

Look at every photo and at still frames from every video before deciding anything, because one angle often corrects another. You see video as separate frames and can't hear it, so take more frames around fast movement. Write `analysis.md`:

- **Do they agree?** Flag any photo that is mirrored (backwards text), rotated, or shows a different object or state. Ask which one wins. Check that lids, wheels and other moving parts stand in the same position in every photo. If not, note the position for each one.
- **Each side:** front, back, left, right, top, bottom, and inside if it opens.
- **Dimensions** in mm, each marked *measured* (given, or agreeing in two or more views), *estimated* (one view, or a standard part size) or *unknown*.
- **Materials:** color, finish, texture, how highlights behave. A photo's color includes the room light. Note any surface whose real color is known.
- **Light in each photo:** where the highlights and shadows say it comes from.
- **Text and markings:** exact wording, position, size, and whether printed, engraved or raised.
- **Motion:** pivot, axis, angle, timing, and what moves with what.
- **Not clearly shown:** everything the references miss, blur or contradict.

Show the user that last list. Ask for another photo if a gap is prominent. Otherwise state the assumption and continue. Never invent wording, serial numbers or logos.

## 7. Build

Read [references/modeling.md](references/modeling.md) to choose a method for each part, [references/blender-notes.md](references/blender-notes.md) before writing Blender code, and [references/modes.md](references/modes.md) for how to split the work. In Full team, also read [references/full-team.md](references/full-team.md). To match the light and colors of a photo, follow [references/light-matching.md](references/light-matching.md).

- Use the Blender MCP for modeling, inspection and quick views.
- Real size in meters (estimated if unmeasured), front facing -Y, resting on z = 0, every part in a collection named `Model`, clear object names.
- Build a rough model of the whole object first. Pass the rough-model table in `modeling.md` before adding detail, because everything else sits on it.
- Run the mesh check on each finished part and the movement sweep on anything that moves.
- Then edge rounding, seams and openings, small features, materials, text, wear.
- **Cleaned up:** build the same shapes and markings, and leave out only wear, dirt and production flaws. Keep slight unevenness in the surface and gloss, or it looks computer-made. For **Both**, finish one-to-one first, save it, and clean a copy.
- **Changes:** build only the ones agreed, and list them in `job.md` so nobody corrects them back.
- Save a numbered version after each stage. Change one thing at a time, compare with the last good version, and go back if it got worse.

## 8. Judge and refine

First do the matched comparison in [references/judging.md](references/judging.md) and fix what it finds. In Solo you do it yourself. If the user chose judging, then run the team and methods they picked there. After any fix, look again: a change made after the last check is untested, so say so in the report. With self-review, compare each side with its reference, list differences by size, fix them, and compare again at least once. Agreed changes and removed wear are not faults.

## 9. Render and deliver

Make the results the user chose, as described in [references/outputs.md](references/outputs.md). There is no default video.

1. Use the renderer they picked. The studio and commands in this skill are for Cycles, and [references/renderers.md](references/renderers.md) says what changes for others.
2. Build the setting they picked. [references/studio.md](references/studio.md) has the plain studio, camera angles and camera paths. For a setting like their photos, use [references/light-matching.md](references/light-matching.md).
3. Render a quick, small version of each result and show it. Check that every promised side, detail and movement appears and nothing is cut off.
4. Time a few final-quality frames, tell the user the estimated wait, then render locally in the background, if the renderer's license allows it.
5. Follow the render and delivery lists in [references/checks.md](references/checks.md). "Finished" messages have been wrong before, so check the files.

Finish with the full paths of the `.blend` and every result, what matches the references, which changes were made, which renderer was used and any switch, what was guessed or still looks off, and judge results with their limits. Don't call the model exact or indistinguishable from the real thing. Say what was checked. Offer another kind of result from the same model, since it costs far less than the build.

## When to write code

Blender is controlled with Python, so modeling through the MCP always involves some. Beyond that, prefer a plain command or a direct look. Write a short temporary file only when a task needs a calculation or a long loop that a command can't do, such as solving camera positions from several photos. `modeling.md` contains two short checks written out in full, one for mesh faults and one for moving parts, `light-matching.md` has one calculation for light and colors, and `renderers.md` has a test for finding a renderer that works. Then:

- tell the user in one sentence what it does and why
- save it in the project's `work` folder so they can read it
- use only Blender's own Python, with no downloads, installs or network access
- never have it delete or change anything outside the project folder
