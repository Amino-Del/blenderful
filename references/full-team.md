# Full team (max mode)

Read this only when the user chose Full team. Separate pieces are built at the same time, and fresh agents who didn't build them review the work. The aim is a faster and better result. Neither is guaranteed, and it costs the most usage, so split only what is truly separate and never drop a check to save time.

You are the lead. You own the plan, the shared files, the joined model and the live Blender. Limits marked * are starting values.

## What to split

| Work at the same time | Keep with one agent |
|---|---|
| Studying different views, text, materials, motion | Deciding the final measurements |
| Finding the light in different photos | One shared color for each material |
| Separate parts: lid, tray, hinge, cable, button | One solid body, even if it has six sides, because its sides share edges |
| Flattening labels, making textures | The rough model of the whole object |
| Studio and camera path, tried on the rough model | Joining parts, and anything in the live Blender |
| Reviewing different parts, or one model for different faults | Fixing two faults on the same part |

If an object has only one or two separate parts, study and review in parallel but build with one agent. Say so in the plan.

Have three to five agents working at once*, fewer when memory is short or the load choice is Gentle. Start the next task when one finishes. Don't wait for a whole group unless the next step needs all of it. If the user is low on usage, offer another mode before starting.

## Shared folder

```text
3d-models/<object>/
  job.md             lead only: choices, plan, task board, news
  spec.md            lead only: the agreed facts, with a version number
  analysis/<topic>.md        one file per study agent
  parts/<part>/v01.blend     that part's builder only
  parts/<part>/v01.md        its handoff note
  reviews/<part>-v01-<reviewer>.md   that reviewer only
  joined/v01.blend           lead only
  work/locks/                one folder per heavy job in progress
  work/jobs/                 state and logs of background jobs
```

These rules stop agents overwriting each other:

- **One owner per file.** Everyone else only reads it. Two tasks that need the same file run one after the other.
- **Versions are never changed.** A fix is saved as `v02`. Reviews and joins name the exact version they used.
- **Finish, then publish.** Save under a temporary name such as `v02.partial.blend`, check that it opens, then rename it. Write the handoff note last. A version without its note isn't ready.
- **Own names.** Each builder uses a collection called `Part_<Name>` and starts every object, material and image name with `<Name>_`. Names must differ by more than upper and lower case.
- **Only the lead changes `spec.md`.** Anyone who finds a wrong fact reports it with evidence. The lead confirms it in a second view, raises the version, adds a line to the news in `job.md`, and tells every agent whose part it affects. A part built on an older version is checked again before joining.
- **Only the lead uses the Blender MCP.** Subagents can see those tools, so tell each one not to call them. They run their own Blender in the background, on their own copy.

## One heavy job at a time

Agents share one graphics card and one memory. Start renders, simulations and other heavy work with `blender_job.py run --heavy` from [helpers.md](helpers.md). It claims the slot, waits or says it is busy, and gives the slot back. More than one slot is allowed only after `measure` on this computer.

Without the script, an agent claims the job by hand. Both ways use the same folder, so they respect each other. Creating a folder either succeeds or fails, so two agents can't both get it:

```bash
mkdir "work/locks/render" && echo "<agent, task, start time>" > "work/locks/render/owner.txt"
```

In PowerShell, use `New-Item -ItemType Directory "work/locks/render" -ErrorAction Stop`. Leave out `-p` and `-Force`, which hide the failure.

- If it fails, do other work and try again later.
- Start only with enough free memory: about 6 GB for a render and 3 GB for other heavy work*. On a computer with 8 GB or less, run one agent's Blender at a time.
- Remove the folder when the job has ended, also after a failure.
- Only the lead clears an abandoned claim, after confirming that its Blender process is gone.

Small modeling steps and tiny stills need no claim. Final video frames are rendered by the lead when nothing else is running.

## Stages

**1. Study, in parallel.** One agent for each pair of views, one for materials and color, one for text, one for motion if anything moves. Each writes what it saw, how sure it is, and what it couldn't see.

**2. Agree on the facts.** You settle disagreements and write `spec.md`: the chosen version (one-to-one, cleaned up or both), agreed changes, wanted results, the renderer and its limits; units, axes, dimensions with confidence; a part list with owner, position and size; every place two parts meet, the gap, and which part owns that edge; material values; pivots, angles and timing; agreed guesses.

**3. Rough model and sizes, together.** One agent works out the sizes with `size_check.py` while another, or you, builds the whole object from the tape lengths. Then correct the values and pass the sizing gate in [fast-workflow.md](fast-workflow.md) and the table in [modeling.md](modeling.md). Nothing that depends on shape starts earlier. Meanwhile others can flatten labels, prepare matched photo crops and draft the studio. Once the rough model and cameras pass, one agent works out the light and base colors with [light-matching.md](light-matching.md), writes them to `analysis/light.md`, and repeats it when the shapes are final. Builders use those values and don't invent their own.

**4. Build parts, in parallel.** Each builder works to `spec.md`, checks its own part and writes a handoff note.

**5. Review each part as soon as it is ready.** A fresh agent who built nothing on that part reviews it while other parts are still being built. It reports and never edits. The builder makes the fixes, because it knows the part. After two returns, you decide: take it over, change the spec, or accept the fault and list it.

**6. Join.** Append only accepted versions, one at a time, and look after each one. Use the full path, because Blender's library loading can fail with a relative one:

```python
with bpy.data.libraries.load(r"<full path>/parts/Lid/v01.blend", link=False) as (src, dst):
    dst.collections = [c for c in src.collections if c == "Part_Lid"]
bpy.data.collections["Model"].children.link(dst.collections[0])
```

Compare object names and counts with the handoff notes. A name ending in `.001` means something clashed. Then run the mesh check and the movement sweep, and use the sweep's `tree` and `inside` functions on parts at rest to find neighbors that run into each other.

**7. Review the whole, in parallel.** Three fresh reviewers with different jobs, all on the same joined version:

- *Shape and fit:* the matched views from `matched_views.py`, measurements, gaps, collisions, movement, every side.
- *Appearance:* the matched comparison in [judging.md](judging.md), covering color, texture, text and light, part by part.
- *Technical:* missing textures, names, hidden objects, whether the file opens on its own, and whether it can produce every result the user chose.

Remove duplicates, check each finding against the references, and send it to the part's owner. Reject findings that are wrong and note why. Review again whatever changed, plus the parts that touch it.

**8. Judging, only if chosen,** and after the main result exists. Run the team size and methods the user picked in [judging.md](judging.md). The builder of a part can be its fixer, which keeps the file rules above. Fixers count toward the team size, and each fix is a new version that you join. Reviewers know the project, so they never act as judges and their findings never count in a judging result.

**9. Render and deliver.** One agent who didn't render goes through the delivery list in [checks.md](checks.md) on the finished files.

## Task board

Keep one line per task in `job.md`: task, owner, files it may write, what it waits for, state, start and finish time. States: waiting, working, ready for review, returned, accepted, joined.

Check the files before changing a state. An agent's message that it has finished isn't proof. The times show whether working in parallel helped, so report them at the end.

If an agent fails, stops or runs out of usage, keep its last published version and give the task to a new agent or do it yourself. If subagents aren't available at all, tell the user and offer another mode.

Give each agent the effort level from [fast-workflow.md](fast-workflow.md).

## Brief for a builder

> Build one part: [part]. Goal: [what it should look like and where it is seen].
> Read: `spec.md` version [n], `references/modeling.md`, `references/blender-notes.md`, and these images: [files].
> Write only in `parts/[part]/`. Everything else is read-only, because others are working on it.
> Use Blender at [full path] in the background on your own file. Don't call any Blender MCP tool or touch an open Blender window. No downloads or installs.
> Start heavy jobs only with [full path]/scripts/blender_job.py run --heavy. If it answers with exit code 6, do other work and try again later. Stop any process you started before you finish.
> Version: [one-to-one or cleaned up]. Agreed changes: [list or none]. Cleaned up means the same detail without wear, never simpler.
> Compare your part with the photos from every side that shows it, and run the mesh check.
> Save `v01.blend`, then `v01.md` with: spec version, object names, size, checks and their results, known faults, guesses, and anything in the spec that looks wrong.
> Reply with the path and the open problems.

## Brief for a reviewer

> Review [part or joined file], version [n]. You didn't build it. Find what is wrong; don't fix or change it.
> Agreed changes and removed wear are listed in `spec.md` and are not faults.
> Compare the file itself with `spec.md` and these photos: [files]. Read the builder's note only after your own check.
> Work on a copy in the background. Don't call any Blender MCP tool. Your focus: [shape and fit, appearance, or technical].
> Write only `reviews/[name].md`. For each fault: place, evidence (image and measurement), how serious, and which part owns it. Separate what you measured from what you suspect. List what you couldn't check.
> End with "accept" or "return". Finding nothing is a valid result, but say what you checked.
