# Matching a photo's light and colors

Use this when a render has to look like a photo: one-to-one copies, matched comparisons, judging with real photos, or a scene set "like the photos". For a model shown only in the plain studio, the color step in [studio.md](studio.md) is enough.

A photo mixes three things: the object's own color, the room's light, and reflections. If you copy a color straight from a photo, the room is baked into it and the model looks wrong in any other light. So find the light first, then the colors. The colors then carry over to any studio, and the light stays with that photo.

Limits marked * are starting values.

## Before you start

- The camera matches the photo and the shapes are right ([blender-notes.md](blender-notes.md)). Moving parts stand as they do in that photo. In a test, placing a 6 cm glossy ball 3 mm off moved the light it showed by about 12 degrees.
- Work on a saved copy of the file.
- Leave out pixels that can mislead: burned-out white (above 0.97), edges between parts, print, dirt, and anything covered by a hand.
- Find one surface whose real color is known. White printer paper is about 0.8 in linear values. Without one, light and color can't be separated: a darker object under a stronger light gives the same photo. Then assume a value for the whitest part, and call the colors estimated.
- Phones change contrast. If dark and bright areas can't both be matched, try one shared gamma for all photos (Color Management, about 0.8 to 1*) and keep the value with the smallest error.

## 1. Find where the light comes from

Every spot on a glossy part mirrors one direction in the room. With the camera and shape known, that direction can be calculated, and the brightness of the spot tells how bright the room was there. This gives two views of the same data:

| View | Shows | Read it like this |
|---|---|---|
| Mirror map | The middle brightness for each direction | Bright areas are windows, lamps and white walls. A dark shape near the camera is usually the photographer. Empty directions are unknown, not dark |
| Glint map | The share of very bright spots for each direction, at two or three limits | Small, strong lamps that an average hides. If the limits are drawn as red, green and blue, the colors mean strength, not the color of the light |

Both are measurements. They aren't textures or light setups, and brightness scaled for one photo can't be compared with another photo.

Use the color channel in which the part is nearly black, because there almost everything is reflection: red for a blue part, blue for an orange one, any for black. Rough or pale parts don't work.

Trust a light when two parts, or two areas facing different ways, point to it. If one glint disagrees with a light that others confirm, the surface there is probably tilted or rounded wrongly. That makes glints a good check on corner radius.

## 2. Solve how strong each light is

Light adds up. Render the scene once for each light alone, and the photo is a weighted sum of those pictures. A small calculation finds the weights, which can't be negative.

Place a soft area light at each direction found, plus an even world light for the rest of the room. Include the table or sheet the object lies on, because it throws light back. Solve on the known surface only. In a test, letting a wrongly colored part take part left gray at 0.52 after three rounds instead of 0.30.

## 3. Correct the colors

With the light fixed, compare each part with the photo on a flat, evenly lit area and multiply its base color by the difference, in linear values. Then solve the light again, because colored parts reflect onto each other. Two or three rounds are enough.

Set roughness last. If a highlight is in the right place but too sharp or too wide, change roughness, not the light.

Share one color per material across all photos. Solve the light for each photo separately, since the object or the camera person moved.

## The calculation

This is for Cycles. With another renderer, solve the light in Cycles first, then follow [renderers.md](renderers.md).

Set the render size to a small version of the photo with the same shape, such as 240 x 180. Hide other lights from the camera. `lights` are the area lights you placed, each at 1 watt, and `sky` is the world's Background node.

```python
import bpy, numpy as np, os
s = bpy.context.scene; r = s.render; F = r"<project>/work/light"; os.makedirs(F, exist_ok=True)
lin = lambda p: np.where(p <= .04045, p / 12.92, ((p + .055) / 1.055) ** 2.4)
def load(path, fit=False):
    g = bpy.data.images.load(path); w, h = r.resolution_x, r.resolution_y
    if fit: g.scale(w, h)
    k = np.empty(w * h * g.channels, np.float32); g.pixels.foreach_get(k); bpy.data.images.remove(g); return k.reshape(h, w, -1)
def shot(name, clear):
    i = r.image_settings; i.media_type = "IMAGE"; i.file_format = "OPEN_EXR"; i.color_depth = "32"; i.color_mode = "RGBA"
    r.film_transparent = clear; r.filepath = os.path.join(F, name + ".exr"); bpy.ops.render.render(write_still=True); return load(r.filepath)
def look(part):
    """for every pixel of one part: is it safe to use, mirrored direction, cosine of the viewing angle"""
    m = bpy.data.materials.new("Studio_look"); t = m.node_tree; t.nodes.clear(); N, L = t.nodes.new, t.links.new; v = s.view_layers[0]
    c, g, e, u, a, d = [N("ShaderNode" + k) for k in ("TexCoord", "NewGeometry", "Emission", "OutputMaterial", "VectorMath", "VectorMath")]
    a.operation = "MULTIPLY_ADD"; a.inputs[1].default_value = a.inputs[2].default_value = (.5, .5, .5); d.operation = "DOT_PRODUCT"
    L(c.outputs["Reflection"], a.inputs[0]); L(c.outputs["Reflection"], d.inputs[0]); L(g.outputs["Incoming"], d.inputs[1]); L(e.outputs[0], u.inputs[0])
    keep = s.cycles.samples, s.cycles.use_denoising; s.cycles.samples, s.cycles.use_denoising = 1, False; v.material_override = m
    for o in bpy.data.collections["Model"].all_objects: o.is_holdout = o.name != part
    L(a.outputs[0], e.inputs[0]); A = shot("look_a", True); L(d.outputs["Value"], e.inputs[0]); B = shot("look_b", True)
    for o in bpy.data.collections["Model"].all_objects: o.is_holdout = False
    v.material_override = None; bpy.data.materials.remove(m); s.cycles.samples, s.cycles.use_denoising = keep; ok = A[..., 3] > .99
    for ax in (0, 1):
        for k in (-1, 1): ok &= np.roll(ok, k, ax)
    return ok, A[..., :3] * 2 - 1, np.sqrt(np.clip((1 + B[..., 0]) / 2, 0, 1))
def mirror(photo, part, channel, step=10):
    """brightest mirrored directions, in the azimuth and elevation of studio.md"""
    ok, D, cos = look(part); ok &= cos > .25; d = D[ok]; p = lin(load(photo, True)[ok][:, channel]) / (.04 + .96 * (1 - cos[ok]) ** 5)
    az = np.degrees(np.arctan2(d[:, 0], -d[:, 1])) // step * step + step / 2; el = np.degrees(np.arcsin(np.clip(d[:, 2], -1, 1))) // step * step + step / 2; G = {}
    for a, e, b in zip(az, el, p): G.setdefault((float(a), float(e)), []).append(float(b))
    return sorted(((round(float(np.median(b)), 2), a, e, len(b)) for (a, e), b in G.items() if len(b) > 3), reverse=True)
def solve(photo, known, parts, lights, sky):
    """strength of each light (last row: the sky), color factor per part, mean error out of 255"""
    M = {n: look(n)[0] for n in {known, *parts}}; raw = load(photo, True)[..., :3]; P = lin(raw); fine = raw.max(-1) < .97; A = []
    for n in range(len(lights) + 1):
        for k, o in enumerate(lights): o.hide_render = k != n
        sky.inputs[0].default_value = (1, 1, 1, 1); sky.inputs[1].default_value = float(n == len(lights)); A.append(shot("light_%02d" % n, False)[..., :3])
    A = np.stack(A, 2); q = M[known] & fine; X = np.zeros((A.shape[2], 3))
    for c in range(3):
        w = 1 / (P[q][:, c] + .01); a = A[q][:, :, c] * w[:, None]; H = a.T @ a + 1e-6 * np.eye(len(X)); g = a.T @ (P[q][:, c] * w)
        for _ in range(3000):
            for j in range(len(X)): X[j, c] = max(0, X[j, c] + (g[j] - H[j] @ X[:, c]) / H[j, j])
    R = np.einsum("hwlc,lc->hwc", A, X); enc = lambda x: np.where(x <= .0031308, x * 12.92, 1.055 * np.clip(x, 1e-9, 1) ** (1 / 2.4) - .055); f = {}; used = np.any(list(M.values()), 0) & fine
    for n in parts:
        k = M[n] & fine; y = R.mean(-1); lo, hi = np.quantile(y[k], (.2, .6)); k &= (y >= lo) & (y <= hi); f[n] = (np.median(P[k], 0) / np.maximum(np.median(R[k], 0), 1e-5)).round(3).tolist()
    return X.round(3).tolist(), f, round(float(255 * np.abs(enc(R) - raw)[used].mean()), 1)
```

1. `mirror(photo, "Lid", 0)` lists brightness, azimuth, elevation and number of pixels. Place lights at the strong ones.
2. `solve(photo, "Paper", ["Lid", "Base"], lights, sky)` gives watts per light for red, green and blue, and the color factors.
3. Multiply the base colors by the factors and solve again. Keep them between 0.002 and 0.9. If one channel goes over, scale all three down together, because cutting off one channel changes the hue.
4. Set each light's power to its largest value and its color to the three values divided by that. Set the sky's color to its row at strength 1. Unhide the lights.

Check the result on a photo or area you did not use. If the error stays above about 5 out of 255*, look for a missing light, a wrong shape or a moved part before changing colors again. The fit can only choose from the lights you placed. Look at the solved lights too: a strongly colored one that no lamp or wall in the room explains can tint a gray part that faces it. Pull its color toward the average of all the lights, keep its brightness, and compare again.

In a test with a made-up object and two hidden lamps, `mirror` found both to within one 10 degree step, and the strongest came out within 1%. After two color corrections, gray and blue were within 3% of their true main values and the mean error was about 2 out of 255. The usual studio lights could not reproduce that picture: the error stayed at 25. Real photos, with their own processing and clutter, will be harder.

## 4. Compare part by part

One number for the whole picture hides faults that cancel out. For each part, and for each photo, compare photo and render on:

- brightness, color, and contrast inside the part
- the darkest and brightest 2%, which show missing highlights and shadows that are too light
- fine texture and sharpness

Then mark the ten biggest differences on the picture and look at them side by side. Fix in this order: light, base color, roughness, small relief, wear. If every part is off the same way, the light is wrong. If one part is off in every photo, its material is wrong. If it is off in one photo only, look for a reflection, a shadow or a moved part.

## 5. Match the photo's look, for comparisons only

A clean render beside a phone photo gives itself away. For a matched comparison or a blind test, treat the render like the photo, in this order: render at the photo's pixel size, match brightness, focus blur, slight sharpening, grain, JPEG. Cut both out in the same way. Brightness comes first because grain depends on it. Find the focus distance by seeing which edges in the photo are sharpest. Never add these effects to the user's finished pictures unless they ask for them.

**Moving to the studio.** Studio lights are often stronger mirror images than the room was, so glossy dark parts can turn pale. If the colors matched the photos and only the studio shot looks washed out, make the lights less intense or lower the part's specular level a little for that shot. Leave the base color alone.

## Write it down

Record this in `job.md`, or in `analysis/light.md` in Full team, so nobody has to work it out twice:

- for each photo: camera, lights (azimuth, elevation, distance, size, watts, color), sky, gamma, error, and the directions with no information
- for each material: base color, roughness, which surface was assumed known, and which photos agree
- what was tried and ruled out, such as a glint that turned out to be a wrong corner

## When this isn't enough

These come from one finished project. Renders lit this way passed as photos one at a time, but were picked out every time beside the real photo. Nobody measured what each step added, so treat them as ideas:

- When a few lights can't match a complex room, split the half of the room the object faces into 100 or more patches and solve them together, with a rule that keeps neighbors similar.
- Large shiny parts may need sharper reflections than the solved light has. The measured mirror map can serve as the world picture for reflections only (Light Path, Is Glossy Ray), while the solved light handles everything else. This replaced lamps placed by hand from the glint map.
- If many small test renders are needed, keep one background Blender open for all of them. In that project a small test picture then took 5 to 15 seconds instead of 60 to 180.
- Reflections measured on one glossy part leave gaps. Clear glints on other parts can fill in directions the first part doesn't face.
