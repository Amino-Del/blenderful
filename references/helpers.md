# Helper scripts

Six small Python files in `scripts/`, next to `SKILL.md`. They save time on work that is the same in every project. All of them can be read before use. They use no network, install nothing and never change photos, videos or a `.blend` you give them.

**They are new and haven't been run yet in this form.** Run the self-test once on each computer before relying on them, and tell the user what failed. The skill also works without them: each section below ends with what to do instead.

## Which Python

Use the one inside Blender, because it includes NumPy. Find it, don't guess:

- Windows: `<Blender folder>\<version>\python\bin\python.exe`
- Mac: `/Applications/Blender.app/Contents/Resources/<version>/python/bin/python3.*`

Below, `<python>` is that file, `<blender>` is Blender itself and `<skill>` is the folder with `SKILL.md`. Quote every path and use full ones. In PowerShell, put `&` in front of a quoted program. If that Python won't start, `video_index.py` and `size_check.py` also run as `"<blender>" -b --factory-startup --python "<script>" -- <options>`.

Each script ends with one line of JSON and an exit code. Read both.

| Code | Meaning |
|---|---|
| 0 | Done |
| 1 | Something unexpected. Read the message or log |
| 2 | Bad input. The message says what |
| 3 | ffmpeg or Blender not found |
| 4 | File unreadable |
| 5 | Incomplete, or sizes not established |
| 6 | Busy, or already running |

## Self-test

```bash
"<python>" "<skill>/scripts/self_test.py" --work "<new empty folder>" --blender "<blender>"
```

It makes its own clip, marks and Blender files, and prints PASS or FAIL for each check. If one script fails, use its "instead" steps and keep the others. Write the result in `job.md`. It proves nothing about real photos.

## Video index

```bash
"<python>" "<skill>/scripts/video_index.py" --clip "<clip>" --out "<project>/work/index/<clip name>"
```

It writes `sheet_01.jpg` and so on, each frame with its time, and `index.json`. Look at every sheet, then fill in `view` and `surfaces` in a copy of the JSON or in `analysis.md`.

- Exit 5 means some frames weren't decoded. Use what is there, but never call a surface missing.
- `"coarse": true` means a long or busy clip was grouped roughly. Run it again in a new folder with a higher `--max-shown`.
- `"hdr": true` means tile colors look washed out. Judge color from photos.

Search all full-size frames around one moment:

```bash
"<python>" "<skill>/scripts/video_index.py" --clip "<clip>" --out "<same folder>" --grab 42.5 --around 0.5
```

**Instead:** copy the clip and decode it as in [checks.md](checks.md). Then save two frames for each second and look at them all, and more around quick movement. Don't use the state `missing`.

## Sizes

Make upright copies of six to nine photos first, uncropped and without a rotation flag, because marks are pixel positions. Then write `work/marks.json`:

```json
{
  "units": "mm",
  "mark_error_px": 2,
  "photos": {
    "front": {"file": "<full path>/refs/front.png", "width": 4032, "height": 3024, "lens": "main", "focal35": 26, "view": [0, 15, 1800]}
  },
  "points": {"seat_FL": [220, -210, 450], "seat_FR": [-220, -210, 450]},
  "marks": [["front", "seat_FL", 2410.5, 1622.0]],
  "tapes": [{"from": "seat_FL", "to": "seat_FR", "length": 441}],
  "sizes": {"seat width": ["seat_FL", "seat_FR"]},
  "ground": ["foot_FL", "foot_FR", "foot_BL"],
  "left_right": ["seat_FR", "seat_FL"]
}
```

This shows the form only. A real file needs about 12 points, each marked in three or more photos, and two tapes.

- **`view`:** rough direction of the camera in degrees, its height angle, and its distance. 0 looks at the front, 90 at the object's own left side, 180 at the back, 270 at its own right. Within about 20 degrees is good enough.
- **`points`:** rough positions. The front faces -Y, +X is the object's own left, and the ground is z = 0.
- **`marks`:** photo, point, pixels from the left, pixels from the top. Zoom in to place each one. Mark corners and joints, never the outline of a round part.
- **`lens`:** the same word only for photos with the same lens, zoom and pixel size. A cropped photo doesn't belong here.
- **`focal35`:** the 35 mm equivalent from the photo's data, if there is one.
- **`left_right`:** two points on one level line from the object's own right to its own left.

```bash
"<python>" "<skill>/scripts/size_check.py" --marks "<project>/work/marks.json" --out "<project>/work/sizes"
```

Read the state of each size in `sizes.json`, and follow `advice` when one isn't checked. `points_mm` holds solved positions to build on. The states are explained in [fast-workflow.md](fast-workflow.md). Fix wrong marks by looking at the photo again. Never move a mark only to make the fit better.

**Instead:** build from the tape lengths, set one camera at a time as in [blender-notes.md](blender-notes.md), and call the other sizes estimated.

## Matched views

```bash
"<blender>" -b --factory-startup --disable-autoexec --python "<skill>/scripts/matched_views.py" -- --blend "<model.blend>" --cameras "<project>/work/sizes/cameras.json" --out "<new folder>"
```

For each photo it writes the model alone, photo and model side by side, and an overlay with the model's outline in red. The model must be in meters, in the same axes as the points, and in the collection `Model`. Everything outside that collection is hidden.

`lens_bend_ignored_px` says how far the lens bends the photo at the outermost mark. Ignore differences smaller than that near the edges.

**Instead:** set the camera by hand and compare at the same crop, as in [blender-notes.md](blender-notes.md).

## Background jobs

```bash
"<python>" "<skill>/scripts/blender_job.py" run --project "<project>" --name seat_v02 --blender "<blender>" --input "<build.py>" --expect "<project>/parts/seat/v02.blend" -- --factory-startup --python "<build.py>"
```

Run it as a background task. Everything after `--` goes to Blender. Add `--heavy` for renders and simulations, and `--gentle` in gentle mode.

A numbered render, which fills only the gaps when it is started again:

```bash
"<python>" "<skill>/scripts/blender_job.py" run --project "<project>" --name final --blender "<blender>" --heavy --keep-old --input "<folder>/source.blend" --expect "<folder>/frame_[00001-00300].png" -- "<folder>/source.blend" -o "<folder>/frame_#####" -F PNG -s 1 -e 300 -a -- --cycles-device <DEVICE>
```

- **Resume:** give exactly the same command again. A finished job answers at once. A running one is left alone and answers with 6. Anything else starts again.
- **See everything:** `status --project "<project>"`
- **Stop one:** `stop --project "<project>" --name final`. It ends only the process this job started.
- **No progress** for 20 minutes counts as stuck, and the job is started again once. Raise `--stall-minutes` if a single frame takes longer.
- **Waiting for a turn:** exit 6 at once, or add `--wait-minutes 30`.
- After a stop, open the newest frame. It can be half written, and then it must be removed before you resume.
- With `--keep-old`, the script can't tell old frames from new ones. A changed model needs a new folder.

How many heavy jobs at once make sense here, with a small test frame:

```bash
"<python>" "<skill>/scripts/blender_job.py" measure --project "<project>" --blender "<blender>" -- "<test.blend>" -o "<project>/work/measure_{n}_#" -F PNG -f 1
```

**Instead:** use the steps in [checks.md](checks.md), "Before and during a long render" and "Stopping a job".
