# Checks

Each item says what to establish and what counts as a pass. Commands are examples. On Windows, use PowerShell or Git Bash; on macOS, zsh or bash. Quote every path, since folders may contain spaces or accents. Limits marked * are starting values that still need testing on real projects.

For any command: give it a time limit, and make sure it can't sit waiting for a key press. The ffmpeg commands here use `-nostdin` for that, and work in bash, zsh and PowerShell. For other programs, add `< /dev/null` in bash or zsh, or put `$null |` in front in PowerShell. Run anything over about two minutes in the background.

## Every computer is different

Find out what this one has, and don't assume anything from an example here: not the system, program folder, graphics card, amount of memory, Blender version or user name. Replace everything in `<angle brackets>` with what you found. Write the results in `job.md` under "This computer", and check them again if the job moves to another computer.

## This computer

Do this before the opening message, so it can ask for everything at once. Only look, and change nothing yet. The two checks that render or write a file can wait until the user has answered. If something is missing, offer to install it with [install.md](install.md).

| Check | How | Pass |
|---|---|---|
| Blender installed | Run it with `--version`. Usual places: `C:\Program Files\Blender Foundation\Blender <version>\blender.exe`, `/Applications/Blender.app/Contents/MacOS/Blender`. It may also come from the Microsoft Store, Steam or an unpacked ZIP, so look on PATH, then ask. | Prints a version |
| MCP connected | Make one real read-only call: version, file path, object names. An open Blender window or an open port proves little. | Answers, and the version matches the one above |
| Open scene safe | Look at the object names from that call. | Default scene, or the user has said what to do with it |
| ffmpeg | Run `ffmpeg -version` and `ffprobe -version`. | Both answer |
| Tools for the connector | Only if the connector is missing: Python, Git and uv, as in [install.md](install.md). | Each one answers when run |
| Graphics card | Find the type with the code below, then render one small Cycles frame in background Blender. Listing a device doesn't prove it works. | Frame renders, and Blender's Cycles preferences, printed in the same run, show that card enabled |
| Chosen renderer, if not Cycles | Its version supports this Blender, the license is active, and one small frame renders. See [renderers.md](renderers.md). | Frame renders with that engine named in the log. If not, use the automatic fallback |
| Disk space | Check free space. Work out the real need later from the first test frames. | At least 5 GB free*, then 20% to spare before the final render* |
| Project folder | Write and delete one small file there. On macOS, blocked folder access shows up here. | Works, and the folder isn't synced (see [intake.md](intake.md)) |
| Helper scripts | Run the self-test in [helpers.md](helpers.md) once on this computer. | All pass, or the written steps are used for the one that fails |

A missing graphics card or a renderer that fails doesn't stop the job. Switch to the next one that works, as described in [renderers.md](renderers.md), and tell the user. Rendering on the processor is much slower, so give an estimate.

**Find the graphics card.** Blender calls the types `OPTIX` and `CUDA` (NVIDIA), `HIP` (AMD), `ONEAPI` (Intel) and `METAL` (Apple). This turns on the best one it finds and returns its type and name, or `None` for the processor. Run it in the same Blender process as the test render:

```python
import bpy
def graphics_card(skip=()):
    """turn on the graphics card for Cycles; skip: names of slower built-in chips to leave off"""
    p = bpy.context.preferences.addons["cycles"].preferences
    for kind in ("OPTIX", "CUDA", "HIP", "ONEAPI", "METAL"):
        try: p.compute_device_type = kind
        except TypeError: continue
        p.get_devices(); mine = [d for d in p.devices if d.type == kind and d.name not in skip]
        for d in p.devices: d.use = d in mine
        if mine: bpy.context.scene.cycles.device = "GPU"; return kind, [d.name for d in mine]
    p.compute_device_type = "NONE"; bpy.context.scene.cycles.device = "CPU"; return None, []
```

If it lists a separate card and a slower built-in chip, run it again with the chip's name in `skip`. The final render command uses the choice saved in the user's Blender preferences, and `--factory-startup` turns both on. So leave that option out, and ask before changing the saved choice. If it finds nothing on a computer that has a card, the driver may be too old. Point the user to the card maker's own site.

If MCP is down, ask the user to open Blender and start the MCP server from its add-on, then check again.

## Reference files

When the photos and videos arrive, decode each file fully, then open each photo and a contact sheet of each video and look. Pass: no errors, and it is the right object.

**Decode a photo or video completely.** Any output means it is damaged or unreadable:

```bash
ffmpeg -nostdin -v error -xerror -i "clip.mov" -map 0:v:0 -f null -
```

For photos, leave out `-map 0:v:0`. iPhone HEIC photos are stored as tiles, and that option may read only one.

**Then index each video completely** with `video_index.py` from [helpers.md](helpers.md), and look at every sheet. Evenly spaced frames miss short looks: in a simulated test, 20 of them caught 5 of 24 views that lasted half a second or less.

**Contact sheet of 20 evenly spaced frames,** for a first glance at the right object only (replace 12.5 with the video length in seconds):

```bash
ffmpeg -nostdin -v error -i "clip.mov" -vf "fps=20/12.5,scale=400:-2,tile=5x4:padding=6:color=white" -frames:v 1 "sheet.jpg"
```

For a sheet of numbered stills, use `-framerate 1 -i "still_%02d.png"` and only the `tile` filter.

Then save full-size frames for the useful moments (`-ss <seconds> -i clip.mov -frames:v 1`), picking sharp ones.

**Phone files.** If a HEIC photo won't open, convert a copy with ffmpeg, or `sips -s format png` on macOS. If `ffprobe` shows `color_transfer` as `arib-std-b67` or `smpte2084`, the video is HDR and plain frames look washed out. Convert before judging color, if this ffmpeg has the `zscale` filter. Homebrew's standard ffmpeg doesn't, so judge color from photos there, or offer its fuller version as described in [install.md](install.md):

```bash
-vf "zscale=t=linear:npl=203,format=gbrpf32le,zscale=p=bt709,tonemap=mobius,zscale=t=bt709:m=bt709:r=tv,format=yuv420p"
```

Work on copies and leave the user's originals alone.

## Before and during a long render

1. Render one frame, then the hardest frame (closest zoom, or glass), then a short low-resolution clip. Look at them.
2. Estimate the total from those frames and tell the user. Update the estimate as frames finish.
3. **Freeze it.** Copy the `.blend` to `work/render_<date-time>/source.blend` and render that copy. New settings or a changed model get a new folder, so old images can't be mistaken for new ones.
4. Run one heavy job at a time. Two heavy Blender renders together were slower than one on the test computer. `blender_job.py` in [helpers.md](helpers.md) keeps to this, resumes after a break, and can measure whether this computer handles more.
   If the user wants renders only at certain hours, agree on the hours, stop at the end of each period, and resume with the same command.
5. Render numbered frames, never straight to a video:

```bash
"<blender>" -b "source.blend" --python-exit-code 3 -o "<folder>/frame_#####" -F PNG -s 1 -e 300 -a -- --cycles-device <DEVICE>
```

`-s` and `-e` are both included, and must come before `-a`. Use `-f 150` for a single frame. This is for Cycles. For V-Ray and others, see `renderers.md`. `<DEVICE>` is the type found for this computer. Use `CPU` if there is none. Choices: `OPTIX`, `CUDA`, `HIP`, `ONEAPI` or `METAL`. Bake cloth, fluid and other simulations before freezing, and bake again after any change to them. Set Overwrite off in the file before freezing it, so the same command resumes where it stopped.

6. Start it through `blender_job.py`, which keeps the process ID, log and state. Without it, start Blender directly as the background command, not inside another script. Write its process ID, folder and frame range in `job.md`. Look the ID up from the system, because the one a shell prints on Windows may not be Blender's:

```powershell
Get-CimInstance Win32_Process -Filter "Name='blender.exe'" | Select-Object ProcessId, CommandLine
```

On macOS: `pgrep -fl source.blend`. Pick the one whose command names your frozen file.
7. Judge health by progress: count finished frames and compare with recent frame times. The first frame can take much longer. Look into it when nothing has appeared for about ten times the recent frame time*, and don't restart a job that is still producing frames.

**Gentle mode.** Limit memory as well as speed. Aim for no more than half the computer's memory*, and tell the user that figure. Turn off persistent data, keep tiles at 1024 or less, and use `-t` with about half the processor threads. Lower the priority with `nice -n 10` on macOS, or in PowerShell with `(Get-Process -Id <ID>).PriorityClass = 'BelowNormal'`. Check memory while it runs (`PeakWorkingSet64` in PowerShell, `ps -o rss= -p <ID>` on macOS). To change load midway, stop and resume with the new settings; at most one frame is lost. On macOS, `caffeinate -i <command>` prevents sleep.

## Stopping a job

Stopping the shell or background task, or letting a time limit end it, can leave Blender running and holding the graphics card.

If `blender_job.py` started it, use its `stop`. Otherwise:

1. Find Blender by the process ID in `job.md`, and confirm its command line names your frozen file. The user's own Blender window is also called blender, so never stop by name.
2. Stop that ID (`Stop-Process -Id <ID>` or `kill <ID>`).
3. Check that the ID is gone before reporting it stopped or starting another job.
4. Check the newest frame, which may be half written.

## After a render: don't trust "done"

- **Count:** every number from first to last exists. List the missing ones.
- **Opens:** decode every frame with the command above. Delete damaged ones and run the render command again. It fills only the gaps.
- **Size and coverage:** right pixel size, and the picture fills the frame with no black, empty or cut-off areas. Look at a contact sheet.
- **Fresh:** files are newer than the start of this run.
- **Moving:** neighboring frames differ where the camera or a part should move.

Then encode, with the real frame rate and first frame number:

```bash
ffmpeg -nostdin -v error -framerate 30 -start_number 1 -i "frame_%05d.png" -c:v libx264 -crf 14 -preset slow -pix_fmt yuv420p -vf "scale=out_color_matrix=bt709:out_range=tv" -colorspace bt709 -color_primaries bt709 -color_trc bt709 -movflags +faststart "video.mp4"
ffprobe -v error -count_frames -select_streams v:0 -show_entries stream=width,height,nb_read_frames,duration -of default=nw=1 "video.mp4"
```

## Delivery

- Every result the user chose exists, under a clear name, in the agreed size, with the agreed background.
- Still pictures show the side their name says, and all have the same scale.
- A video has the expected length and frame count. A looping one has no jump from the last frame to the first.
- Exported files open again in an empty Blender with the right size, parts and colors.
- Agreed changes are there, and no others.
- All pictures and frames come from one renderer, and the report names it and any switch.
- Look at frames across the whole video. For flicker, compare a still area over several neighboring frames up close. If it shimmers, raise the samples first. Say that nobody has watched it play, because you can't.
- Reopen the delivered `.blend` in a fresh background Blender with `--factory-startup`, render one picture or frame, and compare it with the same one in the delivery. Delivered files have opened with missing parts and wrong exposure before.
- The saved settings are those of the final result: size, frame rate, frame range, samples, noise threshold, exposure, gamma, transparent film and file format. Comparison renders change them, and a finished project had to correct its file for this. Set the 3D view so the model is visible when the file opens.
- Textures are packed into the `.blend`, so it works when moved.
- Keep the frames until all of this passes. Then remove only the frames you made.
