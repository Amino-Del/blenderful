# Working together: files, joining, failures

For Full team and Lead with helpers. Who is sent when is in [schedule.md](schedule.md), and what they are told is in [briefs.md](briefs.md).

## Shared folder

`project.py new` makes it. Nothing about a job is ever saved in this skill's folder.

```text
3d-models/<object>-<date>-<time>/
  job.md                     director only: choices, log, news, report
  spec.md                    director only: the agreed facts, with a version number
  refs/                      photos, videos, measurements. Read only
  analysis/<topic>.md        one file for each study agent
  rough/v01.blend            Rough agent
  parts/<part>/v01.blend     that part's builder, with its note v01.md
  materials/v01.blend        Texture agent
  studio/v01.blend           Studio agent, then Light agent
  reviews/                   one file for each review
  joined/v01.blend           director only
  results/                   final files only
  work/                      clock, gate, sizes, frames, pairs, background jobs, locks
```

- **One owner for each file.** Everyone else only reads it.
- **Versions are never changed.** A fix is saved as `v02`. Reviews and joins name the exact version.
- **Finish, then publish.** Save as `v02.partial.blend`, check that it opens, rename it, and write the note last. A version without its note isn't ready.
- **Own names.** Each builder uses a collection `Part_<Name>` and starts every object, material and image with `<Name>_`. Names must differ by more than upper and lower case.
- **Only the director changes `spec.md`.** An agent who finds a wrong fact reports it with the photo. The director raises the version and tells every agent it affects with `SendMessage`.
- **Only the director uses the Blender MCP.** It drives one open Blender, and two agents in it overwrite each other.

## One heavy job at a time

Start renders, bakes and simulations with `blender_job.py run --heavy` from [helpers.md](helpers.md). It claims the slot, says when it is busy, and gives it back.

If that script can't be used, claim the slot by hand. Making a folder either succeeds or fails, so two agents can't both get it:

```bash
mkdir "work/locks/render" && echo "<agent, task, start time>" > "work/locks/render/owner.txt"
```

In PowerShell, use `New-Item -ItemType Directory "work/locks/render" -ErrorAction Stop`. Leave out `-p` and `-Force`, which hide the failure. Remove the folder when the job has ended, also after a failure. Only the director clears an abandoned claim, after checking that its Blender process is gone.

## Joining, done by the director

Append only accepted versions, one at a time, and look after each one. Use the full path, because Blender's library loading can fail with a relative one:

```python
with bpy.data.libraries.load(r"<full path>/parts/Lid/v01.blend", link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == "Part_Lid"]
bpy.data.collections["Model"].children.link(dst.collections[0])
```

1. Compare object names and counts with the notes. A name ending in `.001` means something clashed.
2. Replace each part's stand-in materials with those from `materials/`. Bring in the studio last.
3. Run the mesh check and the movement sweep from [modeling.md](modeling.md). Use its `tree` and `inside` functions on parts at rest to find neighbors that run into each other.
4. A gap or a collision goes back to the part's builder with a measurement. Don't model the repair yourself.
5. Save, then have the Gate agent measure the joined model.

## If an agent fails, stops or is late

- Look at the files, not at its message. "Finished" isn't proof.
- Keep its newest complete version and send a replacement with the same brief, the path of that version and the minutes that are left.
- The director never takes over the work. While a replacement runs, go on with everything that doesn't need it.

## Task list

One line for each task: agent, part, state. States: waiting, working, in review, returned, accepted, joined. Log start and end in `job.md`, so the report can say where the time went.
