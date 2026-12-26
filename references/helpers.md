# Helper scripts

Seven small Python files in `scripts/`, next to `SKILL.md`. They do the work that is the same in every project, and `project.py` keeps the fixed rules. All of them can be read before use. They use no network, install nothing and never change photos, videos or a `.blend` you give them.

**They are new and haven't been run yet in this form.** The skill also works without them: each section ends with what to do instead. If one fails during a job, use that at once. Don't debug it, and don't run the self-test during a job.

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
| 5 | Incomplete, sizes not established, gate not passed, or over time |
| 6 | Busy, or already running |

## Project steps

```bash
"<python>" "<skill>/scripts/project.py" new --object "<object>" --shots "<shot list from presets.md, lines separated by \n>"
"<python>" "<skill>/scripts/project.py" start --project "<project>" --mode full --photos --video
"<python>" "<skill>/scripts/project.py" wave --project "<project>" --number 1 --agents 8
"<python>" "<skill>/scripts/project.py" stage --project "<project>" gate
"<python>" "<skill>/scripts/project.py" check --project "<project>"
"<python>" "<skill>/scripts/project.py" gate --project "<project>"
"<python>" "<skill>/scripts/project.py" fit --project "<project>" --seconds 4.2 --stills 8 --video-seconds 8
```

- **`new`** makes a new folder in `3d-models` in the user's home folder and opens `refs` on the screen. It never reuses a folder.
- **`start`** has the modes `full`, `helpers` and `solo`. `--photos` and `--video` say what the user promised, and it refuses if that isn't in `refs`. `--no-references` is only for a user who has nothing. Earlier work starts with `--resume-at <stage>`, which puts an old clock aside. Use that only when the user asked to continue a project, never to get more time.
- **`wave`** refuses too few agents: 8 then 8 in Full team, 4 then 3 in Lead with helpers. Pairs comes on top. `--fewer-because "<reason>"` is only for an object that can't be split further.
- **`stage`** refuses to go on without the waves and without the gate.
- **`check`** says how many minutes are left, and what to do now.
- **`fit`** needs the seconds of one 1920 x 1080 frame at 48 samples from `work/render_test.json`. Its answer is an estimate. Compare it with the first real frames.

The script can refuse a wrong step. It can't force anyone to ask it, and it can't count agents itself, so run it at every stage and give it the true numbers.

**Instead:** make the same folders by hand, write the start time and each stage in `job.md`, and keep to the minutes in [schedule.md](schedule.md).

## Scale gate

The Gate agent writes `work/gate.json` with what it measured in the model:

```json
{
  "overall": [
    {"name": "height", "reference_mm": 825, "model_mm": 822.4},
    {"name": "width", "reference_mm": 444, "model_mm": 445.1},
    {"name": "depth", "reference_mm": 460, "model_mm": 458.0}
  ],
  "features": [
    {"name": "seat front left corner", "part": "seat", "reference_mm": [220, -210, 450], "model_mm": [221, -208, 449]}
  ],
  "second_length": {"name": "back rail", "reference_mm": 441, "model_mm": 442.5},
  "exceptions": []
}
```

This shows the form only. List every main feature. An exception looks like `{"name": "seat front left corner", "reason": "hidden behind the cushion in every photo"}`.

| Answer | Meaning |
|---|---|
| PASS | Every overall size is within 1%, every main feature within 2% of the longest side, and the second length within 1% |
| PARTIAL | Only features fail. Parts in `may_start` go on, the others are corrected and measured again |
| FAIL | An overall size or the second length fails, or every part has a failing feature. Nothing starts |

**Instead:** calculate the same three limits by hand for every line, and write the numbers and the result in `job.md`.

## Self-test

Only when the user asks for it, and never during a job:

```bash
"<python>" "<skill>/scripts/self_test.py" --work "<new empty folder>" --blender "<blender>"
```

It makes its own clip, marks and Blender files, and prints PASS or FAIL for each check. It doesn't cover `project.py`, and proves nothing about real photos.

## Video index

```bash
"<python>" "<skill>/scripts/video_index.py" --clip "<clip>" --out "<project>/work/index/<clip name>"
```

It writes `sheet_01.jpg` and so on, each frame with its time, and `index.json`. Look at every sheet, then fill in `view` and `surfaces` in a copy of the JSON or in `analysis.md`.

- Exit 5 means some frames weren't decoded. Use what is there, but never call a surface missing.
- Each surface gets a state: `clear`, `weak`, `not found yet` or `missing`. `missing` needs all four: exit code 0, every sheet looked at, a full-size search around the nearest times found nothing, and the rough model doesn't predict the surface in any solved view.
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

Read the state of each size in `sizes.json`, and follow `advice` when one isn't checked. `points_mm` holds solved positions to build on.

| State | Meaning |
|---|---|
| `checked` | Marks agree, a second tape in another direction agrees within 1%, the predicted range is 0.6% or less, and no single photo changes it much |
| `estimated` with a range | One tape only, or a wider range |
| `not established` | No solution, marks or tapes disagree, or the range is above 3% |

A state says how far a size can be trusted. It never replaces or loosens the scale gate. If every tape is off by the same share, nothing notices.

Fix wrong marks by looking at the photo again. Never move a mark only to make the fit better.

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

One heavy job at a time is the rule during a job. `measure` can test outside a job whether this computer handles more.

**Instead:** use the steps in [checks.md](checks.md), "Before and during a long render" and "Stopping a job".
