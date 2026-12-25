# Model: a Claude Code skill for Blender

Type `/model-3d`, give Claude photos and videos of an object, and it builds a 3D model of it in Blender on your own computer. You decide whether it should be a one-to-one copy, a cleaned-up version or a changed one, and whether you want pictures, a video or a file for another program. You also decide how much of the work goes to subagents, how hard your computer works, and whether independent judges review the result.

This is an early version. It hasn't completed a full job from real photos yet, and nobody has run it on a Mac. See [Limitations](#limitations) before you rely on it.

The folder is all Markdown, with no program files. Claude still writes Python while it works, because that is how it controls Blender. Two short mesh checks in `references/modeling.md`, one light calculation in `references/light-matching.md` and a renderer test in `references/renderers.md` are written out in Python, and you can read them there before you use the skill.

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

If you're replacing an older version, move the old folder out of `skills` first so none of its files are left behind. To use the skill in one project only, copy it to `.claude/skills/model-3d/` in that project instead.

If the command doesn't appear, run `/reload-skills` or restart Claude Code. It's called `/model-3d` because Claude Code already uses `/model` to switch AI models.

## Use

```text
/model-3d
/model-3d my phone charger
/model-3d my earbud case "C:\photos\case"
```

Claude starts by asking what you want. You can pick an option, write your own answer, or say "you choose":

- **Version:** one-to-one with wear and marks, or cleaned up to look its best. Cleaned up keeps every part and detail. You can also have both.
- **Changes:** none, minor ones such as a color or some text, or bigger ones.
- **Result:** pictures of every side, a video going around it, a video with close-ups or movement, a file for a game, website, AR or 3D printing, or something else. You always get the Blender file.
- **Setting:** plain white, another background, or like your photos.

Next it asks which mode you want:

- **Full team (max):** subagents build separate parts at the same time, and others review them. This uses the most.
- **Lead with helpers:** one model builds and calls a subagent when it helps.
- **Solo:** one model does everything.

It also asks which renderer to use. Cycles comes with Blender and is the only one tested here. V-Ray is a separate program, and you'll need to be at the screen to install it and sign in. Its free edition stops at 2560 x 2560 and can't render in the background, so Blender has to stay open. You can name any other engine, and Claude will check the maker's site for what it needs. If your choice doesn't work on your computer, Claude switches to the next renderer that passes a test picture, usually Cycles, and tells you what failed and what changes.

Claude asks whether to run gently or at full speed, and whether you want blind tests or other independent judging. If you do, you pick the size of the judging team. Any size works with any mode:

| Judging team | Agents per round | What you get |
|---|---|---|
| Max | About nine: six test, three fix | Enough testers for a pass or fail |
| Medium | About five: three test, two fix | Faults found and fixed, no verdict |
| Small | About two, mainly fixing | A quick outside look |

A few short questions follow about how they should work. They can take a blind test with real photos and renders mixed together, look at the model on its own, or compare it with your photos or with similar objects found online. Only the first one is blind, and its result is reported separately.

After that, Claude checks your computer, offers to install what's missing, and asks for your photos, videos and any details it needs.

More agents cost more, and nobody has measured whether they give a better or faster result here.

Files go in `3d-models/<object>/` in your project unless you choose another place. Rendering happens on your computer, but Claude has to see your photos and video frames to work from them, so they are sent to Anthropic like anything else you show Claude.

## Limitations

The skill is written for different computers, but everything so far was tested on one Windows 11 PC with Blender 5.3.1 and an AMD graphics card. NVIDIA, Intel and Apple graphics haven't been tried. Short test renders, stopping and resuming, spotting damaged reference files, and the mesh and movement checks all worked there.

These haven't been tested:

- a complete job from real photos, or a full set of final-quality pictures or video
- the opening questions and judging choices in a real session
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
