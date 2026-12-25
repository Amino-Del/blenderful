# Blender notes

Tested with Blender 5.3.1. Look up anything version-specific in the documentation tools that come with the MCP server before relying on memory, and note working recipes with their version in `job.md`.

## Changed in Blender 5

- `action.fcurves` is gone. Curves are under `action.layers[0].strips[0].channelbags[0].fcurves`. `keyframe_insert` still works.
- `scene.node_tree` is gone. The compositor is `scene.compositing_node_group`.
- `mesh.use_auto_smooth` is gone. Use `bpy.ops.object.shade_auto_smooth()`.
- Boolean solvers are `FLOAT`, `EXACT` and `MANIFOLD`. There is no `FAST`.
- New materials already have a Principled BSDF. Its inputs include `Coat Weight`, `Transmission Weight` and `Subsurface Weight`.
- To save stills, set `image_settings.media_type = "IMAGE"` before the file format.

## Working through the MCP

- Send small steps and look at the result after each. Return data in `result`.
- Long renders block the connection and some background tools stop at 120 seconds. Save the file and render with a separate Blender command.
- Save a numbered copy before any large change and after each accepted part. If the MCP stops answering, check whether Blender is still running, reopen the last numbered file, and confirm the object names before continuing.
- Open files from other people with `--disable-autoexec`, because a `.blend` can contain scripts.

## Building

- Give nearly every edge a small bevel. Sharp edges catch no light and are the most common giveaway. Segments, holes and shading are covered in `modeling.md`.
- Give shells real wall thickness. Model the inside of anything that opens or is clear.
- Look inside ports and holes. They need a rim, metal shell, contacts and depth, not a black shape.
- Model seams, gaps and recesses. A gap catches light in a way a drawn line doesn't. A hairline too fine for the mesh comes out ragged, so draw it in a texture with a slight dip instead.
- Close off the inside behind slots and vents, or daylight shows through. What you see in a hole may belong to another part behind it.
- Start embossing, dust, scratches and dark outlines weaker than seems right, and place them where the photos show them. Evenly spread wear looks fake.
- Surfaces that are too clean gave renders away in a blind test. On a one-to-one copy of a used object, add faint smudges, uneven gloss and very shallow waves, and let scratches and seams vary in strength along their length. Molded plastic is never quite flat.
- Make each seam or line once, either in the mesh or in a texture. The same line taken from two photos came out double.
- A mark painted on from one photo can go straight through to parts behind or below. Limit each one to the side and the parts it belongs to.
- The bottom of a deep hole in colored plastic is rarely black. It takes on a dark tint of the plastic around it. Compare it with the photo.
- **Print nobody can read:** measure the rows, word lengths and letter height, and fill them with soft, unreadable marks. Never make up words. List it as a stand-in in the report.
- Two surfaces in exactly the same place flicker. Lift printed text by about 0.01 mm, or put it in the texture.
- Hide cutting objects from the render.
- Avoid pure black, pure white and perfectly even roughness. Real plastic varies slightly.
- Match text with the closest font, then compare letter by letter. For complex print, flatten a straight-on photo and use it as the texture:

```bash
ffmpeg -nostdin -v error -i "label.jpg" -vf "perspective=x0=TLx:y0=TLy:x1=TRx:y1=TRy:x2=BLx:y2=BLy:x3=BRx:y3=BRy:sense=source,scale=WIDTH:HEIGHT" -frames:v 1 "label.png"
```

The corner order is top-left, top-right, bottom-left, bottom-right.

## Matching a photo

Do this for the rough model, before detail, and again when parts change.

1. Use the full, upright photo. Note its pixel size, and any crop or scale you apply, next to the image. A comparison at the wrong scale has misled a whole build before.
2. Pick sharp corners that are spread out and at different depths. Avoid the soft outline of curved surfaces. Choosing them by eye works better than automatic matching between photos and renders.
3. Set the camera so those points line up, at the photo's own shape. Phone main cameras are usually about 24 to 28 mm equivalent.
4. Test the signs once before relying on them: put a small bright ball at a known place, use a rolled and shifted camera, render, and compare where it lands with where you calculated. Aim for under half a pixel. A positive `shift_x` moves the picture left, and a positive `shift_y` moves it down. Both are fractions of the longer side with the default sensor fit.
5. Put photo and render side by side and overlaid at the same crop. Compare outline first, then features.
6. If one view is off, suspect that camera. If several are off the same way, suspect the model. If two opposite sides are off in opposite directions, suspect a small camera turn.
7. Confirm a coordinate or measurement in a second view before building on it.

Side photos alone can't fix width. Include front, back, top or bottom. Sharp video frames work as extra views for sides the photos miss.

Loose parts can sit slightly differently in each photo. Turn or slide the part for that photo's comparison, and don't build the tilt into its shape.

When size matters and there are three or more good photos, solve the cameras together with `size_check.py` from [helpers.md](helpers.md). It also gives each size a state. If it can't be used, write a short calculation in Blender's Python, which includes NumPy. These rules hold for both:

1. Mark each important point in three or more photos. Each mark gives 2 measurements. Unknowns are 6 per photo, 3 per point and 1 for a shared lens, minus 7. Aim for 1.5 times as many measurements as unknowns*.
2. Keep photos with different zoom or lenses in separate groups, and include a term for lens bending. Remove the worst mark if it is more than six times the median error*, solve again, and repeat. Look at each removed mark in the photo.
3. Compare a second real length that the solve did not use. Within 1%* passes, if it runs in another direction. A low fit error alone does not: in tests, a good-looking fit was sometimes badly wrong, mostly with photos from only one side. Without a second length, call the sizes estimated.

With one photo, say that depth is a guess.

*These targets need testing on real projects.

## Moving parts

- Put an empty exactly on the real pivot, parent the moving parts to it, and animate only the empty.
- Sweep the whole movement with the check in `modeling.md`. A few hand-picked positions miss thin parts.
- Use Auto Clamped keyframe handles, so lids don't swing past their end position.
- Match the timing in the reference. Real lids speed up, and magnets snap over the last few degrees.
