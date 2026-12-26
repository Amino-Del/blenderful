# Renderers

The renderer turns the finished model into pictures. The model itself is built the same way for all of them.

**What has been tested:** Cycles, and the fallback check below with Cycles and Eevee on Windows, using a made-up engine name as the one that fails. Everything here about V-Ray comes from Chaos's own pages, read in December 2026, and none of it has been run. Tell the user this when they pick V-Ray. The steps for other engines are untested too.

| Renderer | What to know |
|---|---|
| Cycles | Built into Blender and free, with nothing to set up. All the lights, colors and commands in this skill are for Cycles |
| V-Ray | A separate program from Chaos. Needs an account, a license and some clicking in windows. The scene has to be converted and adjusted |
| Eevee | Built into Blender and quick, but less exact for reflections and soft light. Good for previews and stylized work |
| Another engine | Follow "Any other engine" below |

Don't promise that one looks better. If they say "you choose", use Cycles and say why.

If they want only a model file, they don't need a renderer. Use Cycles for your own checks.

## If the renderer fails: automatic fallback

When the chosen renderer doesn't work, switch to the next one that does and carry on. Don't stop to ask. Tell the user right away what changed. Mention this rule when they choose a renderer, so a switch is no surprise.

**It has failed when** it doesn't support this system or Blender version, can't be installed or licensed, or its test frame ends in an error, a missing file, the wrong size, or an empty, black or pink picture. It has also failed if it crashes twice at the same place later on. Try one obvious fix first, such as a missed sign-in or the wrong device. Waiting for the user to finish a setup step isn't a failure. If they say they can't or won't finish it, it is.

**Order.** Skip anything that isn't installed, and never install another renderer as a fallback.

1. The same renderer on the processor, if it failed on the graphics card. For V-Ray, that means V-Ray instead of V-Ray GPU.
2. Cycles on the graphics card.
3. Cycles on the processor.
4. Eevee. In the background it needs a working graphics driver, and may fail on a computer without a screen.

If the user named a second choice, try it before Cycles. On a Mac where V-Ray doesn't work, this normally ends at Cycles.

**Every candidate must pass a test frame** at a small size, from the real scene, before you rely on it. Run this in background Blender on a copy of the Cycles version of the model. Run `graphics_card()` from [checks.md](checks.md) first, in the same process. It returns the first engine that makes a usable picture, and why the others didn't. Look at the picture too, because the check can't see wrong colors or missing textures.

```python
import bpy, os, numpy as np
def first_working(tries, folder):
    """tries: (engine, device) pairs in order, such as ("CYCLES", "GPU"), ("CYCLES", "CPU"), ("BLENDER_EEVEE", None)"""
    s = bpy.context.scene; r = s.render; r.resolution_x, r.resolution_y, r.resolution_percentage = 320, 240, 100
    r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; failed = []
    for engine, device in tries:
        name = "%s_%s" % (engine, device or "default"); path = os.path.join(folder, "test_%s.png" % name)
        if os.path.exists(path): os.remove(path)
        try:
            r.engine = engine
            if engine == "CYCLES":
                if device == "GPU" and not any(d.use and d.type != "CPU" for d in bpy.context.preferences.addons["cycles"].preferences.devices): raise RuntimeError("no graphics card enabled")
                s.cycles.device = device; s.cycles.samples = 16
            r.filepath = path; bpy.ops.render.render(write_still=True)
            g = bpy.data.images.load(path); size = tuple(g.size); k = np.array(g.pixels[:]).reshape(-1, g.channels)[:, :3]; bpy.data.images.remove(g)
            if size != (320, 240): raise RuntimeError("wrong size %s" % (size,))
            if k.std() < .005: raise RuntimeError("empty picture")
            return name, path, failed
        except Exception as e: failed.append((name, str(e).strip()[:200]))
    return None, None, failed
```

A crash ends Blender itself, so then start it again with the next pair. For V-Ray, make the test frame as described below and use this list for what comes after it.

**After switching:**

- Go back to the Cycles version of the model. A file converted for V-Ray has V-Ray materials that others can't use. Keep the converted file.
- Check light, colors and background again in the new renderer.
- Never mix renderers in one video or one set of pictures. Render finished ones again, and keep the old files in their own folder.
- Judging results from the old renderer no longer count. Say so in the report. If the test hasn't run yet, use the new renderer's pictures for it.
- Work out the new waiting time. If it is much longer, such as on the processor, give the estimate and offer a smaller size or fewer frames, but keep going meanwhile.
- Write the switch, the reason and the error text in `job.md`, and repeat it in the final report.

**Tell the user** in this form: "[V-Ray] didn't work here because [reason]. I switched to [Cycles on the graphics card], which passed a test picture. What changes: [look, time, size limit]. To go back to [V-Ray], [what would fix it]."

If nothing passes, stop, show the reasons for each one, and explain how to fix the most likely cause.

## V-Ray: which license

Ask this when they pick V-Ray (header `License`): "Which V-Ray for Blender license do you have or want?"

| Option | Description to show |
|---|---|
| Paid plan | No limits. You buy it from Chaos yourself. |
| Free Community Edition | Pictures up to 2560 x 2560, 8-bit. Renew every 90 days. Can't render in the background. |
| 30-day trial | All features, once. Asks for an email address and a phone number. |
| Not sure | I'll explain the difference. |

**The free edition changes how this skill works.** Chaos leaves out batch (headless) rendering, which is rendering without a Blender window. This skill normally renders that way. With the free edition:

- Final renders are started in the open Blender window, and it must stay open. Ask the user to press Render, or start one picture through the connector and see whether it works. Chaos doesn't say whether starting it through a connector is allowed, so ask the user to check the license terms if that matters to them. Don't look for a way around the limit.
- 1920 x 1080 video and 2400 x 2400 stills fit under the size limit. 4K doesn't.
- In Full team, subagents can't make V-Ray pictures in the background. They check their parts in Cycles, and the lead makes the V-Ray pictures.
- For a long video, suggest the trial, a paid plan or Cycles before you start. Choosing the free edition isn't a failure, so it doesn't trigger the fallback by itself.

Chaos says the free edition may be used for small commercial work. One of its older help pages still says there is no free version.

## V-Ray: will it run here

Look at the [compatibility table](https://documentation.chaos.com/space/VBLD/117637937) and the [system requirements](https://documentation.chaos.com/space/VBLD/117637933/System+Requirements) again before installing, because both change. In December 2026 they said:

| | Requirement |
|---|---|
| Blender | V-Ray 7 Update 5 (7.50.00, November 2026) works with 5.1, 5.2 and 5.3. Update 4 works with 4.5, 5.0, 5.1 and 5.2, not 5.3 |
| Windows | 10 or 11, with a processor that has AVX2 |
| Mac | macOS 11 or newer for V-Ray. Blender 5 also needs Apple silicon, so Intel Macs are out for this skill |
| Linux | Supported on x64 processors |
| Memory | Windows: 8 GB minimum, 64 GB recommended. Mac: 4 GB minimum, 8 GB recommended |

V-Ray has two engines. They don't give identical pictures, so choose one at the start and keep it.

| Engine | Runs on | Notes |
|---|---|---|
| V-Ray | The processor. The graphics card may still remove noise | Supports every feature. The safe choice on any computer, and the one to use on a Mac |
| V-Ray GPU | NVIDIA cards (CUDA or RTX). AMD cards through HIP since version 7.30.20 | Leaves out some features, including several render channels. In CUDA mode it can also use the processor |

**Unclear for Macs:** the requirements page lists "GPU acceleration: Apple M1 or later", but the V-Ray GPU page names only NVIDIA, and no release note mentions Apple graphics. Don't promise graphics card rendering on a Mac. See what V-Ray offers under Devices, and test one frame. If it fails, the fallback starts with V-Ray on the processor.

The GPU page still says "only NVIDIA". The release notes and the Update 3 announcement are newer and add AMD.

## V-Ray: setup needs a window

Plan for the user to be at the screen. The installer, the sign-in page and Blender's Preferences are all windows. Chaos does offer an automatic installer option, but using it accepts the license agreement and privacy policy, so leave it alone.

Ask before anything is installed, as in [install.md](install.md). Then the user does these steps, and you explain them:

1. Save the work and close Blender. The V-Ray installer removes earlier V-Ray versions, so ask first if they have one.
2. Get the license on the [product page](https://www.chaos.com/vray/blender). This needs a Chaos account. The free edition also asks for a short survey.
3. Download the build for their exact Blender version and system from Chaos. Don't use any other source.
4. Run the installer, read the agreement and choose. The default, Cloud Licensing, needs an internet connection. The installer ends with two boxes about sending usage data, and one of them links it to their license. Point these out.
5. In Blender, open Edit > Preferences > Add-ons, find **V-Ray For Blender** and turn it on. Sign in as described below.
6. In Render Properties, set Render Engine to **V-Ray**, then choose V-Ray or V-Ray GPU.

Never ask for the Chaos password, and don't create the account, enter the phone number or buy anything for the user.

**Check it:** render one small picture in the open window. With a trial or paid license, also render one frame in the background (below). Write the V-Ray version, license type and engine in `job.md`, but no account details.

### Signing in with an open Blender window

A Blender running in the background has no window, so it can't show V-Ray's sign-in prompt. Do the first sign-in in a normal Blender window, on the same computer and under the same user account that will render.

1. Look for a Blender that is already open, and use it if the connector answers and `bpy.app.background` is `False`. Two open Blenders compete for the connector. Otherwise open one for the user, without `-b` and without `--factory-startup`, which leaves V-Ray out:

   ```powershell
   Start-Process "<blender>"
   ```

   ```bash
   open -a Blender
   ```

   If no window appears, for example because Claude runs on a remote computer or in a restricted session, ask the user to open Blender from the Start menu or Applications.
2. Tell them in plain words: "Blender is open. In a moment V-Ray will ask you to sign in. Click **Sign in**, and your web browser opens. Sign in to Chaos there, and tell me when it says it worked. I can't see your password, and please don't send it to me."
3. If no prompt appears, turn on the V-Ray add-on in Preferences, set Render Engine to V-Ray, and start one small render in that window. Look for the prompt behind other windows too.
4. When they say it's done, render one small picture in the same window. That shows the license works. The confirmation in the browser alone doesn't.
5. With a trial or paid license, close Blender normally and render one frame in the background, with a time limit so a hidden prompt can't hang it. With the free edition, keep the window open and render there.

**When to come back to the window:** the background test asks for a sign-in, reports a license problem or stops without a picture; the license has expired or been renewed; V-Ray was updated; or the job moved to another computer. Try the window once before you call it a failure and use the fallback. If the user is away, carry on with Cycles previews and ask when they return.

**No screen at all,** such as a render server: Chaos says computers that can't sign in interactively should use its [License Server](https://documentation.chaos.com/space/LIC5/124524692), which the license holder sets up. If that isn't available, use the fallback. Cloud Licensing needs the internet to sign in, though Chaos says short outages don't interrupt work.

## V-Ray: from Cycles to V-Ray

Build, check and match colors in Cycles as usual. Then:

1. Save a copy, such as `model_vray.blend`. Converting deletes any V-Ray nodes already in the Cycles materials, and the Cycles version stays your reference.
2. Set the engine to V-Ray. In the V-Ray menu under Tools, run **Convert Materials**, **Convert Lights** and **Convert World**. Chaos says the result will look different from Cycles.
3. Look at every material. The Principled shader, Bevel and Ambient Occlusion are on Chaos's list of [supported nodes](https://documentation.chaos.com/space/VBLD/117639907). Color ramps, math, curves and mapping are only partly supported. If a texture mix goes wrong, bake it to an image in Cycles first.
4. **White background:** the studio in [studio.md](studio.md) uses the Light Path node, which isn't on that list. Select the floor and run **Make Shadow Catcher** from the same menu. Render with a transparent background, and put the picture on white afterward with ffmpeg.
5. Set the noise limit and quality in the Sampler tab. The values for Cycles don't carry over. Keep the color space on sRGB.
6. Render the same view in both, and compare them side by side for brightness, color, highlights and missing parts. Correct the lights first, then the materials.

**Matching a photo's light:** the calculation in [light-matching.md](light-matching.md) is written for Cycles. Solve it there, convert, then compare with the photo again. As an idea to try, V-Ray's Light Select channel gives one picture per light, which is what the calculation needs.

**Realism test:** show the testers the V-Ray pictures if those are the final result. A pass in Cycles says nothing about them.

## V-Ray: final renders

**Trial or paid, in the background.** Release notes mention background rendering, but there is no page listing the options. This follows Blender's usual form, with V-Ray saved as the engine in the file, and is untested:

```bash
"<blender>" -b "source.blend" --python-exit-code 3 -o "<folder>/frame_#####" -F PNG -s 1 -e 1 -a
```

- Leave out `--cycles-device`, which is only for Cycles. The device is chosen in V-Ray's settings.
- Don't use `--factory-startup`, because it turns V-Ray off.
- Use 7.50.00 or newer. Its notes list a fix for `-F` failing with "Unsupported output format".
- Try one frame, then three. Check that the files exist, have the right size and carry no watermark, and that the log names V-Ray. Then follow the render rules in [checks.md](checks.md).

**In the open window.** Set the output folder, PNG and "Always Write Frame Number", and render a few frames first. V-Ray's output settings also have Resumable Rendering, for a picture that gets interrupted.

If V-Ray can't produce what was promised, use the automatic fallback above.

## Any other engine

The user may name Octane, Redshift, RenderMan, LuxCore or anything else. Don't answer from memory. Look at the maker's own pages for:

- the exact Blender versions and systems it supports, and whether a Mac needs Apple silicon
- which graphics cards it needs, and whether it also runs on the processor
- the license, cost, account, watermark and size limits
- whether it can render in the background, and with which command
- how it converts Cycles materials, lights and the world

Tell the user in a few lines what you found, with links, and what is unclear. Setup follows the same rules: ask first, official source only, and the user handles accounts, terms and payment. Work on a copy, render one test picture and compare it with Cycles. If it doesn't support their system or Blender version, use the automatic fallback above. Don't replace their Blender to make it fit without asking.

## Chaos sources

[Product and editions](https://www.chaos.com/vray/blender) · [Community Edition](https://documentation.chaos.com/space/VBLD/714571786/Community+Edition) · [Installation](https://documentation.chaos.com/space/VBLD/117638104) · [Silent installation](https://documentation.chaos.com/space/VBLD/117637474/Silent+Installation) · [Activation](https://documentation.chaos.com/space/VBLD/117638107/Activate+your+Product) · [Trial](https://documentation.chaos.com/space/VBLD/117639388) · [Usage data](https://documentation.chaos.com/space/VBLD/117637472/Chaos+Telemetry) · [Engines](https://documentation.chaos.com/space/VBLD/117639849) · [V-Ray GPU](https://documentation.chaos.com/space/VBLD/117638321) · [Update 3: AMD and Linux](https://blog.chaos.com/vray-for-blender-update-3) · [7.50.00 notes](https://documentation.chaos.com/space/VBLD/1497825479/7.50.00) · [Convert Materials](https://documentation.chaos.com/space/VBLD/117640052) · [Make Shadow Catcher](https://documentation.chaos.com/space/VBLD/1017380870)
