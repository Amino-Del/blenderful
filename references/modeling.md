# Modeling: method, rough model, checks

Read this before building. Limits marked * are starting values.

## 1. Plan each part before making it

Write one line per part in `job.md`: name, method, overall size, how it attaches, what moves it.

| Shape | Start with | Watch for |
|---|---|---|
| Molded or machined body | Flat outline with its real corner radius, extruded. Then holes, then a bevel modifier | Shading around holes (section 4) |
| Round part: bottle, knob, wheel, cup | Half outline turned around its axis | Merge the points on the axis |
| Smooth flowing body: mouse, helmet, car | Coarse four-sided cage with Subdivision Surface | The surface is smaller than the cage (section 3) |
| Tube, cable, wire, trim | Curve with a round or custom section | Kinks where the bend is tighter than the tube |
| Repeated part: vent, screw, link | One part, then an Array or linked copies | Change the original, never one copy |
| Panel, card, thin shell | Flat shape with Solidify, then bevel | Apply scale first |
| Cloth, folds, organic form | Sculpt or cloth simulation on a rough shape | Hard to repeat, so save the result |
| Landscape, plants, crowds | Terrain mesh and scattered instances | Memory and distance (scene preset) |

If two methods fit, take the one where a wrong measurement can be fixed by changing one number.

## 2. Rough model of the whole object first

Start it while the sizes are still being worked out, and keep every size as a named value.

1. Make every main part as a simple solid at its measured size and position. No rounding, holes or materials.
2. Put moving parts on their real pivot now and open them once. A wrong hinge changes the shapes around it.
3. Compare every view that has a reference. Write a table: feature, size in the reference, size in the model, difference.
4. **Scale gate.** Go on only when the overall sizes are within 1%*, the position of every main feature is within 2%* of the object's longest side, and a second measured length is within 1%*. The Gate agent measures and `project.py gate` decides. A gap explained by a weak reference is written in `exceptions` with the photo and the reason.

Outline overlap can't replace the table. It barely changes for a part 3% too wide, and it can't see a missing hole.

**Reading sizes from a photo.** Nearer things look larger. A front face measured with the scale of the object's middle comes out too big. Set the camera first, or compare only things at the same distance from it.

## 3. Get the shape from few, well-chosen measurements

- **Outlines:** measure where the shape changes, such as the start and end of each curve, the narrowest and widest points, and every step. Evenly spaced points miss short features.
- **Subdivision:** measure the finished surface, not the cage. A tube with an 8-sided cage comes out about 10% too narrow, 16 sides 2.5%, 32 sides under 1%. Scale the cage up to compensate. For a tighter corner, move the support loops closer to the edge or use a crease.

## 4. Holes, rounding and shading

- Order: base shape, holes, bevel. Apply scale before any of them.
- Turn on **Harden Normals** in the bevel, or put a **Weighted Normal** modifier last. One of them is enough. Without it, flat faces shade as if they were slightly bent.
- Holes in a curved wall also need the wall itself to be fine enough. Use 128 or more sides* around a cylinder that has a hole in it.
- Keep modifiers live until the part passes. Keep cutters in a hidden collection.

Bevel segments for a 90-degree corner, by its radius in pixels in the closest shot:

| Radius | 10 px | 30 px | 60 px | 115 px | 250 px | 500 px |
|---|---|---|---|---|---|---|
| Segments | 4 | 7 | 9 | 12 | 18 | 25 |

## 5. Check each part as it is finished

This only reads the scene. Open edges are normal on a label or cloth and wrong on a solid part. `inside_out` means nothing on an open mesh.

```python
import bpy, bmesh
def audit(o):
    dg = bpy.context.evaluated_depsgraph_get(); e = o.evaluated_get(dg)
    bm = bmesh.new(); bm.from_mesh(e.to_mesh())
    r = {"open_edges": sum(x.is_boundary for x in bm.edges),
         "bad_joins": sum(not x.is_manifold and not x.is_boundary for x in bm.edges),
         "flipped_neighbors": sum(x.is_manifold and not x.is_contiguous for x in bm.edges),
         "loose_points": sum(not v.link_faces for v in bm.verts),
         "zero_area_faces": sum(f.calc_area() < 1e-12 for f in bm.faces),
         "inside_out": bm.calc_volume(signed=True) < 0,
         "scale_not_applied": any(abs(s - 1) > 1e-4 for s in o.scale),
         "size_mm": [round(d * 1000, 2) for d in o.dimensions]}
    bm.free(); e.to_mesh_clear(); return r
result = {o.name: audit(o) for o in bpy.data.collections["Model"].all_objects if o.type == "MESH" and not o.hide_render}
```

## 6. Moving parts

- Parent to the pivot without moving the part: set `part.matrix_parent_inverse = pivot.matrix_world.inverted()` after placing the pivot, then confirm the part has not jumped.
- Sweep the whole movement. The step must be small enough for the thinnest part: `degrees(thinnest / distance from pivot)`. A 1 mm latch 38 mm from the hinge needs 1.5 degrees or less. Steps of 5 degrees miss it completely.
- Set the keyframe handles to **Auto Clamped**. Plain Automatic handles swing past the end position.

```python
import bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
def tree(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.data; w = e.matrix_world
    return BVHTree.FromPolygons([w @ v.co for v in m.vertices], [tuple(p.vertices) for p in m.polygons]), w @ m.vertices[0].co
def inside(t, p):
    d = Vector((.3713, .5571, .7431)).normalized(); n = 0; hit = t.ray_cast(p, d)
    while hit[0] is not None: n += 1; hit = t.ray_cast(hit[0] + d * 1e-6, d)
    return n % 2 == 1
def sweep(pivot, moving, fixed, axis, start, end, step):
    keep = pivot.rotation_euler.copy(); bad = []; n = max(1, math.ceil(abs(end - start) / step))
    for i in range(n + 1):
        a = start + (end - start) * i / n; pivot.rotation_euler[axis] = math.radians(a); bpy.context.view_layer.update()
        for m in moving:
            for f in fixed:
                (tm, pm), (tf, pf) = tree(m), tree(f)
                if tm.overlap(tf) or inside(tf, pm) or inside(tm, pf): bad.append((round(a, 2), m.name, f.name))
    pivot.rotation_euler = keep; bpy.context.view_layer.update(); return bad
```

Run it on a saved copy or before adding keyframes. Parts that touch by design, such as a hinge pin in its sleeve, will show up, so leave those pairs out and look at them.
