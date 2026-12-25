"""Run background Blender so it can be resumed, and limit how many heavy jobs run at once.

  run:     python blender_job.py run --project FOLDER --name NAME --blender PATH --expect FILE [FILE ...] [--input FILE ...] [--heavy] -- <Blender arguments>
  status:  python blender_job.py status --project FOLDER
  stop:    python blender_job.py stop --project FOLDER --name NAME
  measure: python blender_job.py measure --project FOLDER --blender PATH [--most 3] -- <Blender arguments, with {n} in each output path>

Start `run` as a background task. To resume after any break, give the same command again: a finished job is recognized,
a running one is left alone, and anything else starts again. Blender's own Python or any other can run this.
State is in work/jobs/<name>/, heavy-job claims are in work/locks/.
Exit: 0 done, 1 Blender failed, 2 bad input, 3 Blender missing, 5 stopped or results missing, 6 busy or already running."""
import argparse, json, os, re, signal, subprocess, sys, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__))); sys.dont_write_bytecode = True
from _shared import finish, guard, write_json

WINDOWS = os.name == "nt"


def now(): return time.strftime("%Y-%m-%d %H:%M:%S")


def load(path):
    try:
        with open(path, encoding="utf-8") as f: return json.load(f)
    except (OSError, ValueError): return {}


def command_of(pid):
    """Command line of a process, '' if it is gone, None if the system wouldn't say."""
    if not pid: return ""
    if WINDOWS:
        ask = ["powershell", "-NoProfile", "-Command", "[Console]::OutputEncoding=[Text.Encoding]::UTF8; $p = Get-CimInstance Win32_Process -Filter 'ProcessId=%d' -ErrorAction Stop; if ($p) { 'FOUND ' + $p.CommandLine } else { 'GONE' }" % pid]
    else: ask = ["ps", "-ww", "-o", "command=", "-p", str(pid)]
    try: p = subprocess.run(ask, capture_output=True, stdin=subprocess.DEVNULL, timeout=60)
    except (OSError, subprocess.TimeoutExpired): return None
    text = p.stdout.decode("utf-8", "replace").strip()
    if not WINDOWS: return text if text else "" if p.returncode == 1 else None
    return "" if text == "GONE" else text[6:] if text.startswith("FOUND ") else None


def holds(text, marks): return all(m.lower() in text.lower() for m in marks)


def alive(pid, marks):
    """True only for our own process: numbers get reused, so its command line must hold every mark. Unknown counts as alive."""
    text = command_of(pid)
    return True if text is None else bool(text) and holds(text, marks)


def blender_alive(state): return alive(state.get("blender_pid"), state.get("marks") or ["blender"])
def runner_alive(state): return alive(state.get("runner_pid"), ["blender_job.py"])


def claim(project, name, slots):
    """Creating a folder either works or fails, so two jobs can't both get a slot. 'render' is also the claim made by hand."""
    locks = os.path.join(project, "work", "locks"); os.makedirs(locks, exist_ok=True); owners = []
    for i in range(1, slots + 1):
        folder = os.path.join(locks, "render" if i == 1 else "render-%d" % i)
        for _ in range(2):
            try: os.mkdir(folder)
            except FileExistsError:
                who = load(os.path.join(folder, "owner.json"))
                if who and not runner_alive(who) and not blender_alive(load(who.get("state", ""))): release(folder); continue     # its owner is gone
                owners.append(who.get("name") or "a claim made by hand in " + folder); break
            write_json(os.path.join(folder, "owner.json"), {"name": name, "runner_pid": os.getpid(), "since": now(), "state": state_path(project, name)})
            return folder, []
    return None, owners


def release(folder):
    """Remove only our own claim."""
    if folder:
        try: os.remove(os.path.join(folder, "owner.json"))
        except OSError: pass
        try: os.rmdir(folder)
        except OSError: pass


def state_path(project, name): return os.path.join(project, "work", "jobs", name, "state.json")


def stamp(paths): return {p: [os.path.getsize(p), int(os.path.getmtime(p))] for p in paths if os.path.isfile(p)}


def numbered(path):
    """frame_[00001-00300].png stands for all 300 files."""
    folder, name = os.path.split(path); m = re.search(r"\[(\d+)-(\d+)\]", name)
    if not m: return [path]
    return [os.path.join(folder, name[:m.start()] + str(i).zfill(len(m[1])) + name[m.end():]) for i in range(int(m[1]), int(m[2]) + 1)]


def present(paths): return [p for p in paths if os.path.isfile(p) and os.path.getsize(p) > 0]


def progress(log, expect):
    """Anything that shows the job is moving: its log, its results, or new files beside them."""
    marks = []
    for p in [log] + expect + sorted({os.path.dirname(e) for e in expect}):
        try: s = os.stat(p); marks.append((p, s.st_size, s.st_mtime))
        except OSError: pass
    return marks


def end_process(p):
    p.terminate()
    try: p.wait(20)
    except subprocess.TimeoutExpired: p.kill(); p.wait(20)


def run(a, rest):
    project = os.path.abspath(a.project); state_file = state_path(project, a.name); folder = os.path.dirname(state_file)
    expect = [os.path.abspath(p) for e in a.expect for p in numbered(e)]; inputs = [os.path.abspath(p) for p in a.input]
    gone = [p for p in inputs if not os.path.isfile(p)]
    if gone: finish(2, problem="missing input: " + ", ".join(gone))
    if not rest: finish(2, problem="put the Blender arguments after --")
    if a.slots < 1: finish(2, problem="--slots must be at least 1")
    cut = rest.index("--") if "--" in rest else len(rest)                      # what follows a second -- belongs to the script
    args = ["-b"] + [x for x in rest[:cut] if x not in ("-b", "--background")] + rest[cut:]
    if "--python-exit-code" not in args: args[1:1] = ["--python-exit-code", "1"]          # without it a crashed script looks like success
    old = load(state_file)
    if old and (runner_alive(old) if old.get("state") in ("running", "waiting") else False): finish(6, problem="already running", state=old)
    if old and old.get("state") == "running" and blender_alive(old): finish(6, problem="Blender from an earlier run is still working, process %s. Let it finish, or use stop" % old["blender_pid"], state=old)
    same = old.get("args") == args and old.get("inputs") == stamp(inputs)
    if same and old.get("state") == "done" and len(present(expect)) == len(expect) and old.get("results") == stamp(expect): finish(0, reused=True, results=expect)
    os.makedirs(folder, exist_ok=True); stop_file = os.path.join(folder, "stop")
    if os.path.exists(stop_file): os.remove(stop_file)
    marks = [os.path.basename(x) for x in args if re.search(r"\.(blend|py)$", x, re.I) and x.isascii()][:2] + ["blender"]
    state = {"name": a.name, "state": "waiting", "runner_pid": os.getpid(), "blender_pid": None, "args": args, "blender": a.blender, "marks": marks,
             "inputs": stamp(inputs), "expect": expect, "tries": 0, "since": now()}
    write_json(state_file, state); slot = None; deadline = time.time() + a.wait_minutes * 60

    def leave(code, name, **more):
        nonlocal slot
        state.update(state=name, ended=now(), blender_pid=None, **more); write_json(state_file, state); mine, slot = slot, None; release(mine); finish(code, **more, state=name, log=state.get("log"))

    try:
        while a.heavy:
            slot, owners = claim(project, a.name, a.slots)
            if slot: break
            if os.path.exists(stop_file): leave(5, "stopped")
            if time.time() >= deadline: leave(6, "busy", problem="heavy work is already running: " + ", ".join(owners))
            time.sleep(10)
        while True:
            state["tries"] += 1; began = time.time(); log = os.path.join(folder, "log-%s-%d.txt" % (time.strftime("%Y%m%d-%H%M%S"), state["tries"]))
            with open(log, "wb") as out:
                try: p = subprocess.Popen([a.blender, *args], stdout=out, stderr=subprocess.STDOUT, stdin=subprocess.DEVNULL, cwd=project)
                except OSError as e: leave(3, "failed", problem="can't start Blender: %s" % e)
                try:
                    state.update(state="running", blender_pid=p.pid, log=log); write_json(state_file, state)
                    if a.gentle: lower(p.pid)
                    last, moved, reason = None, time.time(), None
                    while p.poll() is None:
                        time.sleep(2); seen = progress(log, expect)
                        if seen != last: last, moved = seen, time.time()
                        if os.path.exists(stop_file): reason = "stopped"
                        elif time.time() - moved > a.stall_minutes * 60: reason = "no progress for %g minutes" % a.stall_minutes
                        if reason: end_process(p)
                except BaseException:
                    if p.poll() is None: end_process(p)
                    raise
            if reason == "stopped": leave(5, "stopped")
            found = present(expect); fresh = [e for e in found if a.keep_old or os.path.getmtime(e) >= began - 2]
            if p.returncode == 0 and not reason and len(fresh) == len(expect):
                leave(0, "done", results=stamp(expect), minutes=round((time.time() - began) / 60, 1))
            if state["tries"] > a.retries:
                missing = [e for e in expect if e not in fresh]
                leave(5 if p.returncode == 0 and not reason else 1, "failed", problem=reason or ("results missing or old: " + ", ".join(missing[:5]) if p.returncode == 0 else "Blender ended with code %s" % p.returncode))
    except BaseException as e:
        if not isinstance(e, SystemExit): state.update(state="failed", problem=repr(e), ended=now()); write_json(state_file, state)
        release(slot); raise


def lower(pid):
    try:
        if WINDOWS: subprocess.run(["powershell", "-NoProfile", "-Command", "(Get-Process -Id %d).PriorityClass = 'BelowNormal'" % pid], capture_output=True, timeout=60)
        else: subprocess.run(["renice", "-n", "10", "-p", str(pid)], capture_output=True, timeout=60)
    except (OSError, subprocess.TimeoutExpired): pass


def status(a):
    jobs = os.path.join(os.path.abspath(a.project), "work", "jobs"); rows = []
    for name in sorted(os.listdir(jobs)) if os.path.isdir(jobs) else []:
        s = load(os.path.join(jobs, name, "state.json"))
        if not s: continue
        real = s.get("state")
        if real in ("running", "waiting") and not runner_alive(s): real = "running without its watcher" if blender_alive(s) else "interrupted: give the same run command again"
        rows.append({"name": name, "state": real, "tries": s.get("tries"), "since": s.get("since"), "ended": s.get("ended"), "problem": s.get("problem"),
                     "results_present": "%d of %d" % (len(present(s.get("expect", []))), len(s.get("expect", []))), "log": s.get("log")})
    finish(0, jobs=rows)


def stop(a):
    """Ask the watcher first. End Blender directly only if the watcher is gone and the process is surely ours."""
    path = state_path(os.path.abspath(a.project), a.name); s = load(path)
    if not s: finish(2, problem="no such job")
    with open(os.path.join(os.path.dirname(path), "stop"), "w") as f: f.write(now())
    for _ in range(25):
        if not runner_alive(s): break
        time.sleep(2)
    s = load(path); text = command_of(s.get("blender_pid"))
    if text is None: finish(5, problem="can't check process %s, so nothing was ended" % s.get("blender_pid"))
    if text and holds(text, (s.get("marks") or []) + ["blender"]):
        os.kill(s["blender_pid"], signal.SIGTERM); time.sleep(5)
        if blender_alive(s): finish(5, problem="Blender is still running, process %s" % s["blender_pid"])
    if s.get("state") in ("running", "waiting"): s.update(state="stopped", ended=now(), blender_pid=None); write_json(path, s)
    finish(0, stopped=a.name)


def measure(a, rest):
    """Time the same small job alone, then two and three together. The answer holds for this computer and this kind of job."""
    if not any("{n}" in x for x in rest): finish(2, problem="put {n} in the output path, so the copies don't overwrite each other")
    project = os.path.abspath(a.project); slot, owners = claim(project, "measure", 1); times = {}; best = 1
    if not slot: finish(6, problem="heavy work is running: " + ", ".join(owners))
    running = []
    try:
        for count in range(1, a.most + 1):
            began = time.time(); running = [subprocess.Popen([a.blender, "-b", "--python-exit-code", "1", *[x.replace("{n}", "%d-%d" % (count, i)) for x in rest]], stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, stdin=subprocess.DEVNULL, cwd=project) for i in range(count)]
            codes = [p.wait(a.limit_minutes * 60) for p in running]
            if any(codes): finish(1, problem="a test job failed with %d at once" % count, seconds=times)
            times[count] = round(time.time() - began, 1)
            if times[count] < 1.25 * times[1]: best = count
            else: break
    except subprocess.TimeoutExpired: finish(5, problem="a test job took over %g minutes" % a.limit_minutes, seconds=times)
    finally:
        for p in running:
            if p.poll() is None: end_process(p)
        release(slot)
    write_json(os.path.join(project, "work", "heavy_jobs.json"), {"at_once": best, "seconds": times, "measured": now()}); finish(0, at_once=best, seconds=times)


def main():
    argv = sys.argv[1:]; rest = []
    if "--" in argv: cut = argv.index("--"); argv, rest = argv[:cut], argv[cut + 1:]
    ap = argparse.ArgumentParser(); sub = ap.add_subparsers(dest="what", required=True); made = {k: sub.add_parser(k) for k in ("run", "status", "stop", "measure")}
    for s in made.values(): s.add_argument("--project", required=True)
    for k in ("run", "stop"): made[k].add_argument("--name", required=True)
    for k in ("run", "measure"): made[k].add_argument("--blender", required=True)
    r = made["run"]; r.add_argument("--expect", nargs="+", required=True); r.add_argument("--input", nargs="*", default=[]); r.add_argument("--heavy", action="store_true")
    r.add_argument("--gentle", action="store_true"); r.add_argument("--slots", type=int, default=1); r.add_argument("--wait-minutes", type=float, default=0)
    r.add_argument("--retries", type=int, default=1); r.add_argument("--stall-minutes", type=float, default=20)
    r.add_argument("--keep-old", action="store_true", help="results may be older than this run, for renders that only fill gaps")
    made["measure"].add_argument("--most", type=int, default=3); made["measure"].add_argument("--limit-minutes", type=float, default=10); a = ap.parse_args(argv)
    if hasattr(a, "name") and not re.fullmatch(r"[\w-]{1,60}", a.name): finish(2, problem="use only letters, digits, - and _ in --name")
    if not os.path.isdir(a.project): finish(2, problem="no such folder: " + a.project)
    if hasattr(a, "blender") and not os.path.isfile(a.blender): finish(3, problem="Blender isn't at " + a.blender)
    {"run": lambda: run(a, rest), "status": lambda: status(a), "stop": lambda: stop(a), "measure": lambda: measure(a, rest)}[a.what]()


if __name__ == "__main__": guard(main)
