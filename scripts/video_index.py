"""Compare every frame of a clip, group neighbors that look alike, and show the sharpest frame of each group.

  index:  python video_index.py --clip FILE --out FOLDER [--max-shown N]
  search: python video_index.py --clip FILE --out FOLDER --grab SECONDS [--around 0.5]

It never names a viewpoint or a surface, and can't say that one is missing. Whoever looks at the sheets does that.
Needs ffmpeg, ffprobe and NumPy (Blender's own Python has it). It only reads the clip.
Exit: 0 every frame compared, 2 bad input, 3 ffmpeg missing, 4 clip unreadable, 5 some frames not decoded."""
import argparse, json, os, shutil, subprocess, sys, threading, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import arguments, finish, guard, write_json
import numpy as np

LONG = 480                                                   # long side of a tile, in pixels
LIMITS = [.10, .14, .20, .28, .40, .56, .80]                 # how different a frame must be to start a new group
DOTS = dict(zip("0123456789:.", ("111101101101111", "010110010010111", "111001111100111", "111001111001111",
    "101101111001001", "111100111001111", "111100111101111", "111001010010010", "111101111101111",
    "111101111001111", "000010000010000", "000000000000010")))


def find_tool(name, ffmpeg):
    if ffmpeg: places = [os.path.join(os.path.dirname(os.path.abspath(ffmpeg)), name + e) for e in ("", ".exe")]
    else: places = [shutil.which(name), "/opt/homebrew/bin/" + name, "/usr/local/bin/" + name]   # Mac apps may not get the shell's PATH
    for p in places:
        if p and os.path.isfile(p): return p
    finish(3, problem=name + " not found")


def probe(ffprobe, clip):
    want = "stream=width,height,color_transfer:stream_side_data=rotation:packet=pts_time,flags"
    try:
        p = subprocess.run([ffprobe, "-v", "error", "-select_streams", "v:0", "-show_entries", want, "-of", "json", clip],
                           capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
        info = json.loads(p.stdout or b"{}"); stream = info["streams"][0]
    except subprocess.TimeoutExpired: finish(4, problem="ffprobe took over 5 minutes")
    except (ValueError, KeyError, IndexError):
        finish(4, problem="ffprobe can't read it: " + p.stderr.decode("utf-8", "replace").strip()[:200])
    # packets marked D are cut away by the clip's own edit list and are never shown
    times = sorted(float(k["pts_time"]) for k in info.get("packets", []) if "pts_time" in k and "D" not in k.get("flags", ""))
    rotation = next((d["rotation"] for d in stream.get("side_data_list", []) if "rotation" in d), 0)
    return times, rotation, stream.get("color_transfer") in ("arib-std-b67", "smpte2084")


def read_log(path):
    with open(path, encoding="utf-8", errors="replace") as f: return f.read().strip()


def open_decoder(ffmpeg, clip, log_path):
    """Start ffmpeg and read the stream header. Older versions call the frame option -vsync."""
    size = f"scale='if(gte(iw,ih),{LONG},-2)':'if(gte(iw,ih),-2,{LONG})':flags=area"
    for option in (["-fps_mode", "passthrough"], ["-vsync", "0"]):
        with open(log_path, "wb") as log:
            p = subprocess.Popen([ffmpeg, "-nostdin", "-v", "error", "-i", clip, "-map", "0:v:0", "-vf", size, *option,
                "-pix_fmt", "yuv444p", "-strict", "-1", "-f", "yuv4mpegpipe", "-"],
                stdout=subprocess.PIPE, stderr=log, stdin=subprocess.DEVNULL, bufsize=1 << 22)
        head = p.stdout.readline().decode("ascii", "replace").split()
        if head: return p, head
        p.wait()
        if "fps_mode" not in read_log(log_path): break
    finish(4, problem="no frame could be decoded: " + read_log(log_path)[:200])


def group_frames(p, width, height, max_shown):
    size = width * height * 3; n = 0; groups = {t: [] for t in LIMITS}
    ys, xs = np.linspace(0, height, 19).astype(int), np.linspace(0, width, 33).astype(int)
    while p.stdout.readline():
        raw = p.stdout.read(size)
        if len(raw) < size: break
        f = np.frombuffer(raw, np.uint8).reshape(3, height, width); y = f[0].astype(np.float32)
        sharp = float(np.abs(y[:, 1:] - y[:, :-1]).mean() + np.abs(y[1:] - y[:-1]).mean())
        small = np.add.reduceat(np.add.reduceat(y, ys[:-1], 0), xs[:-1], 1)
        small = (small - small.mean()) / (small.std() + 1e-3)        # exposure drift alone starts no group
        for t in list(groups):
            g = groups[t]
            if not g or float(np.abs(small - g[-1]["anchor"]).mean()) > t:
                g.append({"anchor": small, "first": n, "best": n, "sharp": sharp, "pixels": f})
            elif sharp > g[-1]["sharp"]: g[-1].update(best=n, sharp=sharp, pixels=f)
            g[-1]["last"] = n
            if len(g) > max_shown and len(groups) > 1: del groups[t]
        n += 1
    return n, groups


def to_rgb(f):
    y, u, v = (f[i].astype(np.float32) for i in range(3)); y = 1.164 * (y - 16); u -= 128; v -= 128
    return np.clip(np.stack([y + 1.793 * v, y - .213 * u - .533 * v, y + 2.112 * u], -1), 0, 255).astype(np.uint8)


def stamp(image, text, s=4):
    """Draw the time without a font, because some ffmpeg builds can't."""
    image[4:4 + 5 * s + 8, 4:4 + len(text) * 4 * s + 6] = 16
    for k, ch in enumerate(text):
        for i, bit in enumerate(DOTS[ch]):
            if bit == "1":
                r, c = divmod(i, 3); image[8 + r * s:8 + (r + 1) * s, 8 + (k * 4 + c) * s:8 + (k * 4 + c + 1) * s] = 255


def grab(ffmpeg, clip, out, at, around):
    """Save every full-size frame around one moment."""
    folder = os.path.join(out, "full_%08.2f" % at); os.makedirs(folder, exist_ok=True)
    start = max(0, at - around)
    for option in (["-fps_mode", "passthrough"], ["-vsync", "0"]):
        p = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-y", "-ss", "%.3f" % start, "-i", clip, "-t", "%.3f" % (at + around - start),
            "-map", "0:v:0", *option, os.path.join(folder, "f_%03d.png")], capture_output=True, stdin=subprocess.DEVNULL, timeout=600)
        if p.returncode == 0 or b"fps_mode" not in p.stderr: break
    files = sorted(x for x in os.listdir(folder) if x.endswith(".png"))
    message = p.stderr.decode("utf-8", "replace").strip()[:300]
    if not files: finish(4, problem="no frame there: " + message)
    finish(0 if p.returncode == 0 and not message else 5, folder=folder, frames=len(files), decoder_messages=message)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--clip", required=True); ap.add_argument("--out", required=True); ap.add_argument("--ffmpeg")
    ap.add_argument("--max-shown", type=int); ap.add_argument("--max-minutes", type=float, default=30)
    ap.add_argument("--grab", type=float); ap.add_argument("--around", type=float, default=.5)
    a = ap.parse_args(arguments()); began = time.time()
    ffmpeg, ffprobe = find_tool("ffmpeg", a.ffmpeg), find_tool("ffprobe", a.ffmpeg)
    clip, out = os.path.abspath(a.clip), os.path.abspath(a.out)
    if not os.path.isfile(clip): finish(2, problem="no such file: " + clip)
    if a.grab is not None:
        if a.grab < 0 or not 0 < a.around <= 5: finish(2, problem="--grab must be 0 or more, --around at most 5 seconds")
        grab(ffmpeg, clip, out, a.grab, a.around)
    info = os.stat(clip); identity = {"clip": clip, "bytes": info.st_size, "modified": int(info.st_mtime)}
    result = os.path.join(out, "index.json")
    if os.path.isfile(result):
        try:
            with open(result, encoding="utf-8") as f: old = json.load(f)
        except ValueError: old = {}
        same = all(old.get(k) == v for k, v in identity.items())
        if same and old.get("ok") and a.max_shown in (None, old.get("max_shown")) and all(os.path.isfile(os.path.join(out, s)) for s in old["sheets"]):
            finish(0, reused=True, **{k: v for k, v in old.items() if k not in ("ok", "exit", "shown_frames")})
        if not same: finish(2, problem="this folder holds the index of another clip, or of an older copy. Use a new folder: " + out)
    os.makedirs(out, exist_ok=True)
    times, rotation, hdr = probe(ffprobe, clip)
    length = times[-1] - times[0] if times else 0
    max_shown = a.max_shown or int(min(300, max(150, 150 * length / 60)))
    log_path = os.path.join(out, "ffmpeg.log"); p, head = open_decoder(ffmpeg, clip, log_path)
    width, height = (next(int(x[1:]) for x in head if x[0] == c) for c in "WH")
    timer = threading.Timer(a.max_minutes * 60, p.kill); timer.daemon = True; timer.start()
    n, groups = group_frames(p, width, height, max_shown); p.stdout.close(); p.wait(); timer.cancel()
    if not n: finish(4, problem="no frame could be decoded: " + read_log(log_path)[:200])
    limit = min(groups); chosen = groups[limit]
    when = lambda i: times[i] if i < len(times) else i / 30
    columns, lines = (5, 5) if width >= height else (8, 3); sheets, rows = [], []
    for k in range(0, len(chosen), columns * lines):
        sheet = np.zeros((height * lines, width * columns, 3), np.uint8); name = "sheet_%02d.jpg" % (len(sheets) + 1)
        for j, q in enumerate(chosen[k:k + columns * lines]):
            tile = to_rgb(q["pixels"]); m, s = divmod(max(0, when(q["best"])), 60); stamp(tile, "%d:%04.1f" % (m, s))
            r, c = divmod(j, columns); sheet[r * height:(r + 1) * height, c * width:(c + 1) * width] = tile
            rows.append({"sheet": name, "tile": j + 1, "time_s": round(when(q["best"]), 3), "frame": q["best"],
                         "stands_for_s": [round(when(q["first"]), 3), round(when(q["last"]), 3)], "view": None, "surfaces": None})
        e = subprocess.run([ffmpeg, "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{width * columns}x{height * lines}",
                            "-i", "-", "-frames:v", "1", "-q:v", "3", os.path.join(out, name)], input=sheet.tobytes(), capture_output=True, timeout=120)
        if e.returncode: finish(5, problem="could not write " + name + ": " + e.stderr.decode("utf-8", "replace")[:200])
        sheets.append(name)
    messages = read_log(log_path); complete = p.returncode == 0 and not messages and n == len(times)
    summary = {**identity, "frames_expected": len(times), "frames_compared": n, "shown": len(chosen), "max_shown": max_shown,
               "sheets": sheets, "group_limit": limit, "coarse": limit > .28, "rotation": rotation, "hdr": hdr,
               "seconds": round(time.time() - began, 1), "decoder_messages": messages[:300]}
    write_json(result, {"ok": complete, "exit": 0 if complete else 5, **summary, "shown_frames": rows})
    finish(0 if complete else 5, index=result, **summary)


if __name__ == "__main__": guard(main)
