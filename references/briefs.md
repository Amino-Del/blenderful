# Briefs for the agents

Copy a brief word for word and fill in the `<angle brackets>`. Send all agents of a wave in **one message**, each with `run_in_background: true`. Use the general-purpose agent type, or Explore for testers. Never a fork.

Every brief begins with this block:

> Project: `<project>`. Skill: `<skill>`. Python: `<python>`. Blender: `<blender>`. Object: `<object, version, agreed changes>`. References: `<project>/refs`, read only.
> You have `<n>` minutes. Save something usable after half of that and improve it. At the limit, stop and hand in what you have.
> Write only in the paths named below. Don't use any Blender MCP tool, the open Blender window, downloads, installs or further agents. Run Blender in the background on your own file. Heavy renders only through `<skill>/scripts/blender_job.py run --heavy`. If it answers with exit code 6, do something else first. If a helper script fails, use its "Instead" steps in `<skill>/references/helpers.md`. Don't debug it.
> Axes: front faces -Y, +X is the object's own left, ground at z = 0, meters.
> Reply in at most 80 words: the path, the result, open problems. Details go in the file.

## Wave 1: study and rough model

**Video** (7 minutes)
> Index every video in `refs` with `video_index.py` (see `helpers.md`). Look at every sheet. In `analysis/video.md`, give each side and part its best frame with time, and a state: clear, weak, not found yet. Check front against back and left against right twice, using a fixed feature. Save the best full-size frames to `work/frames/`. After 3 minutes, publish the first list, because others wait for it. If there is no video, do this with the photos.

**Outside** (6 minutes)
> From the photos, describe front, back, left, right and top in `analysis/outside.md`: every part with a name, its shape, edges, thickness, and how it meets its neighbors. Suggest how to split the object into separate parts for builders. List differences between parts that look equal. For furniture, read `furniture.md` first.

**Hidden** (6 minutes)
> Study the underside, inside, back, joints, holes and moving parts. Write `analysis/hidden.md`: what is visible, in which photo or frame, and what isn't. For each gap, propose a plausible guess and label it. For anything that moves: pivot, axis, angle, timing.

**Sizes** (7 minutes)
> Read "Sizes" in `helpers.md`. Read `refs/measurements.txt` and any tape in the photos. Mark about 12 clear corners and joints in at least three photos each, and run `size_check.py`. Write the agreed sizes in mm to `work/values.json`, each with its state and source. Publish the tape lengths and first estimates there within 2 minutes, because the Rough agent needs them. Keep one measured length out of the scaling and name it as the second length.

**Materials** (7 minutes)
> Read sections on color and light in `light-matching.md`. In `analysis/materials.md`, give for each material: base color with the room light removed, roughness, how highlights look, texture, its scale and direction, wear and where it is. For each photo, note where the light comes from. Cut sharp, straight-on pieces of the photos that can serve as textures to `work/textures/source/`.

**Details** (6 minutes)
> Record everything small that makes it look real: text and logos letter by letter, screws, seams, stitching, scratches, stains, dents, uneven edges. For each: part, position, size, photo, printed or raised. Write `analysis/details.md`. Never invent wording. Mark unreadable text as unreadable.

**Studio** (8 minutes)
> Read `studio.md` and `outputs.md`. Build `studio/v01.blend` with light, background, camera and the agreed pictures or camera path, using a box of the object's size as a stand-in. For "like your photos", also read `light-matching.md`. Find the graphics card as in `checks.md`, render one 1920 x 1080 frame with the final settings, and write its seconds, the device and the memory of this computer to `work/render_test.json`. If the chosen renderer fails, follow the automatic fallback in `renderers.md` and report the switch.

**Rough** (8 minutes)
> Read sections 1 and 2 of `modeling.md`. Build the whole object from plain solids at real size, every part named and in a collection `Model`, moving parts on their pivots. Start now from the photos and `work/values.json`. Keep all sizes as named values at the top of your script. Read `values.json` again after 5 minutes, correct, and save `rough/v01.blend` and the script.

In Lead with helpers, put two briefs in one agent as listed in `SKILL.md` and give it the longer time.

## Scale gate

**Gate** (3 minutes, and again with `SendMessage` for the joined model)
> You didn't build this. Open `<file>` in background Blender on a copy and measure it: overall height, width and depth, the position of every main feature, and the second length. Compare with `work/values.json`. Run `matched_views.py` if `work/sizes/cameras.json` exists, and compare the outline in each view. Write `work/gate.json` in the form shown in `helpers.md`, "Scale gate", with what you measured, not what the notes say. Then name the three largest visible differences with photo and place. Don't fix anything.

## Wave 2: build

**Builder** (`<minutes left until 22, at most 9>` minutes)
> Build `<part>` to final quality. Read `spec.md` and `modeling.md`, and `blender-notes.md` for Blender 5 changes. Photos that show it: `<files>`. Start from its rough shape in `<file>`, keep position and size.
> Rounded edges, real thickness, seams, holes and small differences as in the photos. Follow "What makes it look real" in `schedule.md`. UV map it for `<textures>`. Compare with the photos from each side at least twice.
> Collection `Part_<Name>`, all names start with `<Name>_`. Run the mesh check. Save as `parts/<part>/v01.partial.blend`, check that it opens, rename it to `v01.blend`, then write `v01.md`: object names, size, checks, guesses, faults.

**Texture** (9 minutes)
> Make the shared materials and textures from `analysis/materials.md`, `analysis/details.md` and `work/textures/source/`. Save `materials/v01.blend`, with every material named as in `spec.md` and all images packed. Uneven roughness, right scale and direction, no visible repeats, wear only where the photos show it. Test each on a rounded block in the project's studio light, next to the photo, and correct at least twice.

**Light** (8 minutes)
> Read `light-matching.md`. Match the studio in `studio/` to the agreed setting, on the rough model. Compare brightness, shadow softness and highlight shape with the photo part by part. Save `studio/v02.blend` and the values in `analysis/light.md`.

**Pairs:** the brief is in [judging.md](judging.md). It goes out with this wave.

**Part review** (3 minutes, sent with `SendMessage` to Outside, Hidden or Details)
> New task. You didn't build this part. Compare `parts/<part>/<version>.blend` with `spec.md` and these photos: `<files>`. Check shape, edges, thickness, size and mesh. Write `reviews/<part>-<version>.md`: each fault with place, photo, measured difference and how serious it is. End with "accept" or "return". Don't fix anything.

A returned part goes back to its builder once, with `SendMessage`, not a new agent. If it comes back a second time, give it to another builder with both reviews.

## Realism

The briefs for testers and fixers are in [judging.md](judging.md).

**Realism review** (4 minutes, only if the user picked no test team, or there are no real photos to test with. Sent with `SendMessage` to Outside for shape and edges, Hidden for materials and light, Details for details and wear)
> New task. Compare these renders with these photos: `<files>`. Your focus: `<focus>`. List what makes the render look computer-made, worst first: place, what is wrong, what the photo shows, how to fix it. Write `reviews/realism-<focus>.md`. Don't fix anything.

## Delivery

**Delivery** (3 minutes, sent with `SendMessage` to Video)
> New task. You didn't render this. Go through "After a render" and "Delivery" in `checks.md` for the files in `<project>/results`. Open every picture and a sheet of the video. Open the `.blend` again in a fresh background Blender. Report only what fails.
