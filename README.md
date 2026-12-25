# Model: a Claude Code skill for Blender

Type `/model-3d`, give Claude photos and videos of an object, and it builds a 3D model of it in Blender on your own computer. You decide whether it should be a one-to-one copy, a cleaned-up version or a changed one, and whether you want pictures, a video or a file for another program. You also decide how much of the work goes to subagents, how hard your computer works, and whether independent judges review the result.

This is an early version. It hasn't completed a full job from real photos yet, nobody has run it on a Mac, and the new helper scripts haven't been run in their current form. See [Limitations](#limitations) before you rely on it.

The folder holds Markdown instructions and six short Python files in `scripts/`. They index videos, work out sizes from photos, render the model from the photos' viewpoints, and keep background Blender jobs recoverable. They use no network, install nothing and don't change your photos, videos or Blender files. You can read them before you use the skill. Claude also writes Python while it works, because that is how it controls Blender.

## What you need

| Requirement | Notes |
|---|---|
| Claude Code | Subagents are needed only for Full team, Lead with helpers and judges |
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

### Check the scripts once

Run this on each computer with the Python inside Blender's own folder. It uses made-up data in a new folder and prints PASS or FAIL for each check. Claude can find the paths and run it for you.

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

Claude looks at what your computer has, then asks everything in one message, so you can answer once and go and take photos. Pick an option, write your own answer, or say "you choose":

- **Version:** one-to-one with wear and marks, or cleaned up to look its best. Cleaned up keeps every part and detail. You can also have both.
- **Changes:** none, minor ones such as a color or some text, or bigger ones.
- **Result:** pictures of every side, a video going around it, a video with close-ups or movement, a file for a game, website, AR or 3D printing, or something else. You always get the Blender file.
- **Setting:** plain white, another background, or like your photos.

The same message asks which mode you want:

- **Full team (max):** subagents build separate parts at the same time, and others review them. This uses the most.
- **Lead with helpers:** one model builds and calls a subagent when it helps.
- **Solo:** one model does everything.

It also asks which renderer to use. Cycles comes with Blender and is the only one tested here. V-Ray is a separate program, and you'll need to be at the screen to install it and sign in. Its free edition stops at 2560 x 2560 and can't render in the background, so Blender has to stay open. You can name any other engine, and Claude will check the maker's site for what it needs. If your choice doesn't work on your computer, Claude switches to the next renderer that passes a test picture, usually Cycles, and tells you what failed and what changes.

It asks whether to run gently or at full speed, and whether you want blind tests or other independent judging. If you do, you pick the size of the judging team. Any size works with any mode:

| Judging team | Agents per round | What you get |
|---|---|---|
| Max | About nine: six test, three fix | Enough testers for a pass or fail |
| Medium | About five: three test, two fix | Faults found and fixed, no verdict |
| Small | About two, mainly fixing | A quick outside look |

You also choose how they should work. They can take a blind test with real photos and renders mixed together, look at the model on its own, or compare it with your photos or with similar objects found online. Only the first one is blind, and its result is reported separately.

More agents cost more, and nobody has measured whether they give a better or faster result here.

The message ends with the photos, videos and measurements to send, and offers to install anything that's missing.

### How the work goes

- **Every frame of your video is compared,** and Claude looks at the sharpest one of each group. You get one request for anything that's missing or unclear.
- **Sizes and a rough model are made at the same time.** Each size is called checked, estimated with a range, or not established. Fine detail waits until the sizes it depends on are good enough. Two tape lengths in different directions help most.
- **The model is compared with your photos from the same viewpoints.** An agent who didn't build it does this, except in Solo.
- **Heavy jobs run one at a time in the background** and can be picked up after a break.
- **Extras come last,** such as judging, a second version or more videos.

Agents get more or less effort depending on their role if your Claude Code is 2.1.292 or newer. Otherwise they all work at your session's level.

### Continue an older project

`/model-3d resume "<project folder>"` picks up earlier work, also from an older version of this skill. Claude saves a copy of the notes, opens what exists, keeps what's still valid and says what it wants to check again. It doesn't ask the opening questions a second time or start over.

### Test it on something new

Start a new session with an object you haven't modeled, and measure one extra length that you keep to yourself. At the end, compare it with the model. `references/benchmark.md` lists what to compare, with quality before speed. The goal is 30 to 45 minutes for something like a chair, but nobody has reached or measured that with this version.

Files go in `3d-models/<object>/` in your home folder unless you choose another place. Keep them out of OneDrive, iCloud and other synced folders, because syncing can lock or remove files during a render.

Claude Code may ask before it runs commands. To work without those prompts you need your own allow rules.

Rendering happens on your computer, but Claude has to see your photos and video frames to work from them, so they are sent to Anthropic like anything else you show Claude.

## Limitations

The skill is written for different computers, but everything so far was tested on one Windows 11 PC with Blender 5.3.1 and an AMD graphics card. NVIDIA, Intel and Apple graphics haven't been tried. Short test renders, stopping and resuming, spotting damaged reference files, and the mesh and movement checks all worked there.

The methods behind the video index and the sizing step were tried as prototypes on that PC, with simulated photos and clips. The index kept all 24 of 24 short looks under a seat, where 20 evenly spaced frames kept 5. The sizing checks missed two tapes that were wrong by the same share, and once missed the effect of a wide lens, which the script now accounts for. They noticed the other planted problems. The scripts here were rewritten from those prototypes and extended. They have only had a syntax check.

These haven't been tested:

- the six scripts in `scripts/`, on any computer, including the self-test
- the new order of work, the single opening message, and continuing an older project
- the matched-view review, and the effort levels for agents
- how many heavy jobs a computer can run at once
- iPhone HEIC photos, and the video index and sizing step on real photos and video
- how long a job takes
- a complete job from real photos, or a full set of final-quality pictures or video
- the judging choices in a real session
- installing anything: Blender, ffmpeg, Python, uv or the connector. The steps come from the official pages, but none of the install commands has been run on Windows or a Mac
- the three judging team sizes
- V-Ray or any other renderer, and full pictures in Eevee. Finding the graphics card and the fallback were tested on a simple scene, with a made-up engine name standing in for the one that fails, not with a real V-Ray failure or on a Mac. The V-Ray guidance comes from Chaos's own pages, which don't agree on whether it can use the graphics part of a Mac
- matching the light and colors of a real photo. The calculation worked on a computer-made test photo
- judging against similar objects found online
- Full team with real agents. Only the file handling was tested, using separate Blender processes
- a full round of judges following this skill's instructions, or its judges looking at real photos
- the memory limit in gentle mode
- spotting mirrored, rotated or wrong-object photos
- the presets for scenes, characters, game files and prints
- anything on macOS

One finished project that didn't use this skill gave a useful warning. Its renders passed as photos when shown alone, but a judge picked the real photo in all six side-by-side pairs. Don't count on a perfect copy.

Judges aren't fully blind, because some background text can reach them. In earlier color tests in the plain studio, a mid-tone came out close but bright orange and white didn't. Limits marked * in the reference files are starting values that still need testing on real projects.

## Files

| File | Purpose |
|---|---|
| `SKILL.md` | The steps Claude follows |
| `references/intake.md` | The one opening message, and where files go |
| `references/fast-workflow.md` | What runs at the same time, the checks between stages, and effort per agent |
| `references/resume.md` | Continuing an older project under the current rules |
| `references/helpers.md` | How to use the scripts, and what to do without them |
| `references/furniture.md` | Extra steps for chairs, tables and the like |
| `references/benchmark.md` | Comparing quality, then speed |
| `scripts/video_index.py` | Compares every frame of a video and makes sheets of the sharpest ones |
| `scripts/size_check.py` | Works out cameras and sizes from marked photos, with a state for each size |
| `scripts/matched_views.py` | Renders the model from each photo's viewpoint, beside it and on top of it |
| `scripts/blender_job.py` | Runs background Blender jobs that can be resumed, and limits heavy ones |
| `scripts/self_test.py`, `scripts/_shared.py` | The check for all of these, and code they share |
| `references/install.md` | Installing Blender, ffmpeg, Python and the connector, with your permission |
| `references/presets.md` | What to ask for and watch, by type of object |
| `references/outputs.md` | Kinds of results: what to ask, how to make and check them |
| `references/modeling.md` | Choosing a method, rough model, mesh and movement checks |
| `references/blender-notes.md` | Blender 5 changes, matching photos |
| `references/modes.md`, `references/full-team.md` | The three modes, and how parallel agents work together |
| `references/renderers.md` | Cycles, V-Ray and other engines: licenses, setup, conversion and fallback |
| `references/studio.md` | Plain background, lights, camera angles and paths |
| `references/light-matching.md` | Finding a photo's light and an object's real colors, and comparing part by part |
| `references/checks.md` | Checks before starting, during renders and before delivery |
| `references/judging.md` | Photo comparison, judging teams, and the blind test |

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
