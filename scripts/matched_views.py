"""Render the model from the solved camera of each photo, beside the photo and as an overlay.

  "<blender>" -b --factory-startup --disable-autoexec --python matched_views.py -- --blend FILE --cameras cameras.json --out FOLDER [--photos NAME ...] [--max 1200]

Opens the .blend without saving it. Plain gray views, so they show shape and position only, not materials.
Photos must be the upright copies that were marked. Meant for a reviewer who didn't build the model.
Exit: 0 all views made, 2 bad input, 4 unreadable file, 5 some views missing."""
import argparse, os, re, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import arguments, finish, guard, read_json, write_json
import numpy as np
try: import bpy
except ImportError: bpy = None


def pixels(path):
    """Picture as rows from top to bottom, RGBA from 0 to 1."""
    image = bpy.data.images.load(path, check_existing=False); w, h = image.size
    if not w or not h: raise RuntimeError("can't open " + path)
    flat = np.empty(w * h * image.channels, np.float32); image.pixels.foreach_get(flat); a = flat.reshape(h, w, image.channels)[::-1]
    bpy.data.images.remove(image)
    if a.shape[2] == 1: a = np.repeat(a, 3, 2)
    if a.shape[2] == 3: a = np.concatenate([a, np.ones((h, w, 1), np.float32)], 2)
    return a[..., :4]


def save(path, rgb):
    h, w = rgb.shape[:2]; image = bpy.data.images.new("out", w, h, alpha=False)
    full = np.concatenate([rgb, np.ones((h, w, 1), np.float32)], 2)[::-1].astype(np.float32)
    image.pixels.foreach_set(full.ravel()); image.filepath_raw = path; image.file_format = "PNG"; image.save(); bpy.data.images.remove(image)


def main():
    if bpy is None: finish(3, problem="run this with Blender, not plain Python")
    ap = argparse.ArgumentParser()
    for name in ("--blend", "--cameras", "--out"): ap.add_argument(name, required=True)
    ap.add_argument("--photos", nargs="*"); ap.add_argument("--max", type=int, default=1200); a = ap.parse_args(arguments())
    blend, out = os.path.abspath(a.blend), os.path.abspath(a.out); data = read_json(os.path.abspath(a.cameras)); cameras = data.get("photos", {})
    if not os.path.isfile(blend): finish(2, problem="no such file: " + blend)
    wanted = a.photos or list(cameras); unknown = [p for p in wanted if p not in cameras]
    if unknown or not wanted: finish(2, problem="no camera for: " + (", ".join(unknown) or "any photo"))
    bpy.ops.wm.open_mainfile(filepath=blend, load_ui=False, use_scripts=False)
    scene = bpy.context.scene; r = scene.render; model = bpy.data.collections.get("Model")
    if model:
        keep = set(model.all_objects)
        for o in scene.objects:
            if o not in keep: o.hide_render = True
    camera = bpy.data.objects.new("matched_view", bpy.data.cameras.new("matched_view")); scene.collection.objects.link(camera); scene.camera = camera
    camera.data.clip_start, camera.data.clip_end, camera.data.sensor_fit, camera.data.sensor_width = .01, 1000, "AUTO", 36
    r.engine = "BLENDER_WORKBENCH"; r.film_transparent = True; r.use_border = False; r.resolution_percentage = 100; r.use_compositing = r.use_sequencer = False
    r.pixel_aspect_x = r.pixel_aspect_y = 1; scene.view_settings.view_transform = "Standard"
    shading = scene.display.shading; shading.light = "STUDIO"; shading.color_type = "SINGLE"; shading.single_color = (.7, .7, .7); shading.show_cavity = True
    r.image_settings.media_type = "IMAGE"; r.image_settings.file_format = "PNG"; r.image_settings.color_mode = "RGBA"
    os.makedirs(out, exist_ok=True); made, failed = [], []
    for number, name in enumerate(wanted, 1):
        c = cameras[name]; stem = "%02d_%s" % (number, re.sub(r"[^\w-]+", "_", os.path.splitext(name)[0])[:40])
        try:
            W, H = c["width"], c["height"]; s = min(1, a.max / max(W, H)); w, h = max(1, round(W * s)), max(1, round(H * s))
            R, t = np.array(c["rotation"]), np.array(c["move_m"]); eye = -R.T @ t; M = np.eye(4)
            M[:3, 0], M[:3, 1], M[:3, 2], M[:3, 3] = R[0], -R[1], -R[2], eye             # Blender looks along -Z with Y up
            camera.matrix_world = [list(map(float, row)) for row in M]
            camera.data.lens = c["focal_px"] * 36 / max(W, H); r.resolution_x, r.resolution_y = w, h
            shot = os.path.join(out, stem + "_model.png"); r.filepath = shot
            if os.path.exists(shot): os.remove(shot)
            bpy.ops.render.render(write_still=True); view = pixels(shot); alpha = view[..., 3:]; solid = view[..., :3] * alpha + .92 * (1 - alpha)
            item = {"photo": name, "model": shot, "empty": bool(alpha.max() < .5), "lens_bend_ignored_px": c.get("bend_px")}
            if c.get("file"):
                photo = pixels(os.path.abspath(c["file"]))
                if photo.shape[:2] != (H, W): raise RuntimeError("photo is %dx%d, but the marks were made at %dx%d" % (photo.shape[1], photo.shape[0], W, H))
                small = photo[(np.arange(h) * H / h).astype(int)][:, (np.arange(w) * W / w).astype(int), :3]
                m = alpha[..., 0] > .5; edge = np.zeros_like(m); edge[1:] |= m[1:] != m[:-1]; edge[:, 1:] |= m[:, 1:] != m[:, :-1]; edge[:-1] |= edge[1:]; edge[:, :-1] |= edge[:, 1:]
                over = np.where(alpha > .5, .5 * small + .5 * solid, small); over[edge] = (1, .1, .1)
                item["side"] = os.path.join(out, stem + "_side.png"); item["overlay"] = os.path.join(out, stem + "_overlay.png")
                save(item["side"], np.concatenate([small, solid], 1)); save(item["overlay"], over)
            made.append(item)
        except Exception as e: failed.append({"photo": name, "problem": str(e).strip()[:200]})
    failed += [{"photo": q["photo"], "problem": "the model isn't in view"} for q in made if q["empty"]]
    note = None if data.get("usable", True) else "These cameras come from a solve whose sizes were not established"
    write_json(os.path.join(out, "views.json"), {"blend": blend, "views": made, "failed": failed, "note": note})
    finish(5 if failed else 0, views=len(made), failed=failed, folder=out, note=note)


if __name__ == "__main__": guard(main)
