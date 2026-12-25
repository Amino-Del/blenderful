"""Check the helper scripts on this computer with made-up data. Takes a few minutes and touches only its own folder.

  <python> self_test.py --work NEW_FOLDER --blender PATH [--ffmpeg PATH]

It shows that the scripts run and notice known problems. It says nothing about real photos, a real object or speed.
Exit: 0 all passed, 5 something failed."""
import argparse, json, os, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import IN_BLENDER, arguments, finish, guard, write_json
import numpy as np
import size_check as S

HERE = os.path.dirname(os.path.abspath(__file__)); results = []


def check(name, passed, detail=""):
    results.append({"test": name, "passed": bool(passed), "detail": str(detail)[:300]})
    print(("PASS  " if passed else "FAIL  ") + name + ("" if passed else "   " + str(detail)[:300]), flush=True)


def attempt(name, action):
    try: action()
    except Exception as e: check(name + " (the test itself stopped)", False, "%s: %s" % (type(e).__name__, e))


def call(script, *args, timeout=600):
    p = subprocess.run([sys.executable, os.path.join(HERE, script), *map(str, args)], capture_output=True, stdin=subprocess.DEVNULL, timeout=timeout)
    return p.returncode, last_json(p.stdout), p.stderr.decode("utf-8", "replace")[-200:]


def last_json(raw):
    for line in reversed(raw.decode("utf-8", "replace").splitlines()):
        if line.startswith("{"):
            try: return json.loads(line)
            except ValueError: pass
    return {}


def video_tests(work, ffmpeg):
    tool = ffmpeg or "ffmpeg"; clip = os.path.join(work, "clip.mp4"); frames = 150; w, h = 320, 180
    yy, xx = np.mgrid[0:h, 0:w]; usual = 128 + 50 * np.sin(xx / 15) + 40 * np.sin(yy / 11); brief = 128 + 60 * np.sin((xx + yy) / 9) * np.sin((xx - yy) / 23)
    raw = b"".join((brief if 70 <= i < 74 else np.roll(usual, i // 5, 1)).clip(0, 255).astype(np.uint8).tobytes() for i in range(frames))
    p = subprocess.run([tool, "-nostdin", "-v", "error", "-y", "-f", "rawvideo", "-pix_fmt", "gray", "-s", "%dx%d" % (w, h), "-r", "30", "-i", "-", "-c:v", "mpeg4", "-q:v", "3", clip], input=raw, capture_output=True, timeout=120)
    if p.returncode: check("make a test clip", False, p.stderr.decode("utf-8", "replace")); return
    more = ["--ffmpeg", ffmpeg] if ffmpeg else []; out = os.path.join(work, "index")
    code, r, err = call("video_index.py", "--clip", clip, "--out", out, *more); check("index: every frame compared", code == 0 and r.get("frames_compared") == frames, (code, r, err))
    with open(os.path.join(out, "index.json"), encoding="utf-8") as f: shown = [q["frame"] for q in json.load(f)["shown_frames"]]
    check("index: a 4-frame glimpse is shown", any(70 <= i < 74 for i in shown), shown)
    code, r, err = call("video_index.py", "--clip", clip, "--out", out, *more); check("index: a finished one is reused", code == 0 and r.get("reused"), (code, r, err))
    code, r, err = call("video_index.py", "--clip", clip, "--out", out, "--grab", 2.4, "--around", .1, *more); check("index: full-size search", code == 0 and r.get("frames", 0) >= 4, (code, r, err))
    with open(clip, "rb") as f: data = f.read()
    for name, content in (("cut off.mp4", data[:len(data) // 2]), ("not a video.mov", b"hello")):
        path = os.path.join(work, name)
        with open(path, "wb") as f: f.write(content)
        code, r, err = call("video_index.py", "--clip", path, "--out", os.path.join(work, "index " + name), *more); check("index: refuses " + name, code in (4, 5) and not r.get("ok", True), (code, r, err))
    code, r, err = call("video_index.py", "--clip", os.path.join(work, "none.mov"), "--out", out, *more); check("index: missing file", code == 2, (code, r, err))
    code, r, err = call("video_index.py", "--clip", clip, "--out", out, "--ffmpeg", os.path.join(work, "nowhere", "ffmpeg")); check("index: no ffmpeg", code == 3, (code, r, err))


POINTS = {"foot_FL": (190, -190, 0), "foot_FR": (-190, -190, 0), "foot_BL": (190, 190, 0), "foot_BR": (-190, 190, 0), "seat_FL": (172, -180, 447), "seat_FR": (-172, -180, 447),
          "seat_BL": (172, 180, 447), "seat_BR": (-172, 180, 447), "rail_L": (222, 207, 800), "rail_R": (-222, 207, 800), "top_L": (222, 222, 825), "top_R": (-222, 222, 825),
          "bar_L": (170, 0, 180), "bar_R": (-170, 0, 180)}


def marks_file(path, azimuths, swap=(), tapes=2, tape_error=1.0):
    rng = np.random.default_rng(4); P = np.array(list(POINTS.values()), float) / 1000; names = list(POINTS); W, H, focal = 4032, 3024, 3100.0
    photos, marks = {}, []
    for c, az in enumerate(azimuths):
        el, d = rng.uniform(8, 38), rng.uniform(1.6, 2.1); R, t = S.look(az, el, d, P.mean(0)); X = P @ R.T + t; uv = focal * X[:, :2] / X[:, 2:] + (W / 2, H / 2) + rng.normal(0, 1, (len(P), 2))
        photos["p%d" % c] = {"width": W, "height": H, "focal35": 26, "view": [round(az + rng.normal(0, 8), 1), round(el + rng.normal(0, 5), 1), round(d * 1000 * rng.uniform(.88, 1.12))]}
        for j, n in enumerate(names):
            if c in swap: n = n[:-1] + {"L": "R", "R": "L"}[n[-1]]
            if 0 <= uv[j, 0] <= W and 0 <= uv[j, 1] <= H: marks.append(["p%d" % c, n, float(uv[j, 0]), float(uv[j, 1])])
    real = lambda a, b: float(np.linalg.norm(np.subtract(POINTS[a], POINTS[b])))
    tape = [{"from": "foot_FL", "to": "top_L", "length": real("foot_FL", "top_L")}, {"from": "rail_L", "to": "rail_R", "length": real("rail_L", "rail_R") * tape_error}][:tapes]
    write_json(path, {"units": "mm", "photos": photos, "points": {n: [round(v + rng.normal(0, 25), 1) for v in p] for n, p in POINTS.items()}, "marks": marks, "tapes": tape,
                      "sizes": {"seat width": ["seat_FL", "seat_FR"], "seat depth": ["seat_FL", "seat_BL"]}, "ground": ["foot_FL", "foot_FR", "foot_BL", "foot_BR"], "left_right": ["seat_FR", "seat_FL"]})


def size_tests(work):
    ring = np.linspace(0, 320, 9)
    def go(tag, *a, **k):
        path = os.path.join(work, tag + ".json"); marks_file(path, *a, **k); code, r, err = call("size_check.py", "--marks", path, "--out", os.path.join(work, "sizes " + tag))
        return code, [q.get("state") for q in r.get("sizes", {}).values()], r, err
    code, st, r, err = go("good", ring); values = [q.get("mm", 0) for q in r.get("sizes", {}).values()]
    check("sizes: good photos are checked", code == 0 and st == ["checked"] * 2, (code, r, err)); check("sizes: and within 1%", len(values) == 2 and abs(values[0] / 344 - 1) < .01 and abs(values[1] / 360 - 1) < .01, values)
    code, st, r, err = go("one tape", ring, tapes=1); check("sizes: one tape is only an estimate", code == 0 and st == ["estimated"] * 2, (code, r, err))
    code, st, r, err = go("swapped", ring, swap=(2, 5)); check("sizes: left and right swapped", code == 5 and "checked" not in st, (code, r, err))
    code, st, r, err = go("tape off", ring, tape_error=1.03); check("sizes: tapes that disagree", code == 5 and "checked" not in st, (code, r, err))
    code, st, r, err = go("narrow", np.linspace(-15, 15, 6)); check("sizes: photos from one side are never checked", code in (0, 5) and st and "checked" not in st, (code, r, err))
    write_json(os.path.join(work, "bad.json"), {"photos": {}}); code, r, err = call("size_check.py", "--marks", os.path.join(work, "bad.json"), "--out", work); check("sizes: bad input", code == 2, (code, r, err))
    return os.path.join(work, "sizes good", "cameras.json")


def job_tests(work, blender):
    def script(name, text):
        path = os.path.join(work, name)
        with open(path, "w", encoding="utf-8") as f: f.write(text)
        return path
    log = os.path.join(work, "runs.txt"); done = os.path.join(work, "part.blend")
    good = script("good.py", "import bpy, sys\nopen(sys.argv[-2], 'a').write('x')\nbpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])\n"); base = ["run", "--project", work, "--blender", blender]
    line = [*base, "--name", "good", "--expect", done, "--input", good, "--", "--factory-startup", "--python", good, "--", log, done]
    code, r, err = call("blender_job.py", *line); check("jobs: a job finishes", code == 0 and os.path.isfile(done), (code, r, err))
    code, r, err = call("blender_job.py", *line)
    with open(log) as f: count = len(f.read())
    check("jobs: a finished job isn't repeated", code == 0 and r.get("reused") and count == 1, (code, r, count, err))
    crash = script("crash.py", "raise RuntimeError('on purpose')\n"); code, r, err = call("blender_job.py", *base, "--name", "crash", "--retries", 0, "--expect", os.path.join(work, "never.txt"), "--", "--factory-startup", "--python", crash)
    check("jobs: a crashed script is a failure", code == 1, (code, r, err))
    slow_file = os.path.join(work, "slow.txt"); slow = script("slow.py", "import sys, time\ntime.sleep(float(sys.argv[-2]))\nopen(sys.argv[-1], 'w').write('ok')\n")
    def slow_line(name, seconds, *extra): return [*base, "--name", name, "--heavy", *extra, "--expect", slow_file, "--", "--factory-startup", "--python", slow, "--", seconds, slow_file]
    def blender_id(name):
        for _ in range(60):
            try:
                with open(os.path.join(work, "work", "jobs", name, "state.json"), encoding="utf-8") as f: s = json.load(f)
                if s.get("blender_pid"): return s["blender_pid"]
            except (OSError, ValueError): pass
            time.sleep(.5)
        return None
    watcher = subprocess.Popen([sys.executable, os.path.join(HERE, "blender_job.py"), *map(str, slow_line("slow", 120))], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL)
    try:
        check("jobs: a slow job starts", blender_id("slow"), "no process ID")
        code, r, err = call("blender_job.py", *slow_line("second", 1)); check("jobs: a second heavy job is held back", code == 6, (code, r, err))
        code, r, err = call("blender_job.py", *slow_line("slow", 120)); check("jobs: the same job isn't started twice", code == 6, (code, r, err))
        watcher.kill(); watcher.wait(20); code, r, err = call("blender_job.py", *slow_line("slow", 120)); check("jobs: Blender is found after its watcher was killed", code == 6, (code, r, err))
    finally:
        if watcher.poll() is None: watcher.kill()
        code, r, err = call("blender_job.py", "stop", "--project", work, "--name", "slow")
    check("jobs: stop ends it", code == 0, (code, r, err))
    code, r, err = call("blender_job.py", *slow_line("slow", 1)); check("jobs: it runs again after a break, and the old claim is cleared", code == 0 and os.path.isfile(slow_file), (code, r, err))
    code, r, err = call("blender_job.py", "status", "--project", work); check("jobs: status", code == 0 and len(r.get("jobs", [])) >= 3, (code, r, err))


def view_test(work, blender, cameras):
    model = os.path.join(work, "box.blend"); make = os.path.join(work, "box.py")
    with open(make, "w", encoding="utf-8") as f:
        f.write("import bpy, sys\nfor o in list(bpy.data.objects): bpy.data.objects.remove(o)\nbpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, .4125)); o = bpy.context.object; o.scale = (.4, .4, .825)\n"
                "c = bpy.data.collections.new('Model'); bpy.context.scene.collection.children.link(c); o.users_collection[0].objects.unlink(o); c.objects.link(o)\nbpy.ops.wm.save_as_mainfile(filepath=sys.argv[-1])\n")
    subprocess.run([blender, "-b", "--factory-startup", "--python-exit-code", "1", "--python", make, "--", model], capture_output=True, stdin=subprocess.DEVNULL, timeout=180)
    out = os.path.join(work, "views"); p = subprocess.run([blender, "-b", "--factory-startup", "--disable-autoexec", "--python", os.path.join(HERE, "matched_views.py"), "--", "--blend", model, "--cameras", cameras, "--out", out, "--max", "400"], capture_output=True, stdin=subprocess.DEVNULL, timeout=300)
    r = last_json(p.stdout); check("views: the model shows in every solved view", p.returncode == 0 and r.get("views") == 9 and not r.get("failed"), (p.returncode, r, p.stdout.decode("utf-8", "replace")[-200:]))


def main():
    ap = argparse.ArgumentParser(); ap.add_argument("--work", required=True); ap.add_argument("--blender", required=True); ap.add_argument("--ffmpeg"); a = ap.parse_args(arguments())
    if IN_BLENDER: finish(2, problem="run this with a plain Python, such as the one inside Blender's folder")
    if not os.path.isfile(a.blender): finish(3, problem="Blender isn't at " + a.blender)
    top = os.path.abspath(a.work)
    if os.path.isdir(top) and os.listdir(top): finish(2, problem="--work must be a new or empty folder")
    work = os.path.join(top, "tést O'Brien 椅子"); os.makedirs(work); cameras = []
    attempt("index", lambda: video_tests(work, a.ffmpeg)); attempt("sizes", lambda: cameras.append(size_tests(work)))
    attempt("jobs", lambda: job_tests(work, os.path.abspath(a.blender)))
    if cameras and os.path.isfile(cameras[0]): attempt("views", lambda: view_test(work, os.path.abspath(a.blender), cameras[0]))
    else: check("views: skipped, because the good sizing case made no cameras", False)
    failed = [r["test"] for r in results if not r["passed"]]; report = os.path.join(top, "self_test.json")
    write_json(report, {"system": sys.platform, "python": sys.version.split()[0], "results": results}); finish(5 if failed else 0, passed=len(results) - len(failed), failed=failed, report=report)


if __name__ == "__main__": guard(main)
