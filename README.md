# Model: a Claude Code skill for Blender

Type `/model-3d`, give Claude photos and videos of an object, and it builds a 3D model of it in Blender on your own computer. You decide whether it should be a one-to-one copy, a cleaned-up version or a changed one, and whether you want pictures, a video or a file for another program. Up to 27 subagents do the work, in parallel where they can. The Claude you talk to directs them and joins their parts.

This is an early version. It hasn't completed a full job from real photos. A test of the previous version on a Mac failed: it asked its questions as one long text, sent no agents and was stopped by hand. This version replaces those rules and hasn't been run yet. See [Limitations](#limitations) before you rely on it.

The folder holds Markdown instructions and seven short Python files in `scripts/`. They make the project folder, keep the clock and the scale gate, index videos, work out sizes from photos, render the model from the photos' viewpoints, and keep background Blender jobs recoverable. They use no network, install nothing and don't change your photos, videos or Blender files. You can read them before you use the skill. Claude also writes Python while it works, because that is how it controls Blender.

## What you need

| Requirement | Notes |
|---|---|
| Claude Code | It needs subagents and clickable questions, except in Solo |
| Blender | Tested with 5.3.1 only. The connector below needs 5.1 or newer, and Blender 5 on a Mac needs Apple silicon |
| [Blender MCP](https://www.blender.org/lab/mcp-server/) | Blender Lab's add-on and server. It also needs uv to set up, and uv brings its own Python if there is none |
| ffmpeg and ffprobe | Must run from a terminal. Reading HDR phone video also needs the `zscale` filter |
| Graphics card | Optional, but rendering takes much longer without one |
| V-Ray or another renderer | Optional. V-Ray needs a Chaos account and license |
| Free disk space | At least 5 GB |

You don't need to install Python yourself. If Blender, ffmpeg, the connector or something they need is missing, Claude offers to install it from the official source and waits for your yes. Then it does the work, on Windows or a Mac, and you only handle passwords, license questions and pop-ups. It finds your graphics card, folders and versions by itself. The steps are in `references/install.md` if you'd rather do it by hand.

The Blender MCP can run any Python code inside Blender, so keep it on your own computer and save your open project before you start.

## Install

Copy the whole `model-3d` folder so that `SKILL.md` ends up here:

- Windows: `%USERPROFILE%\.claude\skills\model-3d\SKILL.md`
- macOS: `~/.claude/skills/model-3d/SKILL.md`

If you're replacing an older version, move the old folder out of `skills` first so none of its files are left behind. Your modeling projects live elsewhere and aren't touched. To use the skill in one project only, copy it to `.claude/skills/model-3d/` in that project instead.

If the command doesn't appear, run `/reload-skills` or restart Claude Code. It's called `/model-3d` because Claude Code already uses `/model` to switch AI models.

### Check the scripts, if you like

This is optional and never part of a job. Run it with the Python inside Blender's own folder. It uses made-up data in a new folder and prints PASS or FAIL for each check. Claude can find the paths and run it for you.

On a Mac, the usual paths look like this:

```bash
PY=$(ls /Applications/Blender.app/Contents/Resources/*/python/bin/python3.* | grep -v config | head -1)
"$PY" ~/.claude/skills/model-3d/scripts/self_test.py --work ~/model-3d-self-test --blender /Applications/Blender.app/Contents/MacOS/Blender
```

On Windows, in PowerShell, with your own Blender version:

```powershell
& "C:\Program Files\Blender Foundation\Blender 5.3\5.3\python\bin\python.exe" "$env:USERPROFILE\.claude\skills\model-3d\scripts\self_test.py" --work "$env:USERPROFILE\model-3d-self-test" --blender "C:\Program Files\Blender Foundation\Blender 5.3\blender.exe"
```

The work folder must be new or empty. If a script fails, Claude can still follow the written steps that it replaces.

## Use

```text
/model-3d
/model-3d my phone charger
/model-3d my earbud case "C:\photos\case"
/model-3d resume "<project folder>"
```

### 1. Answer the questions

Claude asks with clickable questions, in up to three short sets, and each one only once. You can always type your own answer.

1. **The result:** which version, any changes, pictures or video or a file, and the background.
2. **How to work:** build team, test team, renderer, and how much of your computer it may use.
3. **Your files:** where your photos are, whether your video is uploaded, and your two tape measurements.

For the third set, Claude makes a new project folder and opens it on your screen. Put your photos and video in `refs`, or type the folder where they are. The file `WHAT TO PUT HERE.txt` lists the shots, and `measurements.txt` has two lines to fill in.

| Build team | Agents | How |
|---|---|---|
| Full team (max) | 18 | 8 study at once, 1 checks the scale, 9 build at once |
| Lead with helpers | 9 | 4 study at once, 1 checks the scale, 4 build at once |
| Solo | 0 | One model does everything, with no time limit |

| Test team | Agents | How |
|---|---|---|
| Max | 9 | 5 test, 3 fix, 1 tests again |
| Medium | 5 | 2 test, 2 fix, 1 tests again |
| Small | 2 | 1 tests, 1 fixes |
| None | 0 | The build team reviews its own work |

Full team with the Max test team is 27 agents. They work in waves, because builders need the study first and testers need the model.

### 2. The work

The clock starts when your files are in. Claude aims for 30 minutes and stops at 45.

| Minute | What happens |
|---|---|
| 0 to 9 | Agents study every side, compare every video frame, work out sizes and colors, set up the studio and build a rough model, all at once |
| 9 to 12 | Scale gate |
| 12 to 22 | Agents build the parts, materials and light at once |
| 22 to 25 | The parts are joined and measured again |
| 25 to 35 | Realism test, fixes, final check |
| 35 to 45 | Final render, check, delivery |

**Scale gate.** Overall height, width and depth must be within 1%, every main feature within 2% of the longest side, and a second measured length within 1%. A script calculates it. No part gets detail before it passes.

**Realism test.** Testers get pairs of one real photo and one render and must say which is real, without being told. What gives the render away gets fixed. There is one round and one final check, always done the same way.

**If time runs short,** extras go first, then video settings, then picture size. The scale gate, materials, light and the test you picked are never cut.

If V-Ray or another renderer doesn't work on your computer, Claude switches to the next one that passes a test picture, usually Cycles, and tells you what changes. V-Ray's free edition stops at 2560 x 2560 and can't render in the background.

### Where things are saved

Every new object gets its own new folder in `3d-models` in your home folder. It isn't mixed with earlier projects. Keep it out of OneDrive, iCloud and other synced folders, because syncing can lock or remove files during a render.

`job.md` in that folder holds the notes about that one job: your answers, the times and the scale gate results. Claude uses it to carry on after a break. It never changes the skill.

Rendering happens on your computer, but Claude has to see your photos and video frames to work from them, so they are sent to Anthropic like anything else you show Claude.

Claude Code may ask before it runs commands. Agents in the background can get stuck on such a request, so allow Blender, ffmpeg and the skill's scripts in your own settings before a timed run.

### Continue an older project

`/model-3d resume "<project folder>"` picks up earlier work, also from an older version of this skill. Four agents open what exists and mark it keep, correct or redo. Valid work stays, and you aren't asked the opening questions again. The model must pass the same scale gate before the work goes on. The project stays in its own folder.

### Test it

Start a new chat with an object you haven't modeled. Measure one extra length and keep it to yourself until the end. `references/benchmark.md` lists what to check: first whether the rules were followed, then the result, then the time.

## Limitations

The skill is written for different computers, but everything so far was tested on one Windows 11 PC with Blender 5.3.1 and an AMD graphics card. NVIDIA, Intel and Apple graphics haven't been tried. Short test renders, stopping and resuming, spotting damaged reference files, and the mesh and movement checks all worked there.

The methods behind the video index and the sizing step were tried as prototypes on that PC, with simulated photos and clips. The index kept all 24 of 24 short looks under a seat, where 20 evenly spaced frames kept 5. The sizing checks missed two tapes that were wrong by the same share, and once missed the effect of a wide lens, which the script now accounts for. They noticed the other planted problems. The scripts here were rewritten from those prototypes and extended. They have only had a syntax check.

The 45 minutes are a rule Claude has to follow, and the clock tells it when to stop. That can't make a slow computer faster, and nobody has shown yet that a very realistic result fits into that time. On a slower graphics card, the video may get smaller or have fewer samples. The script can refuse a step when agents are missing or the gate hasn't passed, but only if Claude runs it and gives it true numbers.

These haven't been tested:

- the seven scripts in `scripts/`, on any computer, including the self-test
- the new order of work, the clickable questions, the agent waves, the clock, and continuing an older project
- whether Claude Code can run all agents of a wave at the same moment on your plan and computer
- the matched-view review, and the effort levels for agents
- iPhone HEIC photos, and the video index and sizing step on real photos and video
- how long a job takes, and how good it gets in that time
- a complete job from real photos, or a full set of final-quality pictures or video
- installing anything: Blender, ffmpeg, Python, uv or the connector. The steps come from the official pages, but none of the install commands has been run on Windows or a Mac
- the realism test with any team size, on real photos
- V-Ray or any other renderer, and full pictures in Eevee. Finding the graphics card and the fallback were tested on a simple scene, with a made-up engine name standing in for the one that fails, not with a real V-Ray failure or on a Mac. The V-Ray guidance comes from Chaos's own pages, which don't agree on whether it can use the graphics part of a Mac
- matching the light and colors of a real photo. The calculation worked on a computer-made test photo
- Full team with real agents. Only the file handling was tested, using separate Blender processes
- the memory limit in gentle mode
- spotting mirrored, rotated or wrong-object photos
- the presets for scenes, characters, game files and prints
- anything on macOS

One finished project that didn't use this skill gave a useful warning. Its renders passed as photos when shown alone, but a tester picked the real photo in all six side-by-side pairs. Don't count on a perfect copy.

Testers aren't fully blind, because some background text can reach them. In earlier color tests in the plain studio, a mid-tone came out close but bright orange and white didn't. Limits marked * in the reference files are starting values that still need testing on real projects.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/intake.md` | Every question, word for word, and what is fixed |
| `references/schedule.md` | The clock, the exact scale gate, agent numbers, and what is cut first |
| `references/briefs.md` | What each agent is told, word for word |
| `scripts/project.py` | New folder, reference check, clock, agent waves, scale gate and render settings |
| `references/resume.md` | Continuing an older project under the current rules |
| `references/helpers.md` | How to use the scripts, and what to do without them |
| `references/furniture.md` | Extra steps for chairs, tables and the like |
| `references/benchmark.md` | Checking a run: rules, result, time |
| `scripts/video_index.py` | Compares every frame of a video and makes sheets of the sharpest ones |
| `scripts/size_check.py` | Works out cameras and sizes from marked photos, with a state for each size |
| `scripts/matched_views.py` | Renders the model from each photo's viewpoint, beside it and on top of it |
| `scripts/blender_job.py` | Runs background Blender jobs that can be resumed, and limits heavy ones |
| `scripts/self_test.py`, `scripts/_shared.py` | The optional check for the other scripts, except `project.py`, and code they share |
| `references/install.md` | Installing Blender, ffmpeg, Python and the connector, with your permission |
| `references/presets.md` | Shot list and what to watch, by type of object |
| `references/outputs.md` | Kinds of results: fixed settings, how to make and check them |
| `references/modeling.md` | Choosing a method, rough model, mesh and movement checks |
| `references/blender-notes.md` | Blender 5 changes, matching photos |
| `references/modes.md`, `references/full-team.md` | The three modes, and how parallel agents work together |
| `references/renderers.md` | Cycles, V-Ray and other engines: licenses, setup, conversion and fallback |
| `references/studio.md` | Plain background, lights, camera angles and paths |
| `references/light-matching.md` | Finding a photo's light and an object's real colors, and comparing part by part |
| `references/checks.md` | Checks before starting, during renders and before delivery |
| `references/judging.md` | The realism test with blind pairs, and the fixes |

## Attribution and license

This skill has no license yet. Until the owner adds a `LICENSE` file, others have no general permission to reuse it.

It includes nothing from other projects, but it relies on software you install yourself, each under its own license:

- [Blender](https://www.blender.org/about/license/): GNU GPL
- [Blender MCP](https://projects.blender.org/lab/blender_mcp): ships with the GNU GPL version 3
- [ffmpeg](https://ffmpeg.org/legal.html): LGPL or GPL, depending on the build
- [V-Ray for Blender](https://www.chaos.com/vray/blender), if you choose it: commercial software under Chaos's license agreement

Some of the modeling and photo advice draws on published guidance:

- [Blender manual](https://docs.blender.org/manual/en/latest/): booleans, F-curves, baking, instances, color spaces, scripting and security
- [Khronos 3D Commerce asset guidelines](https://github.com/KhronosGroup/3DC-Asset-Creation/blob/main/asset-creation-guidelines/RealtimeAssetCreationGuidelines.md)
- [Pixar OpenSubdiv modeling tips](https://graphics.pixar.com/opensubdiv/docs/mod_notes.html)
- [Fraser, Photogrammetric Week 2015](https://phowo.ifp.uni-stuttgart.de/2015/presentations/260Fraser.pdf)
- [Apple Object Capture](https://developer.apple.com/videos/play/wwdc2023/10191/) and the [COLMAP tutorial](https://colmap.github.io/tutorial.html)
- [Intel Open Image Denoise](https://www.openimagedenoise.org/documentation.html)

Blender, Claude and other product names belong to their owners, and this project isn't affiliated with them.

The photos, logos and product designs you model may belong to someone else, so check before publishing a model of a branded product.
